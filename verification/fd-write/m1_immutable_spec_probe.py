#!/usr/bin/env python3
"""Diagnose original-text immutable accessors with the approved constructor spec."""

import json
import os
import platform
import subprocess

from m1_immutable_probe import prepare
from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save

OUTPUT = ROOT / "artifacts/fd-write/m1-immutable-spec"
SPEC_RESULT = ROOT / "artifacts/fd-write/immutable-slice-spec/result.json"


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    spec = json.loads(SPEC_RESULT.read_text())
    required = {"borrowed-positive": "passed", "borrowed-wrong-length": "rejected-as-expected"}
    cases = {case["name"]: case.get("status") for case in spec["cases"]}
    if (gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline"
            or spec["status"] != "diagnostic-controls-passed-M1-open"
            or any(cases.get(name) != status for name, status in required.items())):
        raise RuntimeError("M0 and all immutable constructor controls must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Compatibility drivers are not permitted")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    files, provenance = prepare(OUTPUT / "wasmtime")
    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    report = {
        "claim": "Original-text snapshot diagnostics with a trusted constructor; M1 remains open",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "flags": FLAGS,
        "snapshot": provenance,
        "constructor_spec_sha256": spec["spec_sha256"],
        "trust": "Approved immutable constructor; provenance, initialized values, lifetime, VM identity and excluded callees remain unproved",
        "status": "running",
        "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    record()
    try:
        command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wasmtime",
                   "--no-default-features", "--features", "runtime,component-model,async",
                   "--lib", "--", "--cfg", "fd_write_m1_witness"]
        env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0",
                   CARGO_TERM_COLOR="never", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
                   FD_WRITE_M1_CRATE="wasmtime", FD_WRITE_M1_SNAPSHOT=str(OUTPUT / "wasmtime"),
                   FD_WRITE_M1_IMMUTABLE_SPEC_MANIFEST=str(SPEC_RESULT))

        def attempt(name, selected):
            output = OUTPUT / name
            output.mkdir(exist_ok=True)
            selectors = ["glob:" + str(files[key].relative_to(ROOT)) for key in selected]
            case = {"name": name, "selectors": selectors, "expected_checked": len(selected), "runs": []}
            report["cases"].append(case)
            for mode in ("ordinary", "flux"):
                current_env = dict(env, FD_WRITE_M1_MODE=mode, FD_WRITE_M1_CASE_OUTPUT=str(output),
                                   FD_WRITE_M1_SELECTORS=json.dumps(selectors))
                current = command + ["--cfg", "fd_write_m1_spec_" + name + "_" + mode]
                code, log = run(current, current_env, output, mode)
                case["runs"].append({"mode": mode, "command": current, "exit_code": code})
                record()
                if mode == "ordinary" and code:
                    raise RuntimeError(name + ": ordinary Rust failed")
                if mode == "flux":
                    case["status"] = classify(code, log, len(selected))
                    case["summaries"] = SUMMARY.findall(log)
                    record()
                    if CRASH.search(log) or case["status"] not in (
                        "positive-checked-mutations-required", "open-refinement-obligation"
                    ):
                        raise RuntimeError(name + ": unexpected checker result")
            return case

        data = attempt("data", ["data"])
        if data["status"] == "positive-checked-mutations-required":
            attempt("combined", ["len", "data", "witness"])
        else:
            report["combined"] = "not attempted: data preconditions remain open"
        report["status"] = "diagnostic-complete-M1-open"
        record()
    except Exception as error:
        report["status"] = "diagnostic-failed"
        report["reason"] = str(error)
        record()
        raise


if __name__ == "__main__":
    main()
