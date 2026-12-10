#!/usr/bin/env python3
"""Diagnose the original positioned-write adapter's successful-count bound."""

import json
import os
from pathlib import Path
import platform
import shutil
import subprocess

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m2-file"
ANNOTATION = (
    "#[cfg_attr(flux, flux::sig(fn(&File, &[u8][@n], u64) -> "
    "Result<usize{v: v <= n}, io::Error>))]\n"
)


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified M0 must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Compatibility drivers are not permitted")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    snapshot = OUTPUT / "wasi"
    shutil.copytree(ROOT / "crates/wasi", snapshot, dirs_exist_ok=True)
    source = snapshot / "src/filesystem/unix.rs"
    original = source.read_text()
    anchor = "pub(crate) fn write_at_cursor_unspecified(file: &File, data: &[u8], pos: u64) -> io::Result<usize> {"
    assert original.count(anchor) == 1
    start = original.index(anchor)
    end = original.index("\n}\n", start) + len("\n}\n")
    method = original[start:end]
    included = source.with_name("fd_write_m2_positioned.rs")
    text = ANNOTATION + method
    included.write_text(text)
    source.write_text(original[:start] + original[end:] + '\ninclude!("fd_write_m2_positioned.rs");\n')
    for path in (ROOT / "crates/wasi").rglob("*"):
        relative = path.relative_to(ROOT / "crates/wasi")
        if path.is_file() and relative.as_posix() != "src/filesystem/unix.rs":
            assert (snapshot / relative).read_bytes() == path.read_bytes()

    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    compiler_cwd = Path("/")
    report = {
        "claim": "Positioned adapter success-count diagnostic only; no OS effect or M2 proof",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "checker": "unmodified pinned Flux", "flags": FLAGS,
        "original_source_sha256": sha(original.encode()),
        "original_method_sha256": sha(method.encode()),
        "snapshot_source_sha256": sha(source.read_bytes()),
        "included_source_sha256": sha(included.read_bytes()),
        "annotation": ANNOTATION.strip(), "selected_body": "write_at_cursor_unspecified",
        "expected_checked": 1, "compiler_working_directory": str(compiler_cwd),
        "features": ["--no-default-features", "--features", "p1"],
        "production_runtime_changes": [], "new_trusted_specifications": [],
        "limitations": "The original body is checked against an untrusted annotation; "
                       "excluded callees, OS input-read confinement and error effects remain unproved",
        "status": "running", "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    record()
    command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wasmtime-wasi",
               *report["features"], "--lib", "--"]
    base_env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0",
                    CARGO_TERM_COLOR="never", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
                    FD_WRITE_M1_CRATE="wasmtime_wasi", FD_WRITE_M1_SNAPSHOT=str(snapshot),
                    FD_WRITE_M1_COMPILER_CWD=str(compiler_cwd),
                    FD_WRITE_M1_SELECTORS=json.dumps(["glob:" + str(included.relative_to(compiler_cwd))]))

    def attempt(name):
        output = OUTPUT / name
        output.mkdir(exist_ok=True)
        case = {"name": name, "source_sha256": sha(included.read_bytes()), "runs": []}
        report["cases"].append(case)
        for mode in ("ordinary", "flux"):
            env = dict(base_env, FD_WRITE_M1_MODE=mode, FD_WRITE_M1_CASE_OUTPUT=str(output))
            current = command + ["--cfg", "fd_write_m2_file_" + name.replace("-", "_") + "_" + mode]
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
            before = "    file.write_at(data, pos)"
            assert text.count(before) == 1
            included.write_text(text.replace(before, "    Ok(usize::MAX)", 1))
            try:
                negative, log = attempt("wrong-count")
            finally:
                included.write_text(text)
            if (negative["status"] != "open-refinement-obligation"
                    or "a postcondition cannot be proved" not in log or "Ok(usize::MAX)" not in log):
                raise RuntimeError("Wrong count was not rejected at the adapter return")
            report["status"] = "count-bound-checked-M2-open"
        else:
            report["status"] = "open-adapter-" + positive["status"]
            report["mutations"] = "not attempted: positive did not pass"
        record()
    except Exception as error:
        report["status"] = "diagnostic-failed"
        report["reason"] = str(error)
        record()
        raise


if __name__ == "__main__":
    main()
