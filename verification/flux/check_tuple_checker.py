#!/usr/bin/env python3
"""Fail-closed tuple regressions for the explicitly selected isolated checker."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from probe_original import ROOT, HERE, TARGET, FLAGS


def main():
    output = ROOT / "artifacts/fd-read/tuple-checker"
    output.mkdir(parents=True, exist_ok=True)
    driver = Path(os.environ["FLUX_DRIVER"])
    receipt = json.loads(Path(os.environ["FLUX_COMPAT_RECEIPT"]).read_text())
    assert hashlib.sha256(driver.read_bytes()).hexdigest() == receipt["driver_sha256"]
    assert Path(os.environ["FLUX_SYSROOT"]).resolve() == Path(receipt["sysroot"]).resolve()
    original = (HERE / "tuple_checker.rs").read_text()
    mutations = {
        "wrong-projection": ("    parts.1\n", "    parts.0\n"),
        "wrong-construction": ("    (a, b)\n", "    (b, a)\n"),
        "stale-update": ("    parts.0 = replacement;\n", "    parts.1 = replacement;\n"),
        "incomplete-swap": ("    parts.1 = first;\n", "    parts.1 = parts.0;\n"),
        "wrong-branch": ("if choose { parts.0 } else { parts.1 }", "if choose { parts.1 } else { parts.0 }"),
        "wrong-nested": ("    parts.0.1\n", "    parts.0.0\n"),
        "false-after-write": ("    parts.0 = replacement;\n    parts\n", "    parts.0 = replacement;\n    (parts.0, parts.0)\n"),
    }
    cases = {"positive": original}
    for name, (before, after) in mutations.items():
        assert original.count(before) == 1, name
        cases[name] = original.replace(before, after)
    cases = [(name, source, 6, name == "positive") for name, source in cases.items()]
    guest = (HERE / "tuple_guestptr_checker.rs").read_text()
    cases.append(("guest-positive", guest, 5, True))
    guest_mutations = {
        "guest-wrong-scalar": ("        self.pointer\n", "        0\n", 0),
        "guest-swapped-components": ("        self.pointer\n", "        let parts = self.pointer;\n        (parts.1, parts.0)\n", 1),
        "guest-wrong-constructor": ("Self { pointer: (offset, count) }", "Self { pointer: (count, offset) }", 0),
        "guest-wrong-count": ("Self { pointer: (parts.0, count) }", "Self { pointer: (count, parts.0) }", 0),
    }
    for name, (before, after, occurrence) in guest_mutations.items():
        positions = [m.start() for m in re.finditer(re.escape(before), guest)]
        assert len(positions) > occurrence, name
        pos = positions[occurrence]
        source = guest[:pos] + after + guest[pos + len(before):]
        cases.append((name, source, 5, False))
    report = {"claim": "isolated tuple checker regressions only; no production proof", "status": "running", "checker": receipt, "flags": FLAGS, "cases": []}
    try:
        for name, source, checked, positive in cases:
            path = output / (name.replace("-", "_") + ".rs")
            path.write_text(source)
            case = {"name": name, "source_sha256": hashlib.sha256(source.encode()).hexdigest(), "runs": []}
            report["cases"].append(case)
            for tool in ("rustc", "flux"):
                command = [tool, "--edition=2024", "--crate-type=lib", "--emit=metadata", "--target", TARGET, "--out-dir", str(output), str(path)]
                if tool == "flux":
                    command += ["--cfg", "flux", *FLAGS]
                run = subprocess.run(command, cwd=ROOT, env=dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22"), capture_output=True, text=True, timeout=120)
                log = run.stdout + run.stderr
                (output / f"{name}-{tool}.log").write_text(log)
                case["runs"].append({"tool": tool, "command": command, "exit_code": run.returncode})
                print(log, flush=True)
                if tool == "rustc":
                    assert run.returncode == 0, f"Not an ordinary Rust-valid control: {name}"
                else:
                    assert not re.search(r"internal (?:compiler|flux) error|panicked at|timed out|unsupported|not supported", log, re.I), name
                    if positive:
                        assert run.returncode == 0 and re.search(rf"{checked} checked; 0 trusted; 0 ignored", log), f"Positive did not check all {checked} bodies: {name}"
                    else:
                        assert run.returncode != 0 and "error[E0999]: refinement type error" in log, f"Not a semantic mutation rejection: {name}"
                print(f"{name}: {tool} exit {run.returncode}", flush=True)
        report["status"] = "passed"
    finally:
        (output / "result.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
