#!/usr/bin/env python3
"""Runner-only acceptance controls for the reviewed immutable primitive spec.

Never execute generated probes. No production accessor, VM getter or local
helper is trusted. Keep this spec out of other checks until acceptance is met.
"""

import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/immutable-slice-spec"
TOOLCHAIN = "nightly-2026-10-22"
PREMISES = [
    "p.addr > 0",
    "p.base <= p.addr",
    "p.size >= 0",
    "p.addr % ELEM::align_of() == 0",
    "width * ELEM::size_of() <= p.size",
    "width * ELEM::size_of() <= isize::MAX",
    "p.addr + width * ELEM::size_of() <= usize::MAX",
]
BORROWED = """#[cfg(flux)]
extern crate flux_core;

// The borrow supplies validity, initialization, immutability and lifetime.
#[cfg_attr(flux, flux::sig(fn(source: &[u8][@n]) -> &[u8][n]))]
pub fn rebuild(source: &[u8]) -> &[u8] {
    unsafe { core::slice::from_raw_parts(source.as_ptr(), source.len()) }
}
"""
NO_WRAP = """#[cfg(flux)]
extern crate flux_core;

// Stock raw-pointer invariant: p.addr + p.size <= usize::MAX.
#[cfg_attr(flux, flux::sig(fn(start: *const[@p] u8, width: usize)
    requires width <= p.size
    ensures p.addr + width <= usize::MAX))]
pub fn no_wrap(_start: *const u8, _width: usize) {}
"""


def bounded(element, premises=None, count="width"):
    requirements = " && ".join(PREMISES if premises is None else premises)
    if element != "T":
        size, alignment = {"u8": (1, 1), "u16": (2, 2), "()": (0, 1)}[element]
        requirements = requirements.replace("ELEM::size_of()", str(size)).replace(
            "ELEM::align_of()", str(alignment))
    return ("""#[cfg(flux)]
extern crate flux_core;

/// # Safety
/// Caller supplies a live allocation containing width initialized, valid ELEM
/// values, shared for 'a without mutation except through permitted UnsafeCell.
/// Numeric premises do not establish these permissions. Diagnostic only.
#[cfg_attr(flux, flux::sig(fn(start: *const[@p] ELEM, width: usize) -> &[ELEM][width]
    requires REQUIREMENTS))]
pub unsafe fn rebuild<'aGENERIC>(start: *const ELEM, width: usize) -> &'a [ELEM] {
    unsafe { core::slice::from_raw_parts(start, COUNT) }
}
""".replace("REQUIREMENTS", requirements).replace("COUNT", count)
        .replace("GENERIC", ", T" if element == "T" else "").replace("ELEM", element))


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("All compilation and verification runs on x86-64 Linux Actions")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unchanged M0 must pass before loading the new spec")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("A compatibility driver is not permitted")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, RUSTUP_TOOLCHAIN=TOOLCHAIN)
    spec_dir = OUTPUT / "primitive"
    spec_dir.mkdir(exist_ok=True)
    source = HERE / "immutable_slice_specs.rs"
    shutil.copyfile(source, spec_dir / source.name)
    report = {
        "claim": "Immutable standard-library constructor contract controls only; M1 remains open",
        "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "spec_source_sha256": sha(source.read_bytes()),
        "checker": "unmodified pinned Flux", "flags": FLAGS,
        "new_trusted_specifications": ["core::slice::from_raw_parts"],
        "unencoded_obligations": ["single allocation/provenance", "initialized valid T values",
                                  "liveness and output lifetime", "shared access and mutation permissions"],
        "production_bodies_checked": [], "cases": [], "status": "running",
    }

    def persist():
        save(OUTPUT / "result.json", report)

    persist()
    try:
        command = ["flux", "--crate-name", "fd_write_immutable_primitive", "--edition=2024",
                   "--crate-type=lib", "--target", TARGET, "--color=never", "--emit=metadata,link",
                   "--out-dir", str(spec_dir), "--cfg", "flux", "-Ffull-compilation=on", *FLAGS,
                   "-Flog-dir=" + str(spec_dir / "flux-log"), str(source)]
        code, log = run(command, env, spec_dir, "compile")
        report["spec_compilation"] = {"command": command, "exit_code": code}
        persist()
        if code or CRASH.search(log):
            raise RuntimeError("Primitive specification did not compile; no acceptance probes run")
        artifacts = {}
        for extension in ("rlib", "rmeta", "fluxmeta"):
            paths = list(spec_dir.glob("*." + extension))
            if len(paths) != 1:
                raise RuntimeError("Expected one primitive artifact for " + extension)
            artifacts[extension] = {"path": str(paths[0]), "sha256": sha(paths[0].read_bytes())}
        report["spec_artifacts"] = artifacts
        save(spec_dir / "extern-specs.json", {
            "crate": "fd_write_immutable_primitive", "source_sha256": report["spec_source_sha256"],
            "artifacts": artifacts, "trusted": report["new_trusted_specifications"],
            "scope": "isolated acceptance probes only; not exported through GITHUB_ENV",
        })
        persist()

        def case(name, text, expected, loaded=True, anchor="core::slice::from_raw_parts"):
            output = OUTPUT / name
            output.mkdir(exist_ok=True)
            path = output / "probe.rs"
            path.write_text(text)
            current = {"name": name, "source_sha256": sha(path.read_bytes()),
                       "expected": expected, "new_spec_loaded": loaded, "runs": []}
            report["cases"].append(current)
            persist()
            for mode in ("ordinary", "flux"):
                command = ["rustc" if mode == "ordinary" else "flux", "--edition=2024",
                           "--crate-type=lib", "--target", TARGET, "--color=never",
                           "--out-dir", str(output), str(path)]
                if mode == "flux":
                    command += ["--cfg", "flux", *FLAGS, "-Flog-dir=" + str(output / "flux-log")]
                    if loaded:
                        command += ["-Zunstable-options"]
                        for extension in ("rlib", "rmeta"):
                            command += ["--extern", "force:fd_write_immutable_primitive=" + artifacts[extension]["path"]]
                        command += ["-L", "dependency=" + str(spec_dir)]
                code, log = run(command, env, output, mode)
                current["runs"].append({"mode": mode, "command": command, "exit_code": code})
                persist()
                if mode == "ordinary":
                    if code:
                        raise RuntimeError(name + ": ordinary Rust failed")
                    continue
                if CRASH.search(log) or code == 124 or re.search(r"unsupported|not supported|not yet implemented|timed out", log, re.I):
                    current["status"] = "checker-or-solver-limitation"
                    persist()
                    raise RuntimeError(name + ": checker/solver limitation; stop")
                if expected == "positive":
                    counts = SUMMARY.findall(log)
                    if code or len(counts) != 1 or counts[0][:3] != ("1", "0", "0"):
                        current["status"] = "open-positive-obligation"
                        persist()
                        raise RuntimeError(name + ": positive or exact coverage did not pass")
                    current["summaries"] = counts
                    current["status"] = "positive-checked"
                else:
                    message = ("a postcondition cannot be proved" if expected == "postcondition"
                               else "a precondition cannot be proved")
                    if not code or "error[E0999]: refinement type error" not in log or message not in log or (anchor and anchor not in log):
                        current["status"] = "unexpected-control-result"
                        persist()
                        raise RuntimeError(name + ": expected constructor refinement rejection missing")
                    current["status"] = "rejected-" + expected
                persist()
                print(name + ": " + current["status"], flush=True)
            return current

        # Confirm that the exact-length failure still exists without the new spec.
        case("no-spec-exact-borrow", BORROWED, "postcondition", loaded=False)
        # Check all bounded positives before generating negative variants.
        for element, label in (("u8", "bytes"), ("u16", "two-byte-elements"),
                               ("()", "zero-sized-elements"), ("T", "generic-elements")):
            case("bounded-" + label, bounded(element), "positive")
        case("bounded-wrong-length", bounded("u8", count="0"), "postcondition")
        case("zst-wrong-element-count", bounded("()", count="0"), "postcondition")
        # No-wrap is implied by capacity plus the existing pointer invariant.
        # The first run incorrectly expected its omission to fail. Check the
        # actual implication and reject a stronger, false strict upper bound.
        case("pointer-capacity-implies-no-wrap", NO_WRAP, "positive", loaded=False)
        case("pointer-capacity-false-strict-bound", NO_WRAP.replace(
            "ensures p.addr + width <= usize::MAX", "ensures p.addr + width < usize::MAX"),
            "postcondition", loaded=False, anchor=None)
        case("redundant-explicit-nonwrapping", bounded("u16", [p for p in PREMISES if p !=
             "p.addr + width * ELEM::size_of() <= usize::MAX"]), "positive")
        controls = [
            ("missing-capacity", "width * ELEM::size_of() <= p.size"),
            ("missing-alignment", "p.addr % ELEM::align_of() == 0"),
            ("missing-non-null", "p.addr > 0"),
            ("missing-isize-limit", "width * ELEM::size_of() <= isize::MAX"),
            ("missing-allocation-lower-bound", "p.base <= p.addr"),
        ]
        for name, removed in controls:
            case(name, bounded("u16", [p for p in PREMISES if p != removed]), "precondition")
        mistaken_units = ["width <= p.size" if p == "width * ELEM::size_of() <= p.size" else p
                          for p in PREMISES]
        case("elements-compared-to-byte-capacity", bounded("u16", mistaken_units), "precondition")
        # Empty and ZST cases still require non-nullness/alignment, and report
        # element counts independently from byte counts.
        empty = bounded("u16").replace("width: usize", "width: usize[0]", 1)
        case("empty-aligned", empty, "positive")
        case("empty-missing-non-null", bounded("u16", PREMISES[1:]).replace(
            "width: usize", "width: usize[0]", 1), "precondition")
        case("empty-missing-alignment", bounded("u16", [p for p in PREMISES if p !=
             "p.addr % ELEM::align_of() == 0"]).replace("width: usize", "width: usize[0]", 1), "precondition")
        case("zst-missing-non-null", bounded("()", PREMISES[1:]), "precondition")

        # Do not strengthen as_ptr or weaken the constructor. The stock pointer
        # invariant may already supply the previously suspected no-wrap gap.
        try:
            case("borrowed-reconstruction", BORROWED, "positive")
        except RuntimeError:
            latest = report["cases"][-1]
            log = (OUTPUT / "borrowed-reconstruction/flux.log").read_text()
            if (latest["status"] != "open-positive-obligation" or
                    "a precondition cannot be proved" not in log or
                    "error[E0999]: refinement type error" not in log):
                raise
            report["status"] = "bounded-controls-passed-borrowed-precondition-open"
            report["composition"] = "not attempted: borrowed constructor call still has an open premise"
        else:
            case("borrowed-wrong-length", BORROWED.replace("source.len())", "0)"), "postcondition")
            report["status"] = "isolated-constructor-controls-passed"
            report["composition"] = "not attempted in this acceptance run; VM extent remains separate"
        persist()
    except Exception as error:
        report["status"] = "stopped-on-infrastructure-or-control-failure"
        report["reason"] = str(error)
        persist()
        raise


if __name__ == "__main__":
    main()
