#!/usr/bin/env python3
"""Check whether Flux can represent a VM extent's numeric pointer obligations."""

import json
import os
import platform
import subprocess

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/vm-bridge-shape"
SOURCE = """
#[cfg_attr(flux, flux::refined_by(n: int))]
pub struct Extent {
    #[cfg_attr(flux, flux::field(*const{p: p.addr > 0 && p.base <= p.addr
        && n <= p.size && n <= isize::MAX && p.addr + n <= usize::MAX} u8))]
    ptr: *const u8,
    #[cfg_attr(flux, flux::field(usize[n]))]
    len: usize,
}

#[cfg_attr(flux, flux::sig(fn(ptr: *const[@p] u8, len: usize) -> Extent[len]
    requires p.addr > 0 && p.base <= p.addr && CAPACITY
        && len <= isize::MAX && p.addr + len <= usize::MAX))]
pub fn make(ptr: *const u8, len: usize) -> Extent {
    Extent { ptr, len }
}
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
        "claim": "Numeric carrier representation only; no trusted bridge or VM proof",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "probe_sha256": sha((HERE / "check_vm_bridge_shape.py").read_bytes()),
        "flags": FLAGS,
        "limitations": "No allocation identity, provenance, initialization, lifetime, "
                       "store ownership or unshared-memory relationship is established.",
        "status": "running",
        "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    def case(name, text):
        directory = OUTPUT / name
        directory.mkdir(exist_ok=True)
        source = directory / "probe.rs"
        source.write_text(text)
        entry = {"name": name, "source_sha256": sha(source.read_bytes()), "runs": []}
        report["cases"].append(entry)
        base = ["--edition=2024", "--crate-type=lib", "--target", TARGET,
                "--color=never", "--out-dir", str(directory), str(source)]
        for mode, command in (
            ("ordinary", ["rustc", *base]),
            ("flux", ["flux", *base, "--cfg", "flux", *FLAGS, "-Ffull-compilation=on",
                      "-Flog-dir=" + str(directory / "flux-log")]),
        ):
            code, log = run(command, env, directory, mode)
            entry["runs"].append({"mode": mode, "command": command, "exit_code": code})
            record()
            if mode == "ordinary" and code:
                raise RuntimeError(name + ": ordinary Rust compilation failed")
            if mode == "flux":
                if CRASH.search(log):
                    raise RuntimeError(name + ": Flux crashed")
                entry["summaries"] = SUMMARY.findall(log)
                entry["exit_code"] = code
                entry["refinement_rejection"] = (
                    bool(code) and "error[E0999]" in log and "Extent { ptr, len }" in log
                )
                record()
                return entry

    record()
    try:
        positive = case("positive", SOURCE.replace("CAPACITY", "len <= p.size"))
        summaries = positive["summaries"]
        if (positive["exit_code"] or len(summaries) != 1
                or summaries[0][0] != "1" or summaries[0][2] != "0"):
            report["status"] = "numeric-carrier-positive-open"
            report["mutation"] = "not attempted: positive did not pass"
        else:
            negative = case("missing-capacity", SOURCE.replace("CAPACITY", "true"))
            if not negative["refinement_rejection"]:
                raise RuntimeError("Missing capacity was not rejected at the carrier construction")
            report["status"] = "numeric-carrier-controlled-VM-open"
        record()
    except Exception as error:
        report.update(status="diagnostic-failed", reason=str(error))
        record()
        raise


if __name__ == "__main__":
    main()
