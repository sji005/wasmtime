#!/usr/bin/env python3
"""Check the original guest range validator in a full Wiggle snapshot."""

import json
import os
from pathlib import Path
import platform
import shutil
import subprocess

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m1-range"
START = "    #[cfg_attr(flux, flux::sig(fn(&GuestMemory[@m], offset: u32, len: u32)"
END = "\n    /// Returns whether this is a shared memory or not.\n"


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified M0 must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Compatibility drivers are not permitted")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    snapshot = OUTPUT / "wiggle"
    shutil.copytree(ROOT / "crates/wiggle", snapshot, dirs_exist_ok=True)
    source = snapshot / "src/lib.rs"
    original = source.read_text()
    if original.count(START) != 1 or original.count(END) != 1:
        raise RuntimeError("Ambiguous validate_range snapshot anchors")
    start = original.index(START)
    end = original.index(END, start)
    method = original[start:end]
    included = source.with_name("fd_write_m1_range.rs")
    text = "impl<'a> GuestMemory<'a> {\n" + method + "\n}\n"
    included.write_text(text)
    source.write_text(original[:start] + original[end:] + '\ninclude!("fd_write_m1_range.rs");\n')
    for path in (ROOT / "crates/wiggle").rglob("*"):
        relative = path.relative_to(ROOT / "crates/wiggle")
        if path.is_file() and relative.as_posix() != "src/lib.rs":
            if (snapshot / relative).read_bytes() != path.read_bytes():
                raise RuntimeError(f"Unexpected snapshot change: {relative}")

    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    compiler_cwd = Path("/")
    report = {
        "claim": "Original-text range validator diagnostic; not selected-memory or M1 proof",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "checker": "unmodified pinned Flux", "flags": FLAGS,
        "original_source_sha256": sha(original.encode()),
        "original_method_sha256": sha(method.encode()),
        "snapshot_source_sha256": sha(source.read_bytes()),
        "included_source_sha256": sha(included.read_bytes()),
        "selected_body": "GuestMemory::validate_range", "expected_checked": 1,
        "compiler_working_directory": str(compiler_cwd),
        "features": ["--no-default-features", "--features", "wasmtime,wasmtime/runtime,wasmtime/std"],
        "production_runtime_changes": [], "new_trusted_specifications": [],
        "limitations": "Existing annotation only; excluded callees remain unproved. "
                       "The Ranges variant's selected-memory extent and actual accesses remain open.",
        "status": "running", "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    record()
    command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wiggle",
               *report["features"], "--lib", "--"]
    base_env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0",
                    CARGO_TERM_COLOR="never", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
                    FD_WRITE_M1_CRATE="wiggle", FD_WRITE_M1_SNAPSHOT=str(snapshot),
                    FD_WRITE_M1_COMPILER_CWD=str(compiler_cwd),
                    FD_WRITE_M1_SELECTORS=json.dumps(["glob:" + str(included.relative_to(compiler_cwd))]))

    def attempt(name):
        output = OUTPUT / name
        output.mkdir(exist_ok=True)
        case = {"name": name, "source_sha256": sha(included.read_bytes()), "runs": []}
        report["cases"].append(case)
        for mode in ("ordinary", "flux"):
            env = dict(base_env, FD_WRITE_M1_MODE=mode, FD_WRITE_M1_CASE_OUTPUT=str(output))
            current = command + ["--cfg", "fd_write_m1_range_" + name.replace("-", "_") + "_" + mode]
            code, log = run(current, env, output, mode)
            case["runs"].append({"mode": mode, "command": current, "exit_code": code})
            record()
            if mode == "ordinary" and code:
                raise RuntimeError(name + ": ordinary Rust compilation failed")
            if mode == "flux":
                case["status"] = classify(code, log, 1)
                case["summaries"] = SUMMARY.findall(log)
                print(name + ": " + case["status"], flush=True)
                print("\n".join(line for line in log.splitlines()
                                if line.lstrip().startswith(("error", "summary."))), flush=True)
                record()
                if CRASH.search(log):
                    raise RuntimeError(name + ": Flux crashed")
        return case, log

    try:
        positive, _ = attempt("positive")
        if positive["status"] == "positive-checked-mutations-required":
            for name, before, after, condition in (
                ("empty-range", "let range = offset..offset + byte_len;",
                 "let range = offset..offset;", "r.end - r.start == len * T::size_of()"),
                ("missing-bounds-error", "if oob {", "if false {",
                 "r.end <= m.slice_len"),
            ):
                if text.count(before) != 1:
                    raise RuntimeError(name + ": mutation anchor changed")
                included.write_text(text.replace(before, after, 1))
                try:
                    negative, log = attempt(name)
                finally:
                    included.write_text(text)
                if (negative["status"] != "open-refinement-obligation"
                        or "a postcondition cannot be proved" not in log
                        or condition not in log):
                    raise RuntimeError(name + ": expected postcondition was not rejected")
            report["status"] = "range-contract-checked-M1-open"
        else:
            report["status"] = "open-range-" + positive["status"]
            report["mutations"] = "not attempted: positive did not pass"
        record()
    except Exception as error:
        report["status"] = "diagnostic-failed"
        report["reason"] = str(error)
        record()
        raise


if __name__ == "__main__":
    main()
