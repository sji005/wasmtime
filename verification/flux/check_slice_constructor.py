#!/usr/bin/env python3
"""Require the approved slice constructor contract and meaningful rejections."""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from check_environment import DIAGNOSTIC, HERE, ROOT, TARGET, TOOLCHAIN


def main():
    output = ROOT / "artifacts/fd-read/slice-constructor"
    output.mkdir(parents=True, exist_ok=True)
    primitive = json.loads(Path(os.environ["FD_READ_PRIMITIVE_MANIFEST"]).read_text())
    source = (HERE / "slice_constructor.rs").read_text()
    cases = {"positive": source}
    # Mutations remain ordinary-Rust-valid. The shorter byte slice is spatially
    # safe under the original premises but has the wrong claimed result length.
    mutations = {
        "wrong_length": ("from_raw_parts_mut(ptr, len) }", "from_raw_parts_mut(ptr, len / 2) }", 0),
        "missing_byte_capacity": (" && len <= p.size", "", None),
        "missing_word_bytes": ("len * 4 <= p.size", "len <= p.size", None),
        "missing_alignment": (" && p.addr % 4 == 0", "", None),
        "nullable_zst": ("p.addr > 0 && p.base <= p.addr && p.size >= 0", "p.base <= p.addr && p.size >= 0", None),
        "missing_isize_bound": (" && len <= isize::MAX", "", None),
    }
    for name, (old, new, occurrence) in mutations.items():
        if occurrence is None:
            assert source.count(old) == 1, f"mutation anchor changed: {name}"
            cases[name] = source.replace(old, new)
        else:
            assert source.count(old) == 4, f"constructor call anchors changed: {name}"
            cases[name] = source.replace(old, new, 1)
    env = dict(os.environ, RUSTUP_TOOLCHAIN=TOOLCHAIN)
    env.pop("FLUX_DRIVER", None)
    env.pop("FLUX_COMPAT_RECEIPT", None)
    report = {"claim": "Primitive-contract probes only; no production VM or hostcall proof",
              "target": TARGET, "toolchain": TOOLCHAIN, "checker": "unmodified pinned Flux",
              "source_sha256_lf": hashlib.sha256(source.encode()).hexdigest(),
              "primitive_specifications": primitive, "status": "running", "cases": []}

    def save():
        (output / "result.json").write_text(json.dumps(report, indent=2) + "\n")

    for name, body in cases.items():
        path = output / f"{name}.rs"
        path.write_text(body)
        flags = ["--edition=2024", "--crate-type=lib", "--target", TARGET,
                 "--color=never", "--out-dir", str(output), str(path)]
        for tool in ("rustc", "flux"):
            command = [tool, *flags]
            if tool == "flux":
                command += ["--cfg", "flux", "-Fcheck-overflow=strict", "-Fallow-raw-deref=none",
                            "-Fstd-extern-specs=on", "-Zunstable-options"]
                for kind in ("rmeta", "rlib"):
                    command += ["--extern", "force:fd_read_file_primitive=" + primitive["artifacts"][kind]]
                command += ["-L", "dependency=" + str(Path(primitive["artifacts"]["rmeta"]).parent)]
            run = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
            log = run.stdout + run.stderr
            (output / f"{name}-{tool}.log").write_text(log)
            report["cases"].append({"name": name, "tool": tool, "command": command,
                                    "exit_code": run.returncode, "log": f"{name}-{tool}.log",
                                    "source_sha256_lf": hashlib.sha256(body.encode()).hexdigest()})
            save()
            print(f"{name}/{tool}: exit {run.returncode}\n{log}", flush=True)
            if re.search(r"internal (?:compiler|flux) error|panicked at|unsupported", log, re.I):
                report["status"] = "open-checker-limitation"
                save()
                return 3
            if tool == "rustc":
                if run.returncode:
                    return 1
            elif name == "positive":
                if run.returncode or "4 checked; 0 trusted; 0 ignored" not in log:
                    return 1
            elif not run.returncode or not DIAGNOSTIC.search(log):
                return 1
            elif name == "wrong_length" and "a postcondition cannot be proved" not in log:
                return 1
            elif name != "wrong_length" and "a precondition cannot be proved" not in log:
                return 1
    report["status"] = "passed"
    save()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
