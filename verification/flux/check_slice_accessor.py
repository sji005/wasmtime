#!/usr/bin/env python3
"""Check the approved production byte accessor and reject invalid body mutations."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from probe_original import HERE, ROOT, TARGET
from check_vm_allocation import selectors as vm_selectors


def mutation_controls(env, features, configuration, output, original, report):
    cases = [
        ("extra-byte", "    pub fn as_slice_mut_at(", "&mut slice[range]", "&mut slice[range.start..range.end + 1]"),
        ("skipped-validation", "    pub fn as_slice_mut_at(", "let range = self.validate_range::<u8>(offset, len)?;", "let range = offset as usize..offset as usize + len as usize;"),
        ("wrong-exact-length", "    pub fn as_slice_mut_at(", "&mut slice[range]", "&mut slice[range.start..range.start]"),
    ]
    report["mutations"] = []
    for name, anchor, before, after in cases:
        case_dir = output / name
        snapshot = case_dir / "wiggle"
        shutil.copytree(ROOT / "crates/wiggle", snapshot, dirs_exist_ok=True)
        start = original.index(anchor)
        end = original.index("\n    }", start)
        body = original[start:end]
        assert body.count(before) == 1, "Ambiguous accessor mutation: " + name
        mutated = original[:start] + body.replace(before, after) + original[end:]
        (snapshot / "src/lib.rs").write_text(mutated)
        (case_dir / "mutated-lib.rs").write_text(mutated)
        case = {"name": name, "before": before, "after": after,
                "source_sha256_lf": hashlib.sha256(mutated.encode()).hexdigest(), "runs": []}
        report["mutations"].append(case)
        mutant_env = dict(env, FD_READ_SOURCE_COPY=str(snapshot),
                          FD_READ_VM_OUTPUT=str(case_dir / "dependencies"), FD_READ_PROBE_OUTPUT=str(case_dir))
        for mode in ("ordinary", "flux"):
            mutant_env["FD_READ_PROBE_MODE"] = mode
            command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wiggle",
                       "--no-default-features", *features, "--lib", "--", "--cfg",
                       "fd_read_accessor_mutant_" + name.replace("-", "_") + "_" + mode]
            result = subprocess.run(command, cwd=ROOT, env=mutant_env, text=True, capture_output=True, timeout=900)
            log = result.stdout + result.stderr
            (case_dir / (mode + ".log")).write_text(log)
            case["runs"].append({"mode": mode, "command": command, "exit_code": result.returncode})
            (output / "result.json").write_text(json.dumps(report, indent=2) + "\n")
            if mode == "ordinary" and result.returncode:
                raise RuntimeError("Accessor mutation is not Rust-valid: " + name)
            if mode == "flux":
                if re.search(r"internal (?:compiler|flux) error|panicked at|unsupported|not supported|timed out", log, re.I):
                    raise RuntimeError("A checker limitation is not a mutation rejection: " + name)
                if not result.returncode or not re.search(r"error\[E0999\]: (?:refinement type error|assertion might fail)", log):
                    raise RuntimeError("Expected a refinement rejection: " + name)
        case["status"] = "rust-valid-refinement-rejection"
        print(name + ": " + case["status"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-wasmtime", action="store_true")
    parser.add_argument("--without-std", action="store_true", help="Existing diagnostic isolation for the recorded pagemap checker crash")
    args = parser.parse_args()
    if args.without_std and not args.with_wasmtime:
        parser.error("without-std requires with-wasmtime")
    configuration = "wasmtime-enabled" if args.with_wasmtime else "slice-backed"
    suffix = "-wasmtime" if args.with_wasmtime else ""
    features = ["--features", "wasmtime,wasmtime/runtime,wasmtime/std"] if args.with_wasmtime else []
    if args.without_std:
        configuration += "-without-std"
        features = ["--features", "wasmtime,wasmtime/runtime"]
    output = ROOT / "artifacts/fd-read" / f"slice-accessor{suffix}"
    output.mkdir(parents=True, exist_ok=True)
    production = (ROOT / "crates/wiggle/src/lib.rs").read_text(encoding="utf-8")
    assert production.count("        let (offset, len) = ptr.slice_parts();") == 1
    assert production.count("    fn slice_parts(self) -> (u32, u32) {") == 1
    wrapper = output / "rustc-wrapper"
    wrapper.write_text(
        "#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE)) + ")\n"
        + ("from check_vm_allocation import wrap\nsys.exit(wrap(sys.argv[1:]))\n" if args.with_wasmtime else
         "from probe_original import wrap\nsys.exit(wrap(sys.argv[1:]))\n"),
        encoding="utf-8",
    )
    wrapper.chmod(0o755)
    env = dict(os.environ, CARGO_INCREMENTAL="0", CARGO_TERM_COLOR="never",
               RUSTUP_TOOLCHAIN="nightly-2026-10-22", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
               FD_READ_PROBE_CRATE="wiggle",
               FD_READ_PROBE_SELECTOR="def:as_slice_mut\ndef:as_slice_mut_at\ndef:slice_parts\ndef:validate_range",
               FD_READ_PROBE_OUTPUT=str(output))
    env.pop("FLUX_DRIVER", None)
    env.pop("FLUX_COMPAT_RECEIPT", None)
    env.pop("FD_READ_SOURCE_COPY", None)
    if args.with_wasmtime:
        env.update(FD_READ_VM_OUTPUT=str(output / 'dependencies'), FD_READ_VM_SELECTORS=vm_selectors())
    report = {
        "scope": f"Approved production Wiggle accessor ({configuration}); four selected Wasmtime forwarding bodies rechecked when enabled, other dependency bodies unverified",
        "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "production_sha256_lf": hashlib.sha256(production.encode()).hexdigest(),
        "runtime_change": "scalar-payload-and-existing-tuple-accessor",
        "helper_contract": "Rust-valid concrete tuple returned; checked with its default tuple contract, not trusted; exact GuestPtr identity remains open",
        "accessor_contract": "as_slice_mut_at exact supplied count and selected extent; legacy as_slice_mut retains bounds/result contract and open whole-GuestPtr identity",
        "identity_probe": "check_pointer_identity.py records the unsupported whole-tuple index separately; a successful bounds proof is not an exact identity proof",
        "status": "open", "runs": [],
    }
    try:
        for mode in ("ordinary", "flux"):
            env["FD_READ_PROBE_MODE"] = mode
            command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wiggle",
                       "--no-default-features", *features, "--lib", "--", "--cfg",
                       f"fd_read_slice_accessor_{configuration.replace('-', '_')}_{mode}"]
            result = subprocess.run(command, cwd=ROOT, env=env, text=True, capture_output=True, timeout=900)
            log = result.stdout + result.stderr
            (output / f"{mode}.log").write_text(log, encoding="utf-8")
            report["runs"].append({"mode": mode, "command": command, "exit_code": result.returncode})
            lines = log.splitlines()
            for i, line in enumerate(lines):
                if line.startswith("error[E"):
                    print("\n".join(lines[i:i+14]), flush=True)
                elif line.startswith(("error", "summary.")):
                    print(line, flush=True)
            if mode == "flux" and re.search(r"(?i)internal (?:compiler|flux) error|panicked at", log):
                report["status"] = "flux-crash"
                print("Flux crashed. Stopping for review with the trust boundary unchanged.", flush=True)
                return 3
            if result.returncode:
                report["status"] = f"{mode}-failed"
                return 1
        if not re.search(r"\b4 checked; \d+ trusted; 0 ignored\.", log):
            report["status"] = "unexpected-proof-coverage"
            return 1
        if args.with_wasmtime:
            report["status"] = "production-checked-controls-running"
            mutation_controls(env, features, configuration, output, production, report)
        report["status"] = "production-accessor-slice-and-range-checked"
        return 0
    finally:
        (output / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
