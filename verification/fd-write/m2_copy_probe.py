#!/usr/bin/env python3
"""Diagnose the original guest-to-owned-vector copy with a selected Flux driver."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess

from m1_probe import FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m2-copy"
START = "    /// Copies the data in the guest region into a [`Vec`].\n"
END = "\n    /// Copies the data pointed to by `slice` into this guest region.\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", action="store_true")
    args = parser.parse_args()
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    output = OUTPUT
    if args.candidate:
        output = ROOT / "artifacts/fd-write/m2-copy-candidate"
        receipt_path = os.environ.get("FLUX_COMPAT_RECEIPT")
        driver_path = os.environ.get("FLUX_DRIVER")
        if not receipt_path or not driver_path:
            raise RuntimeError("Candidate driver and receipt are required")
        receipt = json.loads(Path(receipt_path).read_text())
        patches = ("associated-field-normalization.patch", "strict-type-projections.patch")
        expected = {
            name: hashlib.sha256((ROOT / "verification/flux/toolchain" / name).read_bytes()).hexdigest()
            for name in patches
        }
        if (receipt["base_revision"] != "b68c177c5ace7cb3644fdeea140dc5d18669c6cc"
                or receipt["patches"] != expected
                or receipt["driver_sha256"] != hashlib.sha256(Path(driver_path).read_bytes()).hexdigest()):
            raise RuntimeError("Candidate receipt does not match the approved patches and driver")
        gate = json.loads((ROOT / "artifacts/fd-write/environment-candidate/environment.json").read_text())
        if gate["status"] != "passed" or gate["checker_variant"] != receipt:
            raise RuntimeError("Candidate M0 must pass with the same receipt")
        projection = json.loads((ROOT / "artifacts/fd-read/compat-projection/projection.json").read_text())
        if projection["status"] != "passed":
            raise RuntimeError("Candidate projection controls must pass first")
        checker = receipt
    else:
        gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
        if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
            raise RuntimeError("Unmodified M0 must pass first")
        if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
            raise RuntimeError("Compatibility drivers are not permitted in baseline mode")
        checker = "unmodified pinned Flux"

    output.mkdir(parents=True, exist_ok=True)
    snapshot = output / "wiggle"
    shutil.copytree(ROOT / "crates/wiggle", snapshot, dirs_exist_ok=True)
    source = snapshot / "src/lib.rs"
    original = source.read_text()
    if original.count(START) != 1 or original.count(END) != 1:
        raise RuntimeError("Ambiguous to_vec snapshot anchors")
    start = original.index(START)
    end = original.index(END, start)
    method = original[start:end]
    included = source.with_name("fd_write_m2_copy.rs")
    text = "impl<'a> GuestMemory<'a> {\n" + method + "\n}\n"
    included.write_text(text)
    source.write_text(original[:start] + original[end:] + '\ninclude!("fd_write_m2_copy.rs");\n')
    for path in (ROOT / "crates/wiggle").rglob("*"):
        relative = path.relative_to(ROOT / "crates/wiggle")
        if path.is_file() and relative.as_posix() != "src/lib.rs":
            if (snapshot / relative).read_bytes() != path.read_bytes():
                raise RuntimeError(f"Unexpected snapshot change: {relative}")

    wrapper = output / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    compiler_cwd = Path("/")
    report = {
        "claim": "Original-text to_vec diagnostic only; not a copy safety or M2 proof",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "checker": checker, "flags": FLAGS,
        "original_source_sha256": sha(original.encode()),
        "original_method_sha256": sha(method.encode()),
        "snapshot_source_sha256": sha(source.read_bytes()),
        "included_source_sha256": sha(included.read_bytes()),
        "selected_body": "GuestMemory::to_vec", "expected_checked": 1,
        "compiler_working_directory": str(compiler_cwd),
        "features": ["--no-default-features", "--features", "wasmtime,wasmtime/runtime,wasmtime/std"],
        "production_runtime_changes": [], "new_trusted_specifications": [],
        "limitations": "Default contract; source validity, byte layout, allocation, copy and "
                       "initialization effects and excluded dependencies remain unproved.",
        "status": "running", "cases": [],
    }

    def record():
        save(output / "result.json", report)

    record()
    command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wiggle",
               *report["features"], "--lib", "--"]
    base_env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0",
                    CARGO_TERM_COLOR="never", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
                    FD_WRITE_M1_CRATE="wiggle", FD_WRITE_M1_SNAPSHOT=str(snapshot),
                    FD_WRITE_M1_COMPILER_CWD=str(compiler_cwd),
                    FD_WRITE_M1_SELECTORS=json.dumps(["glob:" + str(included.relative_to(compiler_cwd))]))

    def attempt(name, expected=1):
        case_output = output / name
        case_output.mkdir(exist_ok=True)
        case = {"name": name, "source_sha256": sha(included.read_bytes()),
                "expected_checked": expected, "runs": []}
        report["cases"].append(case)
        for mode in ("ordinary", "flux"):
            env = dict(base_env, FD_WRITE_M1_MODE=mode, FD_WRITE_M1_CASE_OUTPUT=str(case_output))
            current = command + ["--cfg", "fd_write_m2_copy_" + name.replace("-", "_") + "_" + mode]
            code, log = run(current, env, case_output, mode)
            case["runs"].append({"mode": mode, "command": current, "exit_code": code})
            record()
            if mode == "ordinary" and code:
                raise RuntimeError(name + ": ordinary Rust compilation failed")
            if mode == "flux":
                case["status"] = classify(code, log, expected)
                case["summaries"] = SUMMARY.findall(log)
                print(name + ": " + case["status"], flush=True)
                print("\n".join(line for line in log.splitlines()
                                if line.lstrip().startswith(("error", "summary."))), flush=True)
                record()
        return case, log

    try:
        positive, _ = attempt("positive")
        if positive["status"] == "checker-crash":
            before = "let guest = self.validate_size_align::<T>(ptr.pointer.0, ptr.pointer.1)?;"
            if text.count(before) != 1:
                raise RuntimeError("Tuple projection anchor changed")
            transformed = text.replace(
                before,
                "let (offset, len) = ptr.fd_write_slice_parts();\n"
                "        let guest = self.validate_size_align::<T>(offset, len)?;",
                1,
            ) + (
                "\nimpl<T> GuestPtr<[T]> {\n"
                "    fn fd_write_slice_parts(self) -> (u32, u32) {\n"
                "        self.pointer\n"
                "    }\n"
                "}\n"
            )
            included.write_text(transformed)
            try:
                snapshot, _ = attempt("slice-parts-snapshot", expected=2)
                if snapshot["status"] == "positive-checked-mutations-required":
                    before = "host.set_len(guest.len());"
                    if transformed.count(before) != 1:
                        raise RuntimeError("Snapshot set_len mutation anchor changed")
                    included.write_text(transformed.replace(before, "host.set_len(usize::MAX);", 1))
                    negative, log = attempt("snapshot-oversized-set-len", expected=2)
                    if (negative["status"] == "open-refinement-obligation"
                            and "a precondition cannot be proved" in log
                            and "host.set_len(usize::MAX)" in log):
                        report["snapshot_control"] = "oversized set_len rejected"
                    else:
                        report["snapshot_control"] = "open-" + negative["status"]
                else:
                    report["snapshot_control"] = "not attempted: snapshot positive did not pass"
            finally:
                included.write_text(text)
            raise RuntimeError("Original to_vec Flux crash; transformed snapshot is diagnostic only")
        if positive["status"] == "positive-checked-mutations-required":
            before = "host.set_len(guest.len());"
            if text.count(before) != 1:
                raise RuntimeError("set_len mutation anchor changed")
            included.write_text(text.replace(before, "host.set_len(usize::MAX);", 1))
            try:
                negative, log = attempt("oversized-set-len")
            finally:
                included.write_text(text)
            if (negative["status"] == "open-refinement-obligation"
                    and "a precondition cannot be proved" in log
                    and "host.set_len(usize::MAX)" in log):
                report["status"] = "set-len-control-rejected-copy-safety-open"
            else:
                report["status"] = "open-set-len-control-" + negative["status"]
        else:
            report["status"] = "open-copy-" + positive["status"]
            report["mutations"] = "not attempted: positive did not pass"
        record()
    except Exception as error:
        report["status"] = "diagnostic-failed"
        report["reason"] = str(error)
        record()
        raise


if __name__ == "__main__":
    main()
