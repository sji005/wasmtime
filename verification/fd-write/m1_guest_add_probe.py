#!/usr/bin/env python3
"""Check a conditional success-value annotation on a snapshot of GuestPtr::add."""

import json
import os
from pathlib import Path
import platform
import shutil
import subprocess

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET
from m1_probe import classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m1-guest-add"
START = "    /// Performs pointer arithmetic on this pointer, moving the pointer forward\n"
END = "\n    /// Returns a `GuestPtr` for an array of `T`s using this pointer as the\n"
SIGNATURE = (
    "    #[cfg_attr(flux, flux::sig(fn(&GuestPtr<T>[@p], amt: u32) -> "
    "Result<GuestPtr<T>{q: <T as GuestType>::guest_size_matches_layout() => "
    "q.pointer == p.pointer + amt * T::size_of()}, GuestError>))]\n"
)


def prepare(snapshot):
    shutil.copytree(ROOT / "crates/wiggle", snapshot, dirs_exist_ok=True)
    source = snapshot / "src/lib.rs"
    original = source.read_text()
    if original.count(START) != 1 or original.count(END) != 1:
        raise RuntimeError("Ambiguous GuestPtr::add snapshot anchors")
    start = original.index(START)
    end = original.index(END, start)
    method = original[start:end]
    anchor = "    pub fn add(&self, amt: u32) -> Result<GuestPtr<T>, GuestError>\n"
    if method.count(anchor) != 1:
        raise RuntimeError("GuestPtr::add signature anchor changed")
    annotated = method.replace(anchor, SIGNATURE + anchor, 1)
    included = source.with_name("fd_write_m1_guest_add.rs")
    included.write_text(
        "impl<T: GuestType + Pointee<Pointer = u32>> GuestPtr<T> {\n" + annotated + "\n}\n"
    )
    source.write_text(original[:start] + original[end:] + '\ninclude!("fd_write_m1_guest_add.rs");\n')
    for path in (ROOT / "crates/wiggle").rglob("*"):
        relative = path.relative_to(ROOT / "crates/wiggle")
        if path.is_file() and relative.as_posix() != "src/lib.rs":
            if (snapshot / relative).read_bytes() != path.read_bytes():
                raise RuntimeError(f"Unexpected snapshot change: {relative}")
    return included, {
        "original_source_sha256": sha(original.encode()),
        "original_method_sha256": sha(method.encode()),
        "snapshot_source_sha256": sha(source.read_bytes()),
        "included_source_sha256": sha(included.read_bytes()),
        "source_start_line": original[:start].count("\n") + 1,
        "method_body_unchanged": True,
        "snapshot_impl": "Method's existing GuestType and Pointee<Pointer = u32> bounds are also on the enclosing impl",
    }


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified pinned M0 controls must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("A compatibility driver is not permitted")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    included, provenance = prepare(OUTPUT / "wiggle")
    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    report = {
        "claim": "Conditional successful-value snapshot diagnostic; not iterator success or metadata safety",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "checker": "unmodified pinned Flux",
        "flags": FLAGS,
        "features": ["--no-default-features", "--features", "wasmtime,wasmtime/runtime,wasmtime/std"],
        "snapshot": provenance,
        "selected_body": "GuestPtr::add",
        "limitations": "Snapshot impl repeats the method bounds; unselected local dependencies are excluded/trusted, not checked. No Ok/Err discriminant or generated Ciovec contract is claimed.",
        "cases": [],
        "status": "running",
    }
    save(OUTPUT / "result.json", report)
    env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0",
               CARGO_TERM_COLOR="never", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
               FD_WRITE_M1_CRATE="wiggle", FD_WRITE_M1_SNAPSHOT=str(OUTPUT / "wiggle"),
               FD_WRITE_M1_SELECTORS=json.dumps(["glob:" + str(included.relative_to(ROOT))]))
    command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wiggle",
               *report["features"], "--lib", "--"]

    def attempt(name):
        output = OUTPUT / name
        output.mkdir(exist_ok=True)
        case = {"name": name, "source_sha256": sha(included.read_bytes()), "runs": []}
        report["cases"].append(case)
        for mode in ("ordinary", "flux"):
            current = command + ["--cfg", "fd_write_m1_guest_add_" + name.replace("-", "_") + "_" + mode]
            case_env = dict(env, FD_WRITE_M1_MODE=mode, FD_WRITE_M1_CASE_OUTPUT=str(output))
            code, log = run(current, case_env, output, mode)
            case["runs"].append({"mode": mode, "command": current, "exit_code": code})
            save(OUTPUT / "result.json", report)
            if mode == "ordinary" and code:
                raise RuntimeError(f"{name}: ordinary Rust compilation failed")
            if mode == "flux":
                case["status"] = classify(code, log, 1)
                case["summaries"] = SUMMARY.findall(log)
                if CRASH.search(log) or case["status"] == "open-checker-limitation":
                    raise RuntimeError(f"{name}: checker crash or unsupported construct")
                save(OUTPUT / "result.json", report)
                return code, log, case["status"]

    try:
        _, log, status = attempt("positive")
        if status != "positive-checked-mutations-required":
            if (status != "open-refinement-obligation"
                    and not (status == "open-compiler-or-specification-diagnostic"
                             and "error[E0999]: mismatched sorts" in log)):
                raise RuntimeError(f"Positive diagnostic failed unexpectedly: {status}")
            report["status"] = "open-positive-" + status
            report["mutations"] = "not attempted: positive did not pass"
            save(OUTPUT / "result.json", report)
            return 0

        original = included.read_text()
        for name, before, after in (
            ("wrong-base", "self.pointer.checked_add(o)", "0u32.checked_add(o)"),
            ("wrong-stride", ".checked_mul(T::guest_size())", ".checked_mul(0)"),
        ):
            if original.count(before) != 1:
                raise RuntimeError(f"{name}: mutation anchor changed")
            included.write_text(original.replace(before, after, 1))
            try:
                code, log, status = attempt(name)
            finally:
                included.write_text(original)
            if (not code or status != "open-refinement-obligation"
                    or "a postcondition cannot be proved" not in log):
                raise RuntimeError(f"{name}: expected a postcondition rejection")
        report["status"] = "conditional-success-value-checked"
        save(OUTPUT / "result.json", report)
        return 0
    except Exception as error:
        report["status"] = "infrastructure-or-control-failure"
        report["reason"] = str(error)
        save(OUTPUT / "result.json", report)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
