#!/usr/bin/env python3
"""Diagnose immutable raw-slice length using only inherited specifications."""

import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY

OUTPUT = ROOT / "artifacts/fd-write/immutable-constructor"
TARGET = "x86_64-unknown-linux-gnu"
TOOLCHAIN = "nightly-2026-10-22"


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified pinned M0 controls must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("A compatibility driver is not permitted")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    original = (HERE / "immutable_constructor.rs").read_text()
    report = {
        "claim": "Isolated immutable constructor diagnostic, not a proof of Wasmtime or pointer validity",
        "status": "running",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "source_sha256": hashlib.sha256(original.encode()).hexdigest(),
        "cases": [],
    }

    def save():
        (OUTPUT / "result.json").write_text(json.dumps(report, indent=2) + "\n")

    def run_case(name, source):
        case_dir = OUTPUT / name
        case_dir.mkdir(exist_ok=True)
        path = case_dir / "probe.rs"
        path.write_text(source)
        case = {"name": name, "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
                "runs": []}
        report["cases"].append(case)
        save()
        env = dict(os.environ, RUSTUP_TOOLCHAIN=TOOLCHAIN)
        base = ["--edition=2024", "--crate-type=lib", "--target", TARGET,
                "--color=never", "--out-dir", str(case_dir), str(path)]
        for tool in ("rustc", "flux"):
            command = [tool, *base]
            if tool == "flux":
                command += ["--cfg", "flux", *FLAGS]
            result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True,
                                    text=True, timeout=120)
            log = result.stdout + result.stderr
            (case_dir / (tool + ".log")).write_text(log)
            case["runs"].append({"command": command, "exit_code": result.returncode})
            save()
            print(f"{name}/{tool}: exit {result.returncode}\n{log}", flush=True)
            if CRASH.search(log) or re.search(r"unsupported|solver.*(?:crash|timeout)", log, re.I):
                raise RuntimeError(f"{name}/{tool}: checker or solver limitation")
            if tool == "rustc" and result.returncode:
                raise RuntimeError(f"{name}: ordinary Rust compilation failed")
        return result.returncode, log

    try:
        code, log = run_case("positive", original)
        if code:
            if ("error[E0999]: refinement type error" not in log
                    or "a postcondition cannot be proved" not in log
                    or "std::slice::from_raw_parts(start, width)" not in log):
                raise RuntimeError("Positive probe failed for a different reason")
            report["status"] = "open-constructor-postcondition"
            report["mutations"] = "not attempted: positive postcondition did not pass"
        else:
            counts = SUMMARY.findall(log)
            if len(counts) != 1 or counts[0][:3] != ("1", "0", "0"):
                raise RuntimeError("Positive probe did not check exactly one untrusted body")
            anchor = "std::slice::from_raw_parts(start, width)"
            if original.count(anchor) != 1:
                raise RuntimeError("Wrong-width mutation anchor changed")
            code, log = run_case("wrong-width", original.replace(
                anchor, "std::slice::from_raw_parts(start, 0)"))
            if (not code or "error[E0999]: refinement type error" not in log
                    or "a postcondition cannot be proved" not in log
                    or "std::slice::from_raw_parts(start, 0)" not in log):
                raise RuntimeError("Wrong-width mutation was not rejected by refinement")
            report["status"] = "constructor-length-checked-under-pointer-premise"
            report["limitations"] = "Does not establish the pointer premise, VM extent, provenance, or M1"
        save()
        return 0
    except Exception as error:
        report["status"] = "infrastructure-or-control-failure"
        report["reason"] = str(error)
        save()
        raise


if __name__ == "__main__":
    raise SystemExit(main())
