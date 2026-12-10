"""Require the recorded unmodified Flux driver and standard metadata."""

import hashlib
import json
import os
from pathlib import Path


def verify(env=None):
    env = os.environ if env is None else env
    for name in ("FLUX_DRIVER", "FLUX_COMPAT_RECEIPT", "FLUX_HOME"):
        if env.get(name):
            raise RuntimeError(f"{name} override prohibited: only unmodified pinned Flux is accepted")
    sysroot = Path.home() / ".flux/sysroot"
    if env.get("FLUX_SYSROOT") and Path(env["FLUX_SYSROOT"]).resolve() != sysroot.resolve():
        raise RuntimeError("Alternate Flux sysroot prohibited")
    manifest = json.loads(Path(__file__).with_name("baseline_checker.json").read_text())
    verify_artifacts(sysroot, manifest["files_sha256"])
    return {"sysroot": str(sysroot), **manifest}


def verify_artifacts(sysroot, expected_files):
    for name, expected in expected_files.items():
        path = sysroot / name
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"Unrecognized Flux artifact {name}: expected {expected}, found {actual}; stop for user review")
