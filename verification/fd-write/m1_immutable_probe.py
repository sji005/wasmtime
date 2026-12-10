#!/usr/bin/env python3
"""Runner-only, file-isolated snapshot diagnostic using stock Flux selectors.

Method placement changes only in the disposable snapshot. Exact method text,
all other methods, and the full crate remain present; production is not edited.
This is not a proof of the original source arrangement or complete fd_write.
"""

import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET
from m1_probe import classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m1-immutable"
WITNESS = """

/// Verification-only caller with a checked true-result obligation.
/// Invokes the unchanged production methods on the same borrowed receiver.
#[cfg(fd_write_m1_witness)]
#[cfg_attr(flux, flux::sig(fn(&MemoryRanges) -> bool[true]))]
pub fn fd_write_m1_extent_witness(memory: &MemoryRanges<'_>) -> bool {
    let expected = memory.len();
    let bytes = memory.data();
    bytes.len() == expected
}
"""


def prepare(snapshot):
    shutil.copytree(ROOT / "crates/wasmtime", snapshot, dirs_exist_ok=True)
    source = snapshot / "src/runtime/memory.rs"
    original = source.read_text()
    anchors = {
        "len": ("    /// The length of the memory, in bytes.\n    pub fn len(&self)",
                "\n    /// Whether the memory is empty."),
        "data": ("    /// All of the memory, for reading.",
                 "\n    /// `range` of the memory, for reading, or an error if it is out of"),
    }
    relocated = original
    files, methods = {}, {}
    for name, (start, end) in anchors.items():
        assert original.count(start) == 1 and original.count(end) == 1
        at = original.index(start)
        text = original[at:original.index(end, at)]
        assert relocated.count(text) == 1
        relocated = relocated.replace(text, "", 1)
        path = source.with_name("fd_write_m1_" + name + ".rs")
        path.write_text("impl<'a> MemoryRanges<'a> {\n" + text + "\n}\n")
        assert path.read_text() == "impl<'a> MemoryRanges<'a> {\n" + text + "\n}\n"
        files[name] = path
        methods[name] = {"source_start_line": original[:at].count("\n") + 1,
                         "exact_method_text_sha256": sha(text.encode()),
                         "unchanged_text": True}
    files["witness"] = source.with_name("fd_write_m1_witness.rs")
    files["witness"].write_text(WITNESS)
    includes = "".join('\ninclude!("' + p.name + '");\n' for p in files.values())
    source.write_text(relocated + includes)
    assert source.read_text() == relocated + includes
    # Verify the full crate snapshot differs only at the declared files.
    for path in (ROOT / "crates/wasmtime").rglob("*"):
        if path.is_file() and path.relative_to(ROOT / "crates/wasmtime").as_posix() != "src/runtime/memory.rs":
            assert (snapshot / path.relative_to(ROOT / "crates/wasmtime")).read_bytes() == path.read_bytes()
    return files, {"original_source_sha256": sha(original.encode()),
                   "snapshot_source_sha256": sha(source.read_bytes()),
                   "relocated_methods": methods,
                   "included_files": {k: {"path": str(v.relative_to(ROOT)),
                                          "sha256": sha(v.read_bytes())} for k, v in files.items()}}


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("All compilation/verification runs on x86-64 Linux Actions")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified pinned M0 controls must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("A compatibility driver is not permitted")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    files, provenance = prepare(OUTPUT / "wasmtime")
    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    report = {
        "claim": "File-isolated immutable snapshot diagnostics; original arrangement and full M1 remain open",
        "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "checker": "unmodified pinned Flux", "flags": FLAGS,
        "selection": "existing file globs only; no span/name selection, exclusion attribute or checker patch",
        "snapshot": provenance,
        "features": ["--no-default-features", "--features", "runtime,component-model,async"],
        "expected_bodies": {"len": ["MemoryRanges::len"], "data": ["MemoryRanges::data"],
                            "witness": ["fd_write_m1_extent_witness"],
                            "combined": ["MemoryRanges::len", "MemoryRanges::data", "fd_write_m1_extent_witness"]},
        "excluded_obligations": ["all other crate bodies including mutable MemoryRanges helpers",
                                 "selected VM allocation identity and exact extent", "Wiggle as_slice",
                                 "metadata and generated result store", "full P1/std configuration"],
        "trust_limit": "Flux counts excluded local bodies as trusted; their contracts are not established here. Individual caller checks are conditional on excluded callees; only a passing combined group checks all three selected bodies together. VM dependencies and primitive specifications remain inherited boundaries.",
        "production_runtime_changes": [], "new_trusted_specifications": [],
        "status": "running", "cases": [],
    }
    save(OUTPUT / "result.json", report)
    base_env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22",
                    CARGO_INCREMENTAL="0", CARGO_TERM_COLOR="never",
                    RUSTC_WORKSPACE_WRAPPER=str(wrapper), FD_WRITE_M1_CRATE="wasmtime",
                    FD_WRITE_M1_SNAPSHOT=str(OUTPUT / "wasmtime"))
    command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wasmtime",
               *report["features"], "--lib", "--", "--cfg", "fd_write_m1_witness"]

    def attempt(name, selected, mutation=False):
        output = OUTPUT / name
        output.mkdir(exist_ok=True)
        selectors = ["glob:" + str(files[k].relative_to(ROOT)) for k in selected]
        case = {"name": name, "selectors": selectors, "expected_checked_bodies": len(selected),
                "mutation": mutation, "runs": [], "status": "running"}
        report["cases"].append(case)
        env = dict(base_env, FD_WRITE_M1_CASE_OUTPUT=str(output),
                   FD_WRITE_M1_SELECTORS=json.dumps(selectors))
        for mode in ("ordinary", "flux"):
            env["FD_WRITE_M1_MODE"] = mode
            current = command + ["--cfg", "fd_write_m1_immutable_" + name.replace("-", "_") + "_" + mode]
            code, log = run(current, env, output, mode)
            case["runs"].append({"mode": mode, "command": current, "exit_code": code})
            if mode == "ordinary" and code:
                case["status"] = "infrastructure-ordinary-failed"
            elif mode == "flux":
                case["status"] = classify(code, log, len(selected))
                case["summaries"] = SUMMARY.findall(log)
                print(name + ": " + case["status"], flush=True)
                print("\n".join(x for x in log.splitlines() if x.lstrip().startswith(("error", "summary."))), flush=True)
            save(OUTPUT / "result.json", report)
            if code and (mode == "ordinary" or CRASH.search(log)):
                report["status"] = "stopped-on-" + case["status"]
                save(OUTPUT / "result.json", report)
                return None
        return case

    for name in ("len", "data", "witness", "combined"):
        selected = list(files) if name == "combined" else [name]
        if attempt(name, selected) is None:
            return 3
    combined = report["cases"][-1]
    if combined["status"] == "positive-checked-mutations-required":
        # Neither unsafe mutant is executed. Ordinary Rust must accept each;
        # only a genuine refinement rejection counts as a control result.
        for name, key, before, after in (
            ("false-witness", "witness", "    bytes.len() == expected\n", "    false\n"),
            ("inequality-witness", "witness", "    bytes.len() == expected\n", "    bytes.len() != expected\n"),
            ("wrong-width", "data", "definition.current_length())", "definition.current_length() + 1)"),
        ):
            path = files[key]
            text = path.read_text()
            assert text.count(before) == 1
            path.write_text(text.replace(before, after, 1))
            try:
                control = attempt(name, list(files), mutation=True)
            finally:
                path.write_text(text)
            if control is None:
                return 3
            control["accepted_refinement_rejection"] = control["status"] == "open-refinement-obligation"
        report["status"] = "snapshot-group-and-controls-checked-full-M1-open" if all(
            c.get("accepted_refinement_rejection") for c in report["cases"] if c["mutation"]
        ) else "open-snapshot-control-failure"
    else:
        report["status"] = "open-immutable-snapshot-obligations"
        report["mutations"] = "not attempted: combined positive did not pass"
    save(OUTPUT / "result.json", report)
    return 0 if report["status"] == "snapshot-group-and-controls-checked-full-M1-open" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        (OUTPUT / "infrastructure-error.txt").write_text(repr(error) + "\n")
        result = OUTPUT / "result.json"
        if result.is_file():
            report = json.loads(result.read_text())
            report.update(status="infrastructure-failed", reason=repr(error))
            save(result, report)
        raise
