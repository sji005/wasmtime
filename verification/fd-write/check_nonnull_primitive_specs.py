#!/usr/bin/env python3
"""Gate approved diagnostic-only nonnull primitive contracts with controls."""

import json
import os
import platform
import subprocess

from m1_frontier import EXPOSED_NONNULL, NONZERO_GET
from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/nonnull-primitive-spec"
SPEC = HERE / "nonnull_primitive_specs.rs"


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
        "claim": "Diagnostic-only trusted primitive contracts; no allocation or M1 proof",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "spec_sha256": sha(SPEC.read_bytes()),
        "trusted": ["NonZeroUsize::get returns positive",
                    "with_exposed_provenance_mut preserves the input address"],
        "flags": FLAGS, "status": "running", "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    record()
    try:
        spec_dir = OUTPUT / "spec"
        spec_dir.mkdir(exist_ok=True)
        command = [
            "flux", "--crate-name", "fd_write_nonnull_primitive_spec", "--edition=2024",
            "--crate-type=lib", "--target", TARGET, "--emit=metadata,link",
            "--out-dir", str(spec_dir), "--cfg", "flux", "-Ffull-compilation=on",
            *FLAGS, "-Flog-dir=" + str(spec_dir / "flux-log"), str(SPEC),
        ]
        code, log = run(command, env, spec_dir, "compile")
        report["spec_command"], report["spec_exit_code"] = command, code
        record()
        if code or CRASH.search(log):
            raise RuntimeError("Nonnull primitive specifications did not compile")
        artifacts = {}
        for kind in ("rmeta", "rlib", "fluxmeta"):
            matches = list(spec_dir.glob("*." + kind))
            if len(matches) != 1:
                raise RuntimeError(f"Expected one {kind} spec artifact: {matches}")
            artifacts[kind] = str(matches[0])
        report["spec_artifacts"] = artifacts
        record()

        def case(name, text, expected, anchor):
            directory = OUTPUT / name
            directory.mkdir(exist_ok=True)
            source = directory / "probe.rs"
            source.write_text(text)
            entry = {"name": name, "source_sha256": sha(source.read_bytes()), "runs": []}
            report["cases"].append(entry)
            record()
            base = ["--edition=2024", "--crate-type=lib", "--target", TARGET,
                    "--color=never", "--out-dir", str(directory), str(source)]
            flux = ["flux", *base, "--cfg", "flux", *FLAGS, "-Ffull-compilation=on",
                    "-Zunstable-options",
                    "--extern", "force:fd_write_nonnull_primitive_spec=" + artifacts["rmeta"],
                    "--extern", "force:fd_write_nonnull_primitive_spec=" + artifacts["rlib"],
                    "-L", "dependency=" + str(spec_dir),
                    "-Flog-dir=" + str(directory / "flux-log")]
            for mode, command in (("ordinary", ["rustc", *base]), ("flux", flux)):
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
                          or "a postcondition cannot be proved" not in log or anchor not in log):
                        raise RuntimeError(f"{name}: expected postcondition rejection at {anchor}")
                    entry["status"] = "passed" if expected == "pass" else "rejected-as-expected"
                    record()

        case("nonzero-positive", NONZERO_GET, "pass", "value.get()")
        case("nonzero-stronger", NONZERO_GET.replace("v > 0", "v > 1"),
             "reject", "value.get()")
        case("address-positive", EXPOSED_NONNULL, "pass", "with_exposed_provenance_mut(addr)")
        case("address-zero", EXPOSED_NONNULL.replace("with_exposed_provenance_mut(addr)",
                                                    "with_exposed_provenance_mut(0)"),
             "reject", "with_exposed_provenance_mut(0)")
        exact = EXPOSED_NONNULL.replace("addr: usize{addr > 0}", "addr: usize")
        exact = exact.replace("p.addr > 0", "p.addr == addr")
        case("address-exact", exact, "pass", "with_exposed_provenance_mut(addr)")
        report["status"] = "diagnostic-controls-passed-M1-open"
        record()
    except Exception as error:
        report["status"] = "diagnostic-failed"
        report["reason"] = str(error)
        record()
        raise


if __name__ == "__main__":
    main()
