#!/usr/bin/env python3
"""Test the approved diagnostic Vec<u8> allocation bridge and its limits."""

import json
import os
from pathlib import Path
import platform
import subprocess

from m1_probe import FLAGS, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/vec-bridge"
HEADER = """\
#![allow(dead_code)]
#[cfg(flux)] extern crate flux_core;
use std::cell::UnsafeCell;
#[cfg_attr(flux, flux::refined_by(n: int))]
struct Alloc {
    #[cfg_attr(flux, flux::field(Vec<u8>[0]))]
    vec: Vec<u8>,
    #[cfg_attr(flux, flux::field(*mut{p: p.addr > 0 && p.base <= p.addr
        && n <= p.size && n <= isize::MAX && p.addr + n <= usize::MAX} u8))]
    ptr: *mut u8,
    #[cfg_attr(flux, flux::field(usize[n]))]
    len: usize,
}
"""
SHAPE = HEADER + """\
#[cfg_attr(flux, flux::sig(fn(v: Vec<u8>[0], ptr: *mut[@p] u8, n: usize) -> Alloc[n]
    requires p.addr > 0 && p.base <= p.addr && CAPACITY
        && n <= isize::MAX && p.addr + n <= usize::MAX))]
fn make(v: Vec<u8>, ptr: *mut u8, n: usize) -> Alloc {
    Alloc { vec: v, ptr, len: n }
}
"""
BRIDGE = HEADER + """\
#[cfg_attr(flux, flux::sig(fn(n: usize) -> Alloc[n]))]
#[cfg_attr(flux, flux::trusted)]
fn allocate(n: usize) -> Alloc {
    let mut vec = Vec::with_capacity(n);
    let ptr = vec.as_mut_ptr();
    Alloc { vec, ptr, len: n }
}
"""
COPY = """\
pub fn copy(src: &[UnsafeCell<u8>]) {
    let allocation = allocate(src.len());
    unsafe { std::ptr::copy(src.as_ptr().cast(), allocation.ptr, src.len()) };
}
"""
SET_LEN = """\
pub fn copy(src: &[UnsafeCell<u8>]) -> Vec<u8> {
    let mut allocation = allocate(src.len());
    unsafe {
        std::ptr::copy(src.as_ptr().cast(), allocation.ptr, src.len());
        allocation.vec.set_len(src.len());
    }
    allocation.vec
}
"""
ASSERT = """
#[cfg_attr(flux, flux::sig(fn(bool[true])))]
fn assert_true(_: bool) {}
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
        "claim": "Standalone Vec<u8> diagnostic under an explicitly trusted allocation bridge",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "checker": "unmodified pinned Flux", "flags": FLAGS,
        "trust": "On normal return the bridge assumes the zero-length Vec and pointer "
                 "refer to the same live owned allocation, with at least the requested "
                 "bytes, valid alignment and numeric bounds. Zero capacity uses a nonnull "
                 "aligned pointer; no nonzero byte access is permitted. The bridge body, "
                 "ownership, provenance, allocation and initialization are not proved.",
        "limitations": "Standalone byte copy only; no original-body, guest-memory, generic "
                       "layout, initialized-set_len, stream or M2 proof.",
        "status": "running", "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    def attempt(name, text, expected_checked, expected_trusted):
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
                case["status"] = classify(code, log, expected_checked)
                case["summaries"] = SUMMARY.findall(log)
                if case["status"] == "checker-crash":
                    raise RuntimeError(name + ": Flux crashed")
                if case["status"] == "positive-checked-mutations-required":
                    if int(case["summaries"][0][1]) != expected_trusted:
                        raise RuntimeError(name + ": unexpected trusted-body count")
                record()
                return case, log

    record()
    try:
        shape_text = SHAPE.replace("CAPACITY", "n <= p.size")
        shape, _ = attempt("carrier-positive", shape_text, 1, 0)
        if shape["status"] != "positive-checked-mutations-required":
            report["status"] = "open-carrier-" + shape["status"]
            report["bridge"] = "not attempted: carrier positive did not pass"
            record()
            return
        missing, log = attempt("carrier-missing-capacity", SHAPE.replace("CAPACITY", "true"), 1, 0)
        if (missing["status"] != "open-refinement-obligation"
                or "a precondition cannot be proved" not in log
                or "Alloc { vec: v, ptr, len: n }" not in log):
            raise RuntimeError("Carrier missing-capacity control was not rejected")
        positive, _ = attempt("copy-positive", BRIDGE + COPY, 1, 1)
        if positive["status"] != "positive-checked-mutations-required":
            report["status"] = "open-conditional-copy-" + positive["status"]
            report["mutations"] = "not attempted: copy positive did not pass"
            record()
            return
        wrong, log = attempt("copy-zero-capacity", BRIDGE + COPY.replace(
            "allocate(src.len())", "allocate(0)", 1), 1, 1)
        if (wrong["status"] != "open-refinement-obligation"
                or "a precondition cannot be proved" not in log
                or "std::ptr::copy" not in log):
            raise RuntimeError("Zero-capacity copy was not rejected at ptr::copy")
        report["copy"] = "checked only under the trusted allocation bridge"

        set_len, _ = attempt("set-len-positive", BRIDGE + SET_LEN, 1, 1)
        if set_len["status"] == "positive-checked-mutations-required":
            negative, _ = attempt("set-len-oversized", BRIDGE + SET_LEN.replace(
                "allocation.vec.set_len(src.len())", "allocation.vec.set_len(usize::MAX)", 1), 1, 1)
            report["set_len_control"] = (
                "accepted-invalid-mutation" if negative["status"] == "positive-checked-mutations-required"
                else "rejected-or-open-" + negative["status"]
            )
        else:
            report["set_len_control"] = "not attempted: positive did not pass"

        anchor = "    allocation.vec\n}"
        if SET_LEN.count(anchor) != 1:
            raise RuntimeError("Missing length comparison anchor")
        length_text = BRIDGE + SET_LEN.replace(
            anchor, "    assert_true(allocation.vec.len() == src.len());\n" + anchor, 1
        ) + ASSERT
        length, _ = attempt("length-comparison", length_text, 2, 1)
        if length["status"] == "positive-checked-mutations-required":
            wrong, log = attempt("length-zero", length_text.replace(
                "allocation.vec.set_len(src.len())", "allocation.vec.set_len(0)", 1), 2, 1)
            if (wrong["status"] != "open-refinement-obligation"
                    or "a precondition cannot be proved" not in log
                    or "assert_true(allocation.vec.len() == src.len())" not in log):
                raise RuntimeError("Wrong length was not rejected at the assertion")
            report["length"] = "conditional equality checked"
        else:
            report["length"] = "open-" + length["status"]
        report["status"] = "diagnostic-complete-copy-safety-open"
        record()
    except Exception as error:
        report["status"] = "diagnostic-failed"
        report["reason"] = str(error)
        record()
        raise


if __name__ == "__main__":
    raise RuntimeError("Historical trusted bridge disabled by the stock-only continuation rule")
