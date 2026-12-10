#!/usr/bin/env python3
"""Capture and inspect the actual nightly-expanded P1 fd_write ABI wrapper.

Syntactic evidence only: this is not a proof of the generated function.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import os
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def inspect_ciovec(fragment):
    """Check only the generated layout and field-offset syntax."""
    reader = fragment.split("fn write(", 1)[0]
    if not re.search(r"fn guest_size\(\) -> u32 \{\s*8u32\s*\}", reader):
        raise ValueError("Generated Ciovec stride is not 8")
    if not re.search(r"fn guest_align\(\) -> usize \{\s*4usize\s*\}", reader):
        raise ValueError("Generated Ciovec alignment is not 4")
    offsets = re.findall(r"location\.cast::<u8>\(\)\.add\((\d+u32)\)\?\.cast\(\)", reader)
    if offsets != ["0u32", "4u32"]:
        raise ValueError(f"Unexpected Ciovec read offsets: {offsets}")
    return {"stride": 8, "alignment": 4, "read_offsets": [0, 4]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expanded", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22")
    compiler = subprocess.check_output(["rustc", "-vV"], cwd=ROOT, env=env, text=True)
    if "host: x86_64-unknown-linux-gnu" not in compiler:
        raise SystemExit("This capture is restricted to the pinned Linux x86-64 configuration")
    text = args.expanded.read_text(encoding="utf-8")
    candidates = list(re.finditer(r"(?m)^([ \t]*)pub async fn fd_write\s*\(", text))
    # Enabling p1 also compiles the legacy P0 compatibility module. Select the
    # P1 trait explicitly rather than assuming every fd_write belongs to P1.
    matches = [m for m in candidates if "WasiSnapshotPreview1" in text[m.start():text.index("{", m.end())]]
    if len(matches) != 1:
        raise SystemExit(f"Expected one public async fd_write ABI wrapper; found {len(matches)}")
    match = matches[0]
    body = text.index("{", match.end())
    end = re.search(r"(?m)^" + re.escape(match[1]) + r"}\s*$", text[body:])
    if end is None:
        raise SystemExit("Could not locate formatted fd_write wrapper closing brace")
    snippet = text[match.start():body + end.end()] + "\n"
    compact = re.sub(r"\s+", "", snippet)
    for number in range(4):
        if f"arg{number}:i32" not in compact:
            raise SystemExit(f"Missing expected ABI parameter arg{number}: i32")
    call = re.search(r"WasiSnapshotPreview1::fd_write\(ctx,memory,", compact)
    store = re.search(r"memory\.write\(wiggle::GuestPtr::<Size>::new\(arg3asu32\),", compact)
    if call is None or store is None or store.start() < call.start():
        print("\n".join(line for line in snippet.splitlines() if any(s in line for s in ("fd_write", "GuestPtr", "arg3", "memory.write"))))
        raise SystemExit("Expected trait fd_write call followed by arg3 Size result store")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "fd-write-glue.rs").write_text(snippet, encoding="utf-8", newline="\n")
    fragments = {}

    def preserve(name, start, end):
        fragment = text[start:end].rstrip() + "\n"
        (args.output_dir / name).write_text(fragment, encoding="utf-8", newline="\n")
        fragments[name] = {
            "expanded_source_line": text[:start].count("\n") + 1,
            "sha256": hashlib.sha256(fragment.encode()).hexdigest(),
        }
        return fragment

    # The P1 types module immediately precedes its ABI module. Preserve the last
    # Ciovec GuestType impl before the selected P1 function, excluding P0's types.
    ciovecs = [m for m in re.finditer(r"(?m)^([ \t]*)impl wiggle::GuestType for Ciovec\s*\{", text) if m.start() < match.start()]
    if not ciovecs:
        raise SystemExit("Missing generated Ciovec GuestType implementation")
    ciovec = ciovecs[-1]
    ciovec_end = re.search(r"(?m)^" + re.escape(ciovec[1]) + r"}\s*$", text[ciovec.end():])
    if ciovec_end is None:
        raise SystemExit("Missing generated Ciovec closing brace")
    ciovec_source = preserve("p1-ciovec-guest-type.rs", ciovec.start(), ciovec.end() + ciovec_end.end())
    ciovec_layout = inspect_ciovec(ciovec_source)
    # Capture both sync and async actual linker closures, including memory
    # selection and GuestMemory construction. The next sibling linker call is
    # the delimiter; this does not infer branch safety from generator templates.
    bindings = list(re.finditer(r'(?m)^([ \t]*)linker\.func_wrap(?:_async)?\("wasi_snapshot_preview1", "fd_write",', text))
    if len(bindings) != 2:
        raise SystemExit(f"Expected sync and async P1 fd_write bindings; found {len(bindings)}")
    for binding in bindings:
        next_call = re.search(r"(?m)^" + re.escape(binding[1]) + r"linker\.", text[binding.end():])
        if next_call is None:
            raise SystemExit("Missing fd_write linker closure delimiter")
        kind = "async" if "func_wrap_async" in binding[0] else "sync"
        preserve(f"p1-{kind}-linker.rs", binding.start(), binding.end() + next_call.start())
    evidence = {
        "claim": "Expanded ABI syntax inspected; function and memory effects remain unproved",
        "target": "x86_64-unknown-linux-gnu",
        "features": ["p1", "p2"],
        "selection": "WasiSnapshotPreview1 trait; legacy P0 wrapper excluded",
        "public_fd_write_wrappers_seen": len(candidates),
        "rustc_verbose": compiler,
        "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "working_tree": subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True),
        "expanded_source_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "frozen_inputs": json.loads((ROOT / "verification/fd-write/sources.json").read_text()),
        "registered_specifications": json.loads((ROOT / "verification/fd-write/annotations.json").read_text()),
        "expansion_command": "cargo rustc --locked --target x86_64-unknown-linux-gnu -p wasmtime-wasi --no-default-features --features p1 --lib -- -Zunpretty=expanded",
        "expanded_source_line": text[:match.start()].count("\n") + 1,
        "wrapper_sha256": hashlib.sha256(snippet.encode()).hexdigest(),
        "generated_fragments": fragments,
        "ciovec_syntax": ciovec_layout,
        "abi_arguments": {"arg0": "fd", "arg1": "ciovs pointer", "arg2": "ciovs count", "arg3": "nwritten output pointer"},
        "observed_output": "Size store through arg3 after the fd_write trait call; Size is u32 in typenames.witx",
        "remaining": ["Flux proof of expanded wrapper", "exact control-flow/error framing", "pointer validity, alignment and aliases", "actual allocation binding"],
    }
    if args.reference:
        expected = json.loads(args.reference.read_text(encoding="utf-8"))
        if evidence["wrapper_sha256"] != expected["wrapper_sha256"]:
            raise SystemExit("Expanded fd_write wrapper changed: review and refresh the saved evidence")
    (args.output_dir / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(evidence, indent=2))
    print("PASS: actual expanded fd_write ABI and nwritten store captured")


if __name__ == "__main__":
    main()
