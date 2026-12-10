#!/usr/bin/env python3
"""Runner-only diagnostics separating VM extent forwarding from slice construction.

No extern specification, trusted local body, production edit or checker change.
The standalone borrowed-slice probes are diagnostics, not Wasmtime proofs.
"""

import json
import os
from pathlib import Path
import platform
import subprocess
import sys

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save, sha
from m1_immutable_probe import prepare

OUTPUT = ROOT / "artifacts/fd-write/m1-frontier"
BORROW = """#[cfg(flux)]
extern crate flux_core;

#[cfg_attr(flux, flux::sig(fn(source: &[u8][@n]) -> &[u8][n]))]
pub fn borrowed_identity(source: &[u8]) -> &[u8] {
    source
}
"""
REBUILD = """#[cfg(flux)]
extern crate flux_core;

// The input borrow supplies a live, initialized, immutable u8 allocation and
// ties the returned lifetime to the input. No numeric-only validity assumption.
#[cfg_attr(flux, flux::sig(fn(source: &[u8][@n]) -> RETURN))]
pub fn rebuild(source: &[u8]) -> &[u8] {
    unsafe { core::slice::from_raw_parts(source.as_ptr(), source.len()) }
}
"""
NONZERO_GET = """#[cfg(flux)]
extern crate flux_core;

#[cfg_attr(flux, flux::sig(fn(value: core::num::NonZeroUsize) -> usize{v: v > 0}))]
pub fn nonzero_get(value: core::num::NonZeroUsize) -> usize {
    value.get()
}
"""
EXPOSED_NONNULL = """#[cfg(flux)]
extern crate flux_core;

#[cfg_attr(flux, flux::sig(fn(addr: usize{addr > 0}) -> *mut{p: p.addr > 0} u8))]
pub fn exposed_nonnull(addr: usize) -> *mut u8 {
    core::ptr::with_exposed_provenance_mut(addr)
}
"""
LOOKUP = """
/// Verification-only comparison of the two original VM length lookup paths.
#[cfg_attr(flux, flux::sig(fn(&MemoryRanges) -> bool[true]))]
pub fn fd_write_m1_lookup_witness(memory: &MemoryRanges<'_>) -> bool {
    let expected = memory.len();
    let definition = memory.store[memory.memory.instance].memory(memory.memory.index);
    expected == definition.current_length()
}
"""


def relocate(source, start, end, filename, impl, provenance):
    original = source.read_text()
    assert original.count(start) == 1
    at = original.index(start)
    stop = original.index(end, at)
    method = original[at:stop]
    included = source.with_name(filename)
    included.write_text(impl + " {\n" + method + "\n}\n")
    source.write_text(original[:at] + original[stop:] + '\ninclude!("' + filename + '");\n')
    provenance[str(source.relative_to(ROOT))] = {
        "before_sha256": sha(original.encode()), "after_sha256": sha(source.read_bytes()),
        "exact_method_text_sha256": sha(method.encode()), "method_text_unchanged": True,
        "included_file": str(included.relative_to(ROOT)), "included_sha256": sha(included.read_bytes()),
    }
    return included


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("Compilation/verification runs only on x86-64 Linux Actions")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified M0 must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Compatibility drivers are not permitted")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_TERM_COLOR="never")
    report = {"claim": "M1 diagnostic frontiers only; no complete production theorem",
              "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "checker": "unmodified pinned Flux", "flags": FLAGS,
              "production_runtime_changes": [], "new_trusted_specifications": [],
              "status": "running", "cases": []}

    def record(name, commands, current_env, expected=1):
        output = OUTPUT / name
        output.mkdir(exist_ok=True)
        case = {"name": name, "runs": [], "expected_checked": expected}
        report["cases"].append(case)
        for mode, command in commands:
            code, log = run(command, current_env(mode, output), output, mode)
            case["runs"].append({"mode": mode, "command": command, "exit_code": code})
            if mode == "ordinary":
                if code:
                    case["status"] = "infrastructure-ordinary-failed"
                    save(OUTPUT / "result.json", report)
                    raise RuntimeError(name + ": ordinary compilation failed")
            else:
                case["status"] = classify(code, log, expected)
                case["summaries"] = SUMMARY.findall(log)
                print(name + ": " + case["status"], flush=True)
                print("\n".join(x for x in log.splitlines() if x.lstrip().startswith(("error", "summary."))), flush=True)
                if CRASH.search(log):
                    report["status"] = "stopped-on-checker-crash"
                    save(OUTPUT / "result.json", report)
                    raise RuntimeError(name + ": checker crash; stop")
            save(OUTPUT / "result.json", report)
        return case

    def standalone(name, text):
        output = OUTPUT / name
        output.mkdir(exist_ok=True)
        path = output / "probe.rs"
        path.write_text(text)
        flags = ["--edition=2024", "--crate-type=lib", "--target", TARGET,
                 "--color=never", "--out-dir", str(output), str(path)]
        case = record(name, [("ordinary", ["rustc", *flags]),
                             ("flux", ["flux", *flags, "--cfg", "flux", *FLAGS,
                                       "-Flog-dir=" + str(output / "flux-log")])],
                      lambda mode, output: env)
        case["source_sha256"] = sha(path.read_bytes())
        return case

    identity = standalone("borrowed-identity", BORROW)
    if identity["status"] != "positive-checked-mutations-required":
        raise RuntimeError("Borrowed-slice exact-length positive control did not pass")
    wrong = standalone("borrowed-identity-wrong-length", BORROW.replace("    source\n", "    &source[..0]\n"))
    if wrong["status"] != "open-refinement-obligation":
        raise RuntimeError("Well-typed wrong-length control was not rejected by refinement")
    identity["control"] = "ordinary Rust accepted wrong length; Flux refinement rejected it"
    standalone("immutable-constructor-bound", REBUILD.replace("RETURN", "&[u8]{v: v <= isize::MAX}"))
    exact = standalone("immutable-constructor-exact", REBUILD.replace("RETURN", "&[u8][n]"))
    exact["scope"] = "Input Rust borrow supplies validity/lifetime; exact constructor length is tested without VM lookup"
    if exact["status"] == "positive-checked-mutations-required":
        wrong = standalone("immutable-constructor-wrong-length", REBUILD.replace("RETURN", "&[u8][n]").replace("source.len())", "0)"))
        exact["control"] = wrong["status"]
    else:
        exact["control"] = "not attempted: exact-length positive did not pass"

    for name, text, original, mutated in (
        ("nonzero-get", NONZERO_GET, "    value.get()", "    0"),
        ("exposed-nonnull", EXPOSED_NONNULL,
         "    core::ptr::with_exposed_provenance_mut(addr)",
         "    core::ptr::with_exposed_provenance_mut(0)"),
    ):
        positive = standalone(name, text)
        if positive["status"] == "positive-checked-mutations-required":
            assert text.count(original) == 1
            negative = standalone(name + "-wrong-result", text.replace(original, mutated, 1))
            log = (OUTPUT / (name + "-wrong-result") / "flux.log").read_text()
            if (negative["status"] != "open-refinement-obligation"
                    or "a postcondition cannot be proved" not in log):
                raise RuntimeError(name + ": wrong-result postcondition was not rejected")
            positive["control"] = "ordinary Rust accepted wrong result; Flux rejected postcondition"
        elif positive["status"] == "open-refinement-obligation":
            positive["control"] = "not attempted: positive did not pass"
        else:
            raise RuntimeError(name + ": unexpected checker result")

    output = OUTPUT / "vm-lookup"
    output.mkdir(exist_ok=True)
    files, provenance = prepare(output / "wasmtime")
    files["witness"].write_text(LOOKUP)
    provenance["comparison"] = "memory.len() equals current_length through the original matching handle/store lookup; no raw constructor involved"
    changes = {}
    memory = output / "wasmtime/src/runtime/memory.rs"
    files["internal-size"] = relocate(memory,
        "    pub(crate) fn internal_data_size(&self, store: &StoreOpaque) -> usize {",
        "\n    /// Returns the size, in units of pages, of this Wasm memory.",
        "fd_write_m1_internal_size.rs", "impl Memory", changes)
    vm = output / "wasmtime/src/runtime/vm/vmcontext.rs"
    files["vm-length"] = relocate(vm,
        "    /// Return the current length (in bytes) of the [`VMMemoryDefinition`] by",
        "\n    /// Return a copy of the [`VMMemoryDefinition`] using the relaxed value of",
        "fd_write_m1_vm_length.rs", "impl VMMemoryDefinition", changes)
    provenance["additional_relocations"] = changes
    provenance["final_witness_sha256"] = sha(files["witness"].read_bytes())
    wrapper = output / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    selected = ["len", "internal-size", "vm-length", "witness"]
    selectors = ["glob:" + str(files[k].relative_to(ROOT)) for k in selected]
    command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wasmtime",
               "--no-default-features", "--features", "runtime,component-model,async",
               "--lib", "--", "--cfg", "fd_write_m1_witness"]
    def lookup_env(mode, current_output):
        return dict(env, CARGO_INCREMENTAL="0", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
                    FD_WRITE_M1_CRATE="wasmtime", FD_WRITE_M1_SNAPSHOT=str(output / "wasmtime"),
                    FD_WRITE_M1_CASE_OUTPUT=str(current_output), FD_WRITE_M1_MODE=mode,
                    FD_WRITE_M1_SELECTORS=json.dumps(selectors))
    lookup = record("vm-lookup", [(mode, command + ["--cfg", "fd_write_m1_frontier_" + mode])
                                  for mode in ("ordinary", "flux")], lookup_env, expected=4)
    lookup.update(snapshot=provenance, selectors=selectors,
                  selected_bodies=["MemoryRanges::len", "Memory::internal_data_size",
                                   "VMMemoryDefinition::current_length", "untrusted lookup witness"],
                  boundary="Default getter contracts and unchanged AtomicUsize::load semantics; no stable-unshared-extent assumption added")
    report["status"] = "diagnostics-complete-M1-open"
    save(OUTPUT / "result.json", report)
    return 1  # Diagnostics never turn the open production milestone green.


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        (OUTPUT / "infrastructure-error.txt").write_text(repr(error) + "\n")
        path = OUTPUT / "result.json"
        report = json.loads(path.read_text()) if path.is_file() else {}
        if report.get("status") != "stopped-on-checker-crash":
            report["status"] = "infrastructure-failed"
        report["reason"] = repr(error)
        save(path, report)
        raise
