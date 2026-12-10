#!/usr/bin/env python3
"""Separate borrowed-source and Vec-destination pointer-copy obligations."""

import json
import os
from pathlib import Path
import platform
import subprocess

from m1_probe import FLAGS, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/copy-parts"
CELLS = """\
#![allow(dead_code)]
#[cfg(flux)] extern crate flux_core;
use std::cell::UnsafeCell;
#[cfg_attr(flux, flux::sig(fn(src: &[UnsafeCell<u8>][@n], dst: &mut [u8][n])))]
pub fn copy_cells(src: &[UnsafeCell<u8>], dst: &mut [u8]) {
    unsafe { std::ptr::copy(src.as_ptr().cast(), dst.as_mut_ptr(), src.len()) };
}
"""
GENERIC_CELLS = """\
#![allow(dead_code)]
#[cfg(flux)] extern crate flux_core;
use std::cell::UnsafeCell;
#[cfg_attr(flux, flux::sig(fn(src: &[UnsafeCell<T>][@n], dst: &mut [T][n])))]
pub fn copy_cells<T: Copy>(src: &[UnsafeCell<T>], dst: &mut [T]) {
    unsafe { std::ptr::copy(src.as_ptr().cast(), dst.as_mut_ptr(), src.len()) };
}
"""
VECTOR = """\
#![allow(dead_code)]
#[cfg(flux)] extern crate flux_core;
pub fn copy_vec(src: &[u8]) -> Vec<u8> {
    let mut dst = Vec::with_capacity(src.len());
    unsafe {
        std::ptr::copy(src.as_ptr(), dst.as_mut_ptr(), src.len());
        dst.set_len(src.len());
    }
    dst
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
        "claim": "Standalone pointer-shape diagnostics only; not a to_vec or M2 proof",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "checker": "unmodified pinned Flux", "flags": FLAGS,
        "limitations": "Standalone examples only; guest validation, VM identity, "
                       "data initialization and actual copy effects remain open.",
        "status": "running", "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    def attempt(name, text):
        directory = OUTPUT / name
        directory.mkdir(exist_ok=True)
        source = directory / "probe.rs"
        source.write_text(text)
        case = {"name": name, "source_sha256": sha(source.read_bytes()), "runs": []}
        report["cases"].append(case)
        base = ["--edition=2024", "--crate-type=lib", "--target", TARGET, "--color=never",
                "--out-dir", str(directory), str(source)]
        for mode, command in (
            ("ordinary", ["rustc", *base]),
            ("flux", ["flux", *base, "--cfg", "flux", *FLAGS, "-Ffull-compilation=on",
                      "-Flog-dir=" + str(directory / "flux-log")]),
        ):
            code, log = run(command, env, directory, mode)
            case["runs"].append({"mode": mode, "command": command, "exit_code": code})
            record()
            if mode == "ordinary" and code:
                raise RuntimeError(name + ": ordinary Rust compilation failed")
            if mode == "flux":
                case["status"] = classify(code, log, 1)
                case["summaries"] = SUMMARY.findall(log)
                record()
                return case, log

    record()
    try:
        for name, source, before, after in (
            ("cells", CELLS, "dst.as_mut_ptr(), src.len()", "dst.as_mut_ptr(), usize::MAX"),
            ("generic-cells", GENERIC_CELLS,
             "dst.as_mut_ptr(), src.len()", "dst.as_mut_ptr(), usize::MAX"),
            ("vector", VECTOR, "Vec::with_capacity(src.len())", "Vec::with_capacity(0)"),
        ):
            if source.count(before) != 1:
                raise RuntimeError(name + ": mutation anchor changed")
            positive, _ = attempt(name + "-positive", source)
            if positive["status"] == "checker-crash":
                raise RuntimeError(name + ": Flux crashed")
            if positive["status"] != "positive-checked-mutations-required":
                report[name] = "open-positive-" + positive["status"]
                continue
            negative, log = attempt(name + "-negative", source.replace(before, after, 1))
            if negative["status"] == "checker-crash":
                raise RuntimeError(name + " mutation: Flux crashed")
            if (negative["status"] == "open-refinement-obligation"
                    and "a precondition cannot be proved" in log
                    and "std::ptr::copy" in log):
                report[name] = "controlled-standalone-check"
            else:
                report[name] = "open-negative-" + negative["status"]
        report["status"] = "diagnostics-complete-copy-safety-open"
        record()
    except Exception as error:
        report["status"] = "diagnostic-failed"
        report["reason"] = str(error)
        record()
        raise


if __name__ == "__main__":
    main()
