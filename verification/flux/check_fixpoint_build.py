#!/usr/bin/env python3
"""Match a rebuilt/cached solver to its explicit source-build receipt."""

import hashlib
import json
from pathlib import Path
import shutil

from build_fixpoint import BUILD_ARGUMENTS, HERE, ROOT


def verify():
    pins = json.loads((HERE / "pins.json").read_text())["fixpoint_build"]
    provenance = Path.home() / ".cache/fd-read-toolchain/fixpoint"
    receipt = json.loads((provenance / "receipt.json").read_text())
    if receipt.get("status") != "built-controls-required" or receipt.get("mode") != "source-build":
        raise RuntimeError("Missing successful Fixpoint source-build receipt")
    if receipt["pins"] != pins or receipt["build_arguments"] != BUILD_ARGUMENTS:
        raise RuntimeError("Fixpoint build receipt does not match the approved source/build pins")
    solver = shutil.which("fixpoint")
    if not solver or hashlib.sha256(Path(solver).read_bytes()).hexdigest() != receipt["solver_sha256"]:
        raise RuntimeError("Fixpoint executable does not match its source-build receipt")
    if pins["revision"] not in receipt["version_output"]:
        raise RuntimeError("Fixpoint receipt has a different source revision")
    for path, expected in pins["config_git_blobs"].items():
        content = (provenance / path).read_bytes()
        blob = b"blob " + str(len(content)).encode() + b"\0" + content
        if hashlib.sha1(blob).hexdigest() != expected:
            raise RuntimeError(f"Cached Fixpoint build configuration changed: {path}")
    shutil.copytree(provenance, ROOT / "artifacts/fd-read/bootstrap/fixpoint", dirs_exist_ok=True)
    return receipt


if __name__ == "__main__":
    receipt = verify()
    print("PASS: historical Fixpoint source-build provenance; executable SHA-256 "
          + receipt["solver_sha256"] + "; proof controls still required")
