#!/usr/bin/env python3
"""Record fd_write provenance independently of the inherited smoke report."""

import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def main():
    output = ROOT / "artifacts/fd-write"
    output.mkdir(parents=True, exist_ok=True)
    report = {
        "claim": "fd_write M0 provenance only; no production proof",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "working_tree": subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT, text=True),
        "run_url": f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}",
        "job": os.environ["GITHUB_JOB"],
        "host": platform.platform(),
        "target": "x86_64-unknown-linux-gnu",
        "features": ["p1", "p2"],
        "sources": json.loads((HERE / "sources.json").read_text()),
        "pins": json.loads((ROOT / "verification/flux/pins.json").read_text()),
        "inputs_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sorted([*HERE.iterdir(), ROOT / ".github/workflows/flux-fd-write.yml",
                                           ROOT / "crates/wasi/tests/fd_write_memory.rs"]) if p.is_file()},
        "checked_production_bodies": [],
        "approved_production_workaround": json.loads((HERE / "M1_PRODUCTION_WORKAROUND.json").read_text()),
        "new_trusted_specifications": [{
            "primitive": "core::slice::from_raw_parts",
            "scope": "isolated acceptance controls and acceptance-gated original data() snapshot; see per-probe reports",
            "source_sha256": hashlib.sha256((HERE / "immutable_slice_specs.rs").read_bytes()).hexdigest(),
            "review": "verification/fd-write/IMMUTABLE_SLICE_CONTRACT_REVIEW.md",
        }],
    }
    (output / "run.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
