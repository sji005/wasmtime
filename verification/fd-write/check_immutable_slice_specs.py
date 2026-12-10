#!/usr/bin/env python3
"""Check a diagnostic-only trusted immutable slice constructor specification."""

import json
import os
from pathlib import Path
import platform
import subprocess

from m1_frontier import REBUILD
from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/immutable-slice-spec"
SPEC = HERE / "immutable_slice_specs.rs"
PREMISES = {
    "nonnull": "p.addr > 0",
    "alignment": "p.addr % T::align_of() == 0",
    "base": "p.base <= p.addr",
    "capacity": "len * T::size_of() <= p.size",
    "size": "len * T::size_of() <= isize::MAX",
    "nowrap": "p.addr + len * T::size_of() <= usize::MAX",
}


def probe(ty, omitted=None, width="len"):
    premises = " && ".join(value for name, value in PREMISES.items() if name != omitted)
    size, alignment = {"u8": (1, 1), "u16": (2, 2), "()": (0, 1)}[ty]
    premises = premises.replace("T::size_of()", str(size)).replace("T::align_of()", str(alignment))
    return f"""#[cfg(flux)]
extern crate flux_core;

#[cfg_attr(flux, flux::sig(fn(data: *const[@p] {ty}, len: usize) -> &[{ty}][len]
    requires {premises}))]
pub unsafe fn probe<'a>(data: *const {ty}, len: usize) -> &'a [{ty}] {{
    unsafe {{ core::slice::from_raw_parts(data, {width}) }}
}}
"""


def nowrap_reachability(violation):
    premises = " && ".join(value for name, value in PREMISES.items() if name != "nowrap")
    premises = premises.replace("T::size_of()", "1").replace("T::align_of()", "1")
    if violation:
        premises += " && p.addr + len > usize::MAX"
    return f"""#[cfg(flux)]
extern crate flux_core;

#[cfg_attr(flux, flux::sig(fn(data: *const[@p] u8, len: usize) -> bool[true]
    requires {premises}))]
pub unsafe fn probe(data: *const u8, len: usize) -> bool {{
    false
}}
"""


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified M0 must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Compatibility drivers are not permitted")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_TERM_COLOR="never")
    report = {
        "claim": "Diagnostic-only external constructor contract; no Wasmtime or complete M1 proof",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "spec_sha256": sha(SPEC.read_bytes()),
        "trusted": ["core::slice::from_raw_parts; Rust validity and lifetime obligations remain external"],
        "flags": FLAGS,
        "status": "running",
        "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    record()
    try:
        spec_dir = OUTPUT / "spec"
        spec_dir.mkdir(exist_ok=True)
        command = [
            "flux", "--crate-name", "fd_write_immutable_slice_spec", "--edition=2024",
            "--crate-type=lib", "--target", TARGET, "--emit=metadata,link",
            "--out-dir", str(spec_dir), "--cfg", "flux", "-Ffull-compilation=on",
            *FLAGS, "-Flog-dir=" + str(spec_dir / "flux-log"), str(SPEC),
        ]
        code, log = run(command, env, spec_dir, "compile")
        report["spec_command"] = command
        report["spec_exit_code"] = code
        record()
        if code or CRASH.search(log):
            raise RuntimeError("Immutable slice specification did not compile")
        artifacts = {}
        for kind in ("rmeta", "rlib", "fluxmeta"):
            matches = list(spec_dir.glob("*." + kind))
            if len(matches) != 1:
                raise RuntimeError(f"Expected one {kind} spec artifact: {matches}")
            artifacts[kind] = str(matches[0])
        report["spec_artifacts"] = artifacts
        record()

        def case(name, text, expected, anchor="core::slice::from_raw_parts(data,"):
            directory = OUTPUT / name
            directory.mkdir(exist_ok=True)
            source = directory / "probe.rs"
            source.write_text(text)
            entry = {"name": name, "source_sha256": sha(source.read_bytes()), "runs": []}
            report["cases"].append(entry)
            record()
            base = ["--edition=2024", "--crate-type=lib", "--target", TARGET,
                    "--color=never", "--out-dir", str(directory), str(source)]
            ordinary = ["rustc", *base]
            flux = ["flux", *base, "--cfg", "flux", *FLAGS, "-Ffull-compilation=on",
                    "-Zunstable-options",
                    "--extern", "force:fd_write_immutable_slice_spec=" + artifacts["rmeta"],
                    "--extern", "force:fd_write_immutable_slice_spec=" + artifacts["rlib"],
                    "-L", "dependency=" + str(spec_dir),
                    "-Flog-dir=" + str(directory / "flux-log")]
            for mode, command in (("ordinary", ordinary), ("flux", flux)):
                code, log = run(command, env, directory, mode)
                entry["runs"].append({"mode": mode, "command": command, "exit_code": code})
                record()
                if mode == "ordinary" and code:
                    raise RuntimeError(f"{name}: ordinary Rust compilation failed")
                if mode == "flux":
                    if CRASH.search(log):
                        raise RuntimeError(f"{name}: Flux crashed")
                    summaries = SUMMARY.findall(log)
                    entry["summaries"] = summaries
                    if expected == "pass":
                        if code or len(summaries) != 1 or summaries[0][0] != "1" or summaries[0][2] != "0":
                            raise RuntimeError(f"{name}: expected one checked and zero ignored")
                    elif (not code or "error[E0999]: refinement type error" not in log
                          or expected not in log
                          or anchor not in log):
                        raise RuntimeError(f"{name}: expected a {expected} rejection at the constructor")
                    entry["status"] = "passed" if expected == "pass" else "rejected-as-expected"
                    record()

        case("u8-positive", probe("u8"), "pass")
        case("u16-positive", probe("u16"), "pass")
        case("zst-positive", probe("()"), "pass")
        case("empty-positive", probe("u8").replace("len: usize) ->", "len: usize{len == 0}) ->", 1), "pass")
        case("wrong-length", probe("u8", width="0"), "a postcondition cannot be proved")
        for name in ("nonnull", "alignment", "base", "capacity", "size"):
            ty = "u16" if name == "alignment" else "u8"
            case("missing-" + name, probe(ty, omitted=name), "a precondition cannot be proved")
        case("nowrap-premises-reachable", nowrap_reachability(False),
             "a postcondition cannot be proved", anchor="false")
        case("nowrap-violation-unreachable", nowrap_reachability(True), "pass")
        case("missing-nowrap", probe("u8", omitted="nowrap"), "pass")
        report["nowrap_control"] = (
            "The other premises were reachable, but a wrapping address was unreachable "
            "in this Flux pointer model; this does not independently validate real pointer provenance."
        )
        borrowed = REBUILD.replace("RETURN", "&[u8][n]")
        case("borrowed-positive", borrowed, "pass")
        case("borrowed-wrong-length", borrowed.replace("source.len())", "0)"),
             "a postcondition cannot be proved", anchor="core::slice::from_raw_parts(source.as_ptr(), 0)")
        report["status"] = "diagnostic-controls-passed-M1-open"
        record()
    except Exception as error:
        report["status"] = "diagnostic-failed"
        report["reason"] = str(error)
        record()
        raise


if __name__ == "__main__":
    main()
