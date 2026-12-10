#!/usr/bin/env python3
"""Runner-only M1 original-body checks; every non-proof stays visibly open.

No checker patch, new extern spec, simplified production implementation or
trusted local wrapper is introduced. A temporary Wasmtime snapshot appends
one untrusted caller assertion. Existing method bodies remain byte-identical.
"""

import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUTPUT = ROOT / "artifacts/fd-write/m1"
TARGET = "x86_64-unknown-linux-gnu"
FLAGS = ["-Fcheck-overflow=strict", "-Fallow-raw-deref=none",
         "-Fstd-extern-specs=on", "-Ffixpoint-timeout=30"]
CRASH = re.compile(r"internal (?:compiler|flux) error|panicked at", re.I)
REJECTION = re.compile(r"error\[E0999\]: (?:refinement type error|arithmetic operation may (?:over|under)flow|assertion might fail: possible out-of-bounds access)")
SUMMARY = re.compile(r"(\d+) checked; (\d+) trusted; (\d+) ignored\. (\d+) constraints solved")
WITNESS = """

/// Verification-only caller; neither a model implementation nor a trusted body.
/// Invokes the unchanged production methods on the same borrowed receiver.
#[cfg(fd_write_m1_witness)]
pub fn fd_write_m1_extent_witness(memory: &MemoryRanges<'_>) {
    let expected = memory.len();
    let bytes = memory.data();
    assert!(bytes.len() == expected);
}
"""


def isolate_memory_snapshot(source):
    """Remove unrelated mutable siblings only in the runner snapshot.

    This permits an isolated positive check for immutable len/data and the
    extent witness. It does not change the original source or claim that any
    removed method was verified.
    """
    text = source.read_text()
    public_mut = "    pub fn data_range_mut<'a, T: 'static>("
    start = text.find(public_mut)
    if start < 0:
        raise RuntimeError("Missing public data_range_mut isolation anchor")
    comment = text.rfind("\n    /// Like [`Memory::data_and_store_mut`]", 0, start)
    if comment >= 0:
        start = comment
    end = text.find("\n    }\n", start)
    if end < 0:
        raise RuntimeError("Missing public data_range_mut isolation end")
    text = text[:start] + text[end + len("\n    }\n"):]
    for anchor in (
        "    pub fn data_range_mut(&mut self, range: Range<usize>)",
        "    pub fn data_range(&self, range: Range<usize>)",
        "    fn into_range_mut(self, range: Range<usize>)",
    ):
        start = text.find(anchor)
        if start < 0:
            raise RuntimeError("Missing MemoryRanges isolation anchor: " + anchor)
        if anchor.startswith("    pub fn data_range"):
            marker = ("\n    /// `range` of the memory, for modification."
                      if "mut" in anchor
                      else "\n    /// `range` of the memory, for reading.")
            comment = text.rfind(marker, 0, start)
            if comment >= 0:
                start = comment
        end = text.find("\n    }\n", start)
        if end < 0:
            raise RuntimeError("Missing MemoryRanges isolation end: " + anchor)
        text = text[:start] + text[end + len("\n    }\n"):]
    for cfg in (
        '    #[cfg_attr(flux, flux::sig(fn(MemoryRanges, Range<usize>[@r])',
    ):
        start = text.find(cfg)
        if start >= 0:
            end = text.find("\n", start)
            text = text[:start] + text[end + 1:]
    text = text.replace(
        "    /// `range` of the memory, for reading, or an error if it is out of\n"
        "    /// bounds.\n\n",
        "",
    )
    text = text.replace(
        "    /// `range` of the memory, for modification, or an error if it is out of\n"
        "    /// bounds. Only this range is considered modified.\n\n",
        "",
    )
    source.write_text(text)


def isolate_wiggle_snapshot(source):
    """Add a diagnostic accessor and remove the mutable as_slice sibling."""
    text = source.read_text()
    start = text.find("    pub fn as_slice_mut(")
    if start < 0:
        raise RuntimeError("Missing wiggle as_slice_mut isolation anchor")
    end = text.find("\n    }\n", start)
    if end < 0:
        raise RuntimeError("Missing wiggle as_slice_mut isolation end")
    text = text[:start] + text[end + len("\n    }\n"):]
    cfg = text.find("    #[cfg_attr(flux, flux::sig(fn(&mut GuestMemory")
    if cfg >= 0:
        cfg_end = text.find("\n", cfg)
        text = text[:cfg] + text[cfg_end + 1:]
    text = text.replace(
        "    /// Attempts return `ptr` as a raw slice of mutable bytes in wasm linear\n"
        "    /// memory.\n"
        "    ///\n"
        "    /// Like [`GuestMemory::as_slice`] this only works for `Unshared` memories\n"
        "    /// and will not work for `Shared` memories.\n",
        "",
    )
    text = text.replace(
        "        let range = self.validate_range::<u8>(ptr.pointer.0, ptr.pointer.1)?;\n"
        "        match self {",
        "        let (offset, len) = ptr.slice_parts();\n"
        "        let range = self.validate_range::<u8>(offset, len)?;\n"
        "        match self {",
        1,
    )
    anchor = "impl<T> GuestPtr<[T]> {\n"
    if text.count(anchor) != 1:
        raise RuntimeError("Ambiguous GuestPtr<[u8]> snapshot")
    text = text.replace(
        anchor,
        anchor
        + "\n"
        + "    /// Runner-only diagnostic accessor for checking the associated tuple pointer.\n"
        + "    fn slice_parts(self) -> (u32, u32) {\n"
        + "        self.pointer\n"
        + "    }\n",
        1,
    )
    source.write_text(text)


def sha(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def wrap(args):
    compiler, *rustargs = args
    selected = os.environ["FD_WRITE_M1_CRATE"]
    crate = rustargs[rustargs.index("--crate-name") + 1] if "--crate-name" in rustargs else None
    if crate != selected:
        return subprocess.run([compiler, *rustargs], close_fds=False).returncode
    output = Path(os.environ["FD_WRITE_M1_CASE_OUTPUT"])
    package = {"wasmtime": "wasmtime", "wiggle": "wiggle", "wasmtime_wasi": "wasi"}[selected]
    original = f"crates/{package}/src/lib.rs"
    matches = [i for i, value in enumerate(rustargs)
               if value.endswith(original) or value == str(ROOT / original)]
    if len(matches) != 1:
        raise RuntimeError("Unexpected Cargo source context")
    rustargs[matches[0]] = str(Path(os.environ["FD_WRITE_M1_SNAPSHOT"]) / "src/lib.rs")
    mode = os.environ["FD_WRITE_M1_MODE"]
    command = [compiler, *rustargs]
    if mode == "flux":
        command = ["flux", *rustargs, "--cfg", "flux", *FLAGS,
                   "-Ffull-compilation=on", f"-Flog-dir={output / 'flux-log'}",
                   *("-Finclude=" + name for name in
                     json.loads(os.environ["FD_WRITE_M1_SELECTORS"]))]
        # Load only the inherited, reviewed File/Range specs, unchanged.
        primitive = json.loads(Path(os.environ["FD_READ_PRIMITIVE_MANIFEST"]).read_text())
        command += ["-Zunstable-options"]
        for kind in ("rmeta", "rlib"):
            command += ["--extern", "force:fd_read_file_primitive=" + primitive["artifacts"][kind]]
        command += ["-L", "dependency=" + str(Path(primitive["artifacts"]["rmeta"]).parent)]
        immutable_manifest = os.environ.get("FD_WRITE_M1_IMMUTABLE_SPEC_MANIFEST")
        if immutable_manifest:
            immutable = json.loads(Path(immutable_manifest).read_text())
            required = {"borrowed-positive": "passed", "borrowed-wrong-length": "rejected-as-expected"}
            cases = {case["name"]: case.get("status") for case in immutable["cases"]}
            if immutable["status"] != "diagnostic-controls-passed-M1-open" or any(
                cases.get(name) != status for name, status in required.items()
            ):
                raise RuntimeError("Immutable constructor controls have not passed")
            for kind in ("rmeta", "rlib"):
                command += [
                    "--extern",
                    "force:fd_write_immutable_slice_spec=" + immutable["spec_artifacts"][kind],
                ]
            command += [
                "-L", "dependency=" + str(Path(immutable["spec_artifacts"]["rmeta"]).parent),
            ]
        nonnull_manifest = os.environ.get("FD_WRITE_M1_NONNULL_SPEC_MANIFEST")
        if nonnull_manifest:
            nonnull = json.loads(Path(nonnull_manifest).read_text())
            required = {"address-positive": "passed", "address-exact": "passed",
                        "address-zero": "rejected-as-expected"}
            cases = {case["name"]: case.get("status") for case in nonnull["cases"]}
            if (nonnull["status"] != "diagnostic-controls-passed-M1-open"
                    or nonnull["spec_sha256"] != sha((HERE / "nonnull_primitive_specs.rs").read_bytes())
                    or any(cases.get(name) != status for name, status in required.items())):
                raise RuntimeError("Address-preservation contract controls have not passed")
            for kind in ("rmeta", "rlib"):
                command += [
                    "--extern",
                    "force:fd_write_nonnull_primitive_spec=" + nonnull["spec_artifacts"][kind],
                ]
            command += [
                "-L", "dependency=" + str(Path(nonnull["spec_artifacts"]["rmeta"]).parent),
            ]
    compiler_cwd = os.environ.get("FD_WRITE_M1_COMPILER_CWD")
    if compiler_cwd is not None:
        assert Path(compiler_cwd).is_absolute()
        # Cargo's output and dependency paths must stay absolute when changing
        # only the compiler's source-map working directory for selection.
        assert Path(rustargs[rustargs.index("--out-dir") + 1]).is_absolute()
        for i, value in enumerate(command):
            if value == "--extern" and "=" in command[i + 1]:
                assert Path(command[i + 1].split("=", 1)[1]).is_absolute()
            if value == "-L":
                assert Path(command[i + 1].split("=", 1)[-1]).is_absolute()
        if mode == "flux":
            # Stock Flux creates a temporary directory beneath lean-dir even
            # with Lean checking disabled. Keep it in this case's artifacts.
            command += ["-Flean-dir=" + str(output)]
    save(output / f"{mode}-compiler-invocation.json", command)
    save(output / f"{mode}-compiler-context.json", {
        "working_directory": compiler_cwd or os.getcwd(),
        "source": rustargs[matches[0]], "output_paths_from_cargo": True,
    })
    return subprocess.run(command, cwd=compiler_cwd, close_fds=False).returncode


def run(command, env, output, name):
    print("+", " ".join(command), flush=True)
    try:
        result = subprocess.run(command, cwd=ROOT, env=env, text=True,
                                capture_output=True, timeout=900)
        code, log = result.returncode, result.stdout + result.stderr
    except subprocess.TimeoutExpired as error:
        def decode(value):
            return value.decode(errors="replace") if isinstance(value, bytes) else (value or "")
        code = 124
        log = decode(error.stdout) + decode(error.stderr) + "\nProbe timed out.\n"
    (output / (name + ".log")).write_text(log)
    return code, log


def discover(hir, package, methods):
    # rustc's own HIR gives exact inherent-impl DefPaths; stock Flux performs
    # substring matching. Do not guess impl numbers or use crashing span selectors.
    owners = list(re.finditer(r"owner_id: DefId\(0:\d+ ~ [^\n]*?\)", hir))
    impls = []
    for i, owner in enumerate(owners):
        chunk = hir[owner.end():owners[i + 1].start() if i + 1 < len(owners) else len(hir)]
        path = re.search(r" ~ ([^\n]+)\)$", owner[0])[1]
        if (re.search(r"::memory::\{impl#\d+\}$", path)
                and re.search(r"ident: MemoryRanges(?:#\d+)?[,\s]", chunk)):
            impls.append(path)
    if package == "wasmtime":
        if len(impls) != 1:
            raise RuntimeError(f"Expected one inherent MemoryRanges HIR owner, found {impls}")
        prefix = impls[0].split("::", 1)[1]
        selectors = [prefix + "::" + method for method in methods]
        for selector in selectors:
            if not any(selector + ")" in owner[0] for owner in owners):
                raise RuntimeError("Missing exact method HIR owner: " + selector)
        witness = sorted({re.search(r" ~ ([^\n]+)\)$", x[0])[1].split("::", 1)[1]
                          for x in owners if x[0].endswith("::fd_write_m1_extent_witness)")})
        if len(witness) != 1:
            raise RuntimeError("Missing unique extent-witness HIR owner")
        all_paths = [re.search(r" ~ ([^\n]+)\)$", x[0])[1].split("::", 1)[1] for x in owners]
        exact_impl_owner = impls[0].split("::", 1)[1]
        exact_paths = []
        for method in methods:
            candidates = sorted({
                path for path in all_paths
                if path.startswith(exact_impl_owner + "::")
                and path.endswith("::" + method)
            })
            if len(candidates) != 1:
                raise RuntimeError(
                    f"Missing unique isolated MemoryRanges::{method} HIR owner: {candidates}"
                )
            exact_paths += candidates
        matched = sorted(set(exact_paths) | set(witness))
        # Def names use the normal inherent impl's self type, not the HIR impl
        # number. Select only len, data and the verification witness.
        return [
            *exact_paths,
            "runtime::memory::fd_write_m1_extent_witness",
        ], matched
    # Wiggle method names are unique in the original crate. Include the range
    # validator's body as well as its caller; dependency contracts stay explicit.
    selectors = []
    for method in methods:
        candidates = sorted({re.search(r" ~ ([^\n]+)\)$", x[0])[1].split("::", 1)[1]
                             for x in owners if x[0].endswith("::" + method + ")")})
        if len(candidates) != 1:
            raise RuntimeError(f"Expected one {method} HIR owner, found {candidates}")
        selectors += candidates
    all_paths = [re.search(r" ~ ([^\n]+)\)$", x[0])[1].split("::", 1)[1] for x in owners]
    matched = sorted({path for path in all_paths if any(s in path for s in selectors)})
    return methods, matched


def classify(code, log, expected):
    if CRASH.search(log):
        return "checker-crash"
    if code == 124 or re.search(r"unsupported|not supported|not yet implemented|timed out", log, re.I):
        return "open-checker-limitation"
    if code:
        return "open-refinement-obligation" if REJECTION.search(log) else "open-compiler-or-specification-diagnostic"
    summaries = SUMMARY.findall(log)
    if len(summaries) != 1 or int(summaries[0][0]) != expected or int(summaries[0][2]) != 0:
        return "open-unexpected-proof-coverage"
    return "positive-checked-mutations-required"


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("M1 compilation and verification run only on x86-64 Linux Actions")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified pinned M0 controls must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("A compatibility driver is not permitted")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    report = {
        "claim": "First M1 original-body obligations only; no complete fd_write theorem",
        "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "checker": "unmodified pinned Flux; strict overflow; raw dereference forbidden",
        "external_specs": "unchanged inherited File/Range specs only",
        "data_contract_limit": "slice length <= isize::MAX alone does not establish selected allocation identity or exact extent",
        "as_slice_contract_limit": "slice-backed bound only; Ranges extent and exact payload length remain open",
        "witness": "untrusted assertion data().len() == len(); no assumed relationship",
        "production_runtime_changes": [], "new_trusted_specifications": [],
        "status": "running", "cases": [],
    }
    save(OUTPUT / "result.json", report)
    configurations = [
        ("memory-data", "wasmtime", "src/runtime/memory.rs",
         ["--no-default-features", "--features", "runtime,component-model,async"],
         ["len", "data"]),
        ("guest-as-slice", "wiggle", "src/lib.rs",
         ["--no-default-features", "--features", "wasmtime,wasmtime/runtime,wasmtime/std"],
         ["as_slice", "validate_range"]),
    ]
    for name, package, relative, features, methods in configurations:
        output = OUTPUT / name
        output.mkdir(exist_ok=True)
        snapshot = output / package
        shutil.copytree(ROOT / "crates" / package, snapshot, dirs_exist_ok=True)
        source = snapshot / relative
        original = source.read_text()
        if package == "wasmtime":
            isolate_memory_snapshot(source)
            source.write_text(source.read_text() + WITNESS)
        else:
            isolate_wiggle_snapshot(source)
        case = {"name": name, "package": package, "features": features,
                "production_source_sha256": sha(original.encode()),
                "snapshot_source_sha256": sha(source.read_bytes()),
                "isolated_snapshot_source_sha256": sha(source.read_bytes()),
                "snapshot_mode": "isolated runner-only diagnostic snapshot",
                "witness_appended": package == "wasmtime", "runs": [], "status": "running"}
        report["cases"].append(case)
        env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22",
                   CARGO_INCREMENTAL="0", CARGO_TERM_COLOR="never",
                   RUSTC_WORKSPACE_WRAPPER=str(wrapper), FD_WRITE_M1_CRATE=package,
                   FD_WRITE_M1_SNAPSHOT=str(snapshot), FD_WRITE_M1_CASE_OUTPUT=str(output))
        command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", package,
                   *features, "--lib", "--", "--cfg", "fd_write_m1_witness"]
        for mode in ("ordinary", "hir", "flux"):
            env["FD_WRITE_M1_MODE"] = mode
            current = command + ["--cfg", "fd_write_m1_" + mode]
            if mode == "hir":
                current += ["-Zunpretty=hir-tree"]
            code, log = run(current, env, output, mode)
            case["runs"].append({"mode": mode, "command": current, "exit_code": code})
            if mode == "hir" and not code:
                selectors, matched = discover(log, package, methods)
                case["selectors"] = selectors
                case["matched_hir_owners"] = matched
                case["selector_limit"] = "Stock Flux uses substring matching; prefix siblings remain explicitly included"
                env["FD_WRITE_M1_SELECTORS"] = json.dumps(["def:" + name for name in selectors])
            if mode == "flux":
                case["status"] = classify(code, log, len(case["matched_hir_owners"]))
                case["summaries"] = SUMMARY.findall(log)
                print(name + ": " + case["status"], flush=True)
                print("\n".join(x for x in log.splitlines() if x.lstrip().startswith(("error", "summary."))), flush=True)
                # A positive result must subsequently reject a Rust-compilable
                # mutation. No mutation runs after an open/crashing positive.
                if case["status"] == "positive-checked-mutations-required":
                    before, after = (("definition.current_length())", "definition.current_length() + 1)")
                                     if package == "wasmtime" else ("&slice[range]", "&slice[range.start..range.end + 1]"))
                    text = source.read_text()
                    if package == "wasmtime":
                        anchor = "    pub fn data(&self) -> &[u8] {\n        let definition = self.store[self.memory.instance].memory(self.memory.index);"
                    else:
                        anchor = "    pub fn as_slice(&self, ptr: GuestPtr<[u8]>)"
                    start = text.index(anchor)
                    end = text.index("\n    }", start)
                    body = text[start:end]
                    if body.count(before) != 1:
                        raise RuntimeError("Mutation anchor missing/ambiguous")
                    source.write_text(text[:start] + body.replace(before, after) + text[end:])
                    mutation = {"before": before, "after": after, "runs": []}
                    case["mutation"] = mutation
                    for mutant_mode in ("ordinary", "flux"):
                        env["FD_WRITE_M1_MODE"] = mutant_mode
                        mutant_command = command + ["--cfg", "fd_write_m1_mutation_" + mutant_mode]
                        mcode, mlog = run(mutant_command, env, output, "mutation-" + mutant_mode)
                        mutation["runs"].append({"mode": mutant_mode, "command": mutant_command, "exit_code": mcode})
                        if mutant_mode == "ordinary" and mcode:
                            case["status"] = "open-mutation-not-well-typed"
                            break
                        if mutant_mode == "flux":
                            case["status"] = ("bounded-contract-and-control-checked" if mcode and mcode != 124
                                              and REJECTION.search(mlog) and not CRASH.search(mlog)
                                              and not re.search(r"unsupported|not supported", mlog, re.I)
                                              else "open-mutation-not-rejected-by-refinement")
                    source.write_text(text)
                save(OUTPUT / "result.json", report)
                if CRASH.search(log):
                    report["status"] = "stopped-on-checker-crash"
                    save(OUTPUT / "result.json", report)
                    return 3
            elif code:
                case["status"] = "infrastructure-" + mode + "-failed"
                report["status"] = case["status"]
                save(OUTPUT / "result.json", report)
                return 2
            save(OUTPUT / "result.json", report)
    report["status"] = ("limited-contracts-checked-full-M1-open"
                        if all(c["status"] == "bounded-contract-and-control-checked" for c in report["cases"])
                        else "open-M1-obligations")
    save(OUTPUT / "result.json", report)
    return 0 if report["status"] == "limited-contracts-checked-full-M1-open" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        (OUTPUT / "infrastructure-error.txt").write_text(repr(error) + "\n")
        result = OUTPUT / "result.json"
        if result.is_file():
            report = json.loads(result.read_text())
            report["status"] = "infrastructure-failed"
            report["reason"] = repr(error)
            save(result, report)
        raise
