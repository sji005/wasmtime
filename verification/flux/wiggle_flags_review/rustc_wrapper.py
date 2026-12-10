#!/usr/bin/env python3
"""Compile only a copied generator candidate; never rewrite production files."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

compiler, *args = sys.argv[1:]
if "--crate-name" in args and args[args.index("--crate-name") + 1] == "wiggle_generate":
    original = Path(os.environ["WIGGLE_REVIEW_ORIGINAL_LIB"]).resolve()
    matches = [i for i, arg in enumerate(args) if arg.endswith("lib.rs") and Path(arg).resolve() == original]
    assert len(matches) == 1, "unexpected generator compiler invocation"
    copied = Path(os.environ["WIGGLE_REVIEW_CANDIDATE_LIB"]).resolve()
    assert copied != original
    args[matches[0]] = str(copied)
    record = {"compiler": compiler, "arguments": args,
              "original_lib": str(original), "candidate_lib": str(copied),
              "candidate_flags_sha256": hashlib.sha256((copied.parent / "types/flags.rs").read_bytes()).hexdigest(),
              "claim": "ordinary Rust isolated generator candidate; no production substitution or Flux invocation"}
    Path(os.environ["WIGGLE_REVIEW_INVOCATION"]).write_text(json.dumps(record, indent=2) + "\n")
sys.exit(subprocess.run([compiler, *args]).returncode)
