#!/usr/bin/env python3
"""Record the whole-tuple index limitation without claiming an identity proof.

An expected capability diagnostic is not a rejected implementation mutation.
The separate concrete-component positive/control demonstrates the distinction.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from probe_original import ROOT, HERE, TARGET, FLAGS


def main():
    output = ROOT / "artifacts/fd-read/pointer-identity"
    output.mkdir(parents=True, exist_ok=True)
    source = (HERE / "pointer_identity.rs").read_text()
    cases = [("tuple-components", "tuple_components", source),
             ("swapped-concrete-components", "tuple_components", source.replace("    parts\n", "    (parts.1, parts.0)\n")),
             ("direct-projection", "direct_projection", source),
             ("associated-projection", "associated_projection", source)]
    env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22")
    env.pop("FLUX_DRIVER", None)
    env.pop("FLUX_COMPAT_RECEIPT", None)
    report = {"claim": "Compiler capability diagnostics, not production exact GuestPtr identity verification",
              "exact_guestptr_identity_verified": False,
              "checker": "unmodified pinned Flux", "status": "running", "cases": []}
    try:
        for name, cfg, text in cases:
            path = output / (name.replace("-", "_") + ".rs")
            path.write_text(text)
            case = {"name": name, "source_sha256_lf": hashlib.sha256(text.encode()).hexdigest(), "runs": []}
            report["cases"].append(case)
            for tool in ("rustc", "flux"):
                command = [tool, "--edition=2024", "--crate-type=lib", "--emit=metadata", "--target", TARGET,
                           "--cfg", cfg, "--out-dir", str(output), str(path)]
                if tool == "flux":
                    command += ["--cfg", "flux", *FLAGS]
                run = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
                log = run.stdout + run.stderr
                (output / f"{name}-{tool}.log").write_text(log)
                case["runs"].append({"tool": tool, "command": command, "exit_code": run.returncode})
                if tool == "rustc" and run.returncode:
                    raise RuntimeError("Capability probe is not ordinary Rust-valid: " + name)
                if tool == "flux":
                    if re.search(r"internal (?:compiler|flux) error|panicked at|timed out", log, re.I):
                        raise RuntimeError("New checker failure requires review: " + name)
                    if name == "tuple-components":
                        if run.returncode or not re.search(r"1 checked; 0 trusted; 0 ignored", log):
                            raise RuntimeError("Concrete tuple component identity did not check")
                        case["classification"] = "concrete-components-checked-only"
                    elif name == "swapped-concrete-components":
                        if not run.returncode or "error[E0999]: refinement type error" not in log:
                            raise RuntimeError("Expected concrete component swap to be rejected")
                        case["classification"] = "rust-valid-concrete-component-mutation-rejected"
                    else:
                        expected = "no field" if name == "direct-projection" else "mismatched sorts"
                        if not run.returncode or expected not in log:
                            raise RuntimeError("Whole-tuple capability changed; review exact identity probe: " + name)
                        case["classification"] = "open-whole-tuple-index-capability-not-a-proof"
                    print(name + ": " + case["classification"], flush=True)
        report["status"] = "diagnostics-recorded-exact-guestptr-identity-remains-open"
        return 0
    finally:
        (output / "result.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
