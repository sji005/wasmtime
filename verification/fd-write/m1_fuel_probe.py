#!/usr/bin/env python3
"""Check the original fuel subtraction guard in a full WASI snapshot.

No trusted wrapper, primitive spec, production body or attribute change.
This is an arithmetic result only, not guest-memory framing or fuel accounting
composition for the entire hostcall.
"""

import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m1-fuel"


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("Compilation/verification runs on x86-64 Linux Actions only")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified M0 must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Compatibility drivers are not permitted")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    snapshot = OUTPUT / "wasi"
    shutil.copytree(ROOT / "crates/wasi", snapshot, dirs_exist_ok=True)
    source = snapshot / "src/p1.rs"
    original = source.read_text()
    anchor = "    fn consume_fuel(&mut self, fuel: usize) -> Result<()> {"
    assert original.count(anchor) == 1
    start = original.index(anchor)
    end = original.index("\n    }\n", start) + len("\n    }\n")
    method = original[start:end]
    included = source.with_name("fd_write_m1_fuel.rs")
    text = "impl WasiP1Ctx {\n" + method + "\n}\n"
    included.write_text(text)
    source.write_text(original[:start] + original[end:] + '\ninclude!("fd_write_m1_fuel.rs");\n')
    for path in (ROOT / "crates/wasi").rglob("*"):
        relative = path.relative_to(ROOT / "crates/wasi")
        if path.is_file() and relative.as_posix() != "src/p1.rs":
            assert (snapshot / relative).read_bytes() == path.read_bytes()
    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    compiler_cwd = Path("/")
    report = {
        "claim": "Original-text consume_fuel subtraction guard only; full M1 remains open",
        "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "checker": "unmodified pinned Flux", "flags": FLAGS,
        "original_source_sha256": sha(original.encode()), "original_method_sha256": sha(method.encode()),
        "snapshot_source_sha256": sha(source.read_bytes()), "included_source_sha256": sha(included.read_bytes()),
        "selected_body": "WasiP1Ctx::consume_fuel", "expected_checked": 1,
        "compiler_working_directory": str(compiler_cwd),
        "selection": "Stock file glob relative to / with absolute source/dependency/output paths and lean-dir in case artifacts. Real-file macro paths can normalize and must match the glob instead of being conservatively included.",
        "features": ["--no-default-features", "--features", "p1"],
        "production_runtime_changes": [], "new_trusted_specifications": [],
        "limitations": "Default contract only. Excluded callees remain unproved. No exact state-transition, array cost, error iff, pointer, guest-memory effect or full hostcall proof.",
        "status": "running", "cases": [],
    }
    save(OUTPUT / "result.json", report)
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
            current = command + ["--cfg", "fd_write_m1_fuel_" + name.replace("-", "_") + "_" + mode]
            code, log = run(current, env, output, mode)
            case["runs"].append({"mode": mode, "command": current, "exit_code": code})
            if mode == "ordinary" and code:
                raise RuntimeError("Ordinary Rust failed: " + name)
            if mode == "flux":
                case["status"] = classify(code, log, 1)
                case["summaries"] = SUMMARY.findall(log)
                print(name + ": " + case["status"], flush=True)
                print("\n".join(x for x in log.splitlines() if x.lstrip().startswith(("error", "summary."))), flush=True)
                save(OUTPUT / "result.json", report)
                if CRASH.search(log):
                    report["status"] = "stopped-on-checker-crash"
                    save(OUTPUT / "result.json", report)
                    raise RuntimeError("Checker crash; stop")
        return case, log

    positive, _ = attempt("positive")
    if positive["status"] == "positive-checked-mutations-required":
        before = "fuel > self.hostcall_fuel"
        assert text.count(before) == 1
        included.write_text(text.replace(before, "false", 1))
        try:
            negative, log = attempt("missing-guard")
        finally:
            included.write_text(text)
        if (negative["status"] != "open-refinement-obligation"
                or not re.search(r"error\[E0999\]: arithmetic operation may (?:over|under)flow", log)
                or "self.hostcall_fuel -= fuel;" not in log):
            raise RuntimeError("Expected a genuine arithmetic rejection at the unguarded subtraction")
        report["status"] = "subtraction-guard-checked-full-M1-open"
    else:
        report["status"] = "open-fuel-diagnostic-" + positive["status"]
        report["mutations"] = "not attempted: positive did not pass"
    save(OUTPUT / "result.json", report)
    return 0  # Completion of this independent diagnostic is not completion of M1.


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        path = OUTPUT / "result.json"
        report = json.loads(path.read_text()) if path.is_file() else {}
        if report.get("status") != "stopped-on-checker-crash":
            report["status"] = "infrastructure-or-control-failure"
        report["reason"] = repr(error)
        save(path, report)
        raise
