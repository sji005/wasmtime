#!/usr/bin/env python3
"""Test an approved trusted VM extent bridge in a transformed snapshot."""

import json
import os
import platform
import subprocess

from m1_immutable_probe import prepare
from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m1-vm-bridge"
SHAPE = ROOT / "artifacts/fd-write/vm-bridge-shape/result.json"
CONSTRUCTOR = ROOT / "artifacts/fd-write/immutable-slice-spec/result.json"

BRIDGE = """
#[cfg_attr(flux, flux::refined_by(n: int))]
struct FdWriteVmExtent<'a> {
    #[cfg_attr(flux, flux::field(*const{p: p.addr > 0 && p.base <= p.addr
        && n <= p.size && n <= isize::MAX && p.addr + n <= usize::MAX} u8))]
    ptr: *const u8,
    #[cfg_attr(flux, flux::field(usize[n]))]
    len: usize,
    borrow: core::marker::PhantomData<&'a ()>,
}

#[cfg_attr(flux, flux::trusted)]
fn fd_write_vm_extent<'a>(memory: &'a MemoryRanges<'_>) -> FdWriteVmExtent<'a> {
    let definition = memory.store[memory.memory.instance].memory(memory.memory.index);
    FdWriteVmExtent {
        ptr: definition.base.as_ptr(),
        len: definition.current_length(),
        borrow: core::marker::PhantomData,
    }
}
"""


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    shape = json.loads(SHAPE.read_text())
    constructor = json.loads(CONSTRUCTOR.read_text())
    if (gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline"
            or shape["status"] != "numeric-carrier-controlled-VM-open"
            or shape["probe_sha256"] != sha((HERE / "check_vm_bridge_shape.py").read_bytes())
            or constructor["status"] != "diagnostic-controls-passed-M1-open"
            or constructor["spec_sha256"] != sha((HERE / "immutable_slice_specs.rs").read_bytes())):
        raise RuntimeError("M0, numeric carrier and immutable constructor controls must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Compatibility drivers are not permitted")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    files, provenance = prepare(OUTPUT / "wasmtime")
    data = files["data"]
    original = data.read_text()
    before = ("        let definition = self.store[self.memory.instance].memory(self.memory.index);\n"
              "        // SAFETY: the store owns this non-shared memory, and this borrow of\n"
              "        // `self` excludes modification through it.\n"
              "        unsafe { slice::from_raw_parts(definition.base.as_ptr(), definition.current_length()) }")
    after = ("        let extent = fd_write_vm_extent(self);\n"
             "        // SAFETY: the diagnostic bridge assumes the original VM obligations.\n"
             "        unsafe { slice::from_raw_parts(extent.ptr, extent.len) }")
    if original.count(before) != 1:
        raise RuntimeError("Original accessor no longer matches the diagnostic")
    transformed = original.replace(before, after, 1)
    data.write_text(transformed)
    bridge = data.with_name("fd_write_m1_vm_bridge.rs")
    bridge.write_text(BRIDGE)
    source = OUTPUT / "wasmtime/src/runtime/memory.rs"
    with source.open("a") as output:
        output.write('\ninclude!("fd_write_m1_vm_bridge.rs");\n')

    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    report = {
        "claim": "Transformed accessor under a trusted VM bridge; no original-body or M1 proof",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "snapshot": provenance,
        "transformed_data_sha256": sha(data.read_bytes()),
        "trusted_bridge_sha256": sha(bridge.read_bytes()),
        "shape_probe_sha256": shape["probe_sha256"],
        "constructor_spec_sha256": constructor["spec_sha256"],
        "flags": FLAGS,
        "trust": "The unverified bridge assumes that the actual selected store/instance/index "
                 "lookup returns a live, initialized, stable, unshared allocation whose base "
                 "and current length satisfy all numeric constructor premises for the borrow. "
                 "Its body and the allocator are not verified; raw pointer refinements do not "
                 "encode allocation identity, provenance, initialization or lifetime.",
        "status": "running",
        "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wasmtime",
               "--no-default-features", "--features", "runtime,component-model,async",
               "--lib", "--", "--cfg", "fd_write_m1_witness"]
    base_env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0",
                    CARGO_TERM_COLOR="never", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
                    FD_WRITE_M1_CRATE="wasmtime", FD_WRITE_M1_SNAPSHOT=str(OUTPUT / "wasmtime"),
                    FD_WRITE_M1_IMMUTABLE_SPEC_MANIFEST=str(CONSTRUCTOR),
                    FD_WRITE_M1_SELECTORS=json.dumps(["glob:" + str(data.relative_to(ROOT))]))

    def attempt(name, expected=1, include_len=False):
        output = OUTPUT / name
        output.mkdir(exist_ok=True)
        case = {"name": name, "source_sha256": sha(data.read_bytes()),
                "expected_checked": expected, "runs": []}
        report["cases"].append(case)
        for mode in ("ordinary", "flux"):
            env = dict(base_env, FD_WRITE_M1_MODE=mode, FD_WRITE_M1_CASE_OUTPUT=str(output))
            if include_len:
                env["FD_WRITE_M1_SELECTORS"] = json.dumps([
                    "glob:" + str(path.relative_to(ROOT)) for path in (data, files["len"])
                ])
            current = command + ["--cfg", "fd_write_vm_bridge_" + name.replace("-", "_") + "_" + mode]
            code, log = run(current, env, output, mode)
            case["runs"].append({"mode": mode, "command": current, "exit_code": code})
            record()
            if mode == "ordinary" and code:
                raise RuntimeError(name + ": ordinary Rust compilation failed")
            if mode == "flux":
                case["status"] = classify(code, log, expected)
                case["summaries"] = SUMMARY.findall(log)
                if CRASH.search(log) or case["status"] not in (
                    "positive-checked-mutations-required", "open-refinement-obligation"
                ):
                    raise RuntimeError(name + ": unexpected checker result")
                record()
                return case, log

    record()
    try:
        positive, _ = attempt("positive")
        if positive["status"] == "positive-checked-mutations-required":
            before_length = "slice::from_raw_parts(extent.ptr, extent.len)"
            if transformed.count(before_length) != 1:
                raise RuntimeError("Missing constructor mutation anchor")
            data.write_text(transformed.replace(
                before_length, "slice::from_raw_parts(extent.ptr, usize::MAX)", 1
            ))
            try:
                negative, log = attempt("oversized-length")
            finally:
                data.write_text(transformed)
            if (negative["status"] != "open-refinement-obligation"
                    or "a precondition cannot be proved" not in log
                    or "slice::from_raw_parts(extent.ptr, usize::MAX)" not in log):
                raise RuntimeError("Oversized constructor length was not rejected")
            report["status"] = "transformed-accessor-conditional-M1-open"
            constructor_call = "        unsafe { slice::from_raw_parts(extent.ptr, extent.len) }"
            checked_call = ("        let bytes = unsafe { slice::from_raw_parts(extent.ptr, extent.len) };\n"
                            "        fd_write_vm_assert(bytes.len() == extent.len);\n"
                            "        bytes")
            helper = ("\n#[cfg_attr(flux, flux::sig(fn(bool[true])))]\n"
                      "fn fd_write_vm_assert(_: bool) {}\n")
            if transformed.count(constructor_call) != 1:
                raise RuntimeError("Missing constructor comparison anchor")
            instrumented = transformed.replace(constructor_call, checked_call, 1) + helper
            data.write_text(instrumented)
            exact, _ = attempt("exact-length", expected=2)
            if exact["status"] == "positive-checked-mutations-required":
                data.write_text(instrumented.replace(
                    "slice::from_raw_parts(extent.ptr, extent.len)",
                    "slice::from_raw_parts(extent.ptr, 0)", 1
                ))
                wrong, log = attempt("zero-length", expected=2)
                if (wrong["status"] != "open-refinement-obligation"
                        or "a precondition cannot be proved" not in log
                        or "fd_write_vm_assert(bytes.len() == extent.len)" not in log):
                    raise RuntimeError("Zero-length constructor was not rejected at the helper")
                report["exact_length"] = "instrumented equality checked under bridge and constructor"
            else:
                report["exact_length"] = "instrumented equality remains open"
            comparison = ("        let extent = fd_write_vm_extent(self);\n"
                          "        fd_write_vm_assert(extent.len == self.len());\n")
            comparison_text = transformed.replace(
                "        let extent = fd_write_vm_extent(self);\n", comparison, 1
            ) + helper
            data.write_text(comparison_text)
            same_extent, _ = attempt("bridge-versus-len", expected=3, include_len=True)
            if same_extent["status"] == "positive-checked-mutations-required":
                data.write_text(comparison_text.replace(
                    "fd_write_vm_assert(extent.len == self.len())",
                    "fd_write_vm_assert(0 == self.len())", 1
                ))
                wrong, log = attempt("wrong-bridge-versus-len", expected=3, include_len=True)
                if (wrong["status"] != "open-refinement-obligation"
                        or "a precondition cannot be proved" not in log
                        or "fd_write_vm_assert(0 == self.len())" not in log):
                    raise RuntimeError("Wrong length was not rejected at the helper")
                report["bridge_versus_len"] = "instrumented equality checked under bridge"
            else:
                report["bridge_versus_len"] = "instrumented equality remains open"
            equality_bridge = BRIDGE.replace(
                "#[cfg_attr(flux, flux::trusted)]\nfn fd_write_vm_extent<'a>"
                "(memory: &'a MemoryRanges<'_>)",
                "#[cfg_attr(flux, flux::sig(fn(&MemoryRanges, usize[@n]) -> FdWriteVmExtent[n]))]\n"
                "#[cfg_attr(flux, flux::trusted)]\nfn fd_write_vm_extent<'a>"
                "(memory: &'a MemoryRanges<'_>, _observed_len: usize)",
                1,
            )
            if equality_bridge == BRIDGE:
                raise RuntimeError("Missing equality bridge signature anchor")
            bridge.write_text(equality_bridge)
            equality_call = ("        let selected_len = self.len();\n"
                             "        let extent = fd_write_vm_extent(self, selected_len);\n"
                             "        fd_write_vm_assert(extent.len == selected_len);\n")
            equality_text = transformed.replace(
                "        let extent = fd_write_vm_extent(self);\n", equality_call, 1
            ) + helper
            if equality_text.count("fd_write_vm_extent(") != 1:
                raise RuntimeError("The equality bridge must have exactly one designated call")
            report["equality_bridge"] = {
                "sha256": sha(equality_bridge.encode()),
                "trust": "Only the designated call passes the same receiver's len result. "
                         "The trusted signature cannot express that requirement and would "
                         "be unsound for arbitrary observed lengths; no other call is permitted. "
                         "Equality and VM validity are assumed, not proved.",
            }
            data.write_text(equality_text)
            equality, _ = attempt("assumed-selected-length", expected=3, include_len=True)
            if equality["status"] == "positive-checked-mutations-required":
                data.write_text(equality_text.replace(
                    "fd_write_vm_assert(extent.len == selected_len)",
                    "fd_write_vm_assert(0 == selected_len)", 1
                ))
                wrong, log = attempt("wrong-selected-length", expected=3, include_len=True)
                if (wrong["status"] != "open-refinement-obligation"
                        or "a precondition cannot be proved" not in log
                        or "fd_write_vm_assert(0 == selected_len)" not in log):
                    raise RuntimeError("Wrong selected length was not rejected at the helper")
                report["assumed_selected_length"] = "equality checked only under explicit trust"
            else:
                report["assumed_selected_length"] = "conditional equality remains open"
            combined_call = checked_call.replace(
                "bytes.len() == extent.len", "bytes.len() == selected_len", 1
            )
            combined_text = equality_text.replace(constructor_call, combined_call, 1)
            if combined_text == equality_text:
                raise RuntimeError("Missing selected-length constructor anchor")
            data.write_text(combined_text)
            combined, _ = attempt("selected-slice-length", expected=3, include_len=True)
            if combined["status"] == "positive-checked-mutations-required":
                data.write_text(combined_text.replace(
                    "slice::from_raw_parts(extent.ptr, extent.len)",
                    "slice::from_raw_parts(extent.ptr, 0)", 1
                ))
                wrong, log = attempt("wrong-selected-slice-length", expected=3, include_len=True)
                if (wrong["status"] != "open-refinement-obligation"
                        or "a precondition cannot be proved" not in log
                        or "fd_write_vm_assert(bytes.len() == selected_len)" not in log):
                    raise RuntimeError("Wrong selected slice length was not rejected at the helper")
                report["selected_slice_length"] = "instrumented composition checked under explicit trust"
            else:
                report["selected_slice_length"] = "instrumented composition remains open"
            bridge.write_text(BRIDGE)
            data.write_text(transformed)
        else:
            report["status"] = "transformed-accessor-open"
            report["mutation"] = "not attempted: positive did not pass"
        record()
    except Exception as error:
        report.update(status="diagnostic-failed", reason=str(error))
        record()
        raise


if __name__ == "__main__":
    raise RuntimeError("Historical trusted bridge disabled by the stock-only continuation rule")
