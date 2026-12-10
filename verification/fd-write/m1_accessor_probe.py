#!/usr/bin/env python3
"""Check the approved immutable accessor refactor with stock Flux."""

import json
import os
from pathlib import Path
import platform
import shutil
import subprocess

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET
from m1_probe import classify, discover, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m1-accessor"
IDENTITY = """

/// Runner-only check that both production accessors preserve their pointer fields.
#[cfg(fd_write_m1_witness)]
#[cfg_attr(flux, flux::sig(fn(ptr: GuestPtr<[u8]>) -> bool[true]))]
fn fd_write_m1_slice_accessors_identity(ptr: GuestPtr<[u8]>) -> bool {
    let offset = ptr.slice_offset();
    let len = ptr.slice_len();
    (offset, len) == ptr.offset()
}
"""


def prepare(snapshot):
    shutil.copytree(ROOT / "crates/wiggle", snapshot)
    source = snapshot / "src/lib.rs"
    original = source.read_text()
    start = original.index("    pub fn as_slice_mut(")
    start = original.rfind("    /// Attempts return `ptr` as a raw slice of mutable bytes", 0, start)
    end = original.index("\n    }\n", start) + len("\n    }\n")
    text = original[:start] + original[end:]
    assert text.count("fn slice_offset(&self) -> u32") == 1
    assert text.count("fn slice_len(&self) -> u32") == 1
    assert text.count("let offset = ptr.slice_offset();") == 1
    assert text.count("let len = ptr.slice_len();") == 1
    text += IDENTITY
    source.write_text(text)
    return source, {
        "production_source_sha256": sha((ROOT / "crates/wiggle/src/lib.rs").read_bytes()),
        "snapshot_source_sha256": sha(source.read_bytes()),
        "accessor_method_text_sha256": sha(
            _method_text(original, "    pub fn as_slice(", "\n    /// Same as [`GuestMemory::as_slice`]")
        ),
        "offset_method_text_sha256": sha(
            _method_text(original, "    fn slice_offset(&self)", "\n\n    /// Returns the byte length")
        ),
        "length_method_text_sha256": sha(
            _method_text(original, "    fn slice_len(&self)", "\n}\n\nimpl GuestPtr<str>")
        ),
        "checked_identity_contracts_sha256": [
            sha("    #[cfg_attr(flux, flux::sig(fn(&GuestPtr<[u8]>[@p]) -> u32[p.pointer.0]))]\n".encode()),
            sha("    #[cfg_attr(flux, flux::sig(fn(&GuestPtr<[u8]>[@p]) -> u32[p.pointer.1]))]\n".encode()),
        ],
        "snapshot_transformations": [
            "removed only the as_slice_mut method and its documentation/Flux attribute to avoid substring selection",
            "appended an untrusted identity witness",
        ],
    }


def _method_text(source, start, end):
    begin = source.index(start)
    finish = source.index(end, begin)
    return source[begin:finish].encode()


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified pinned M0 controls must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Compatibility drivers are not permitted")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    source, provenance = prepare(OUTPUT / "wiggle")
    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text(
        "#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
        + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n"
    )
    wrapper.chmod(0o755)
    env = dict(
        os.environ,
        RUSTUP_TOOLCHAIN="nightly-2026-10-22",
        CARGO_INCREMENTAL="0",
        CARGO_TERM_COLOR="never",
        RUSTC_WORKSPACE_WRAPPER=str(wrapper),
        FD_WRITE_M1_CRATE="wiggle",
        FD_WRITE_M1_SNAPSHOT=str(OUTPUT / "wiggle"),
    )
    command = [
        "cargo", "rustc", "--locked", "--target", TARGET, "-p", "wiggle",
        "--no-default-features", "--features",
        "wasmtime,wasmtime/runtime,wasmtime/std", "--lib", "--",
        "--cfg", "fd_write_m1_witness",
    ]
    report = {
        "claim": "Approved production scalar accessor text only; no complete M1 claim",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "checker": "unmodified pinned Flux",
        "flags": FLAGS,
        "snapshot": provenance,
        "trust": "Both concrete scalar identity contracts are checked, not trusted; inherited File/Range specs only",
        "status": "running",
        "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    record()
    output = OUTPUT / "hir"
    output.mkdir(exist_ok=True)
    hir_env = dict(env, FD_WRITE_M1_MODE="ordinary", FD_WRITE_M1_CASE_OUTPUT=str(output))
    hir_command = command + ["--cfg", "fd_write_m1_hir", "-Zunpretty=hir-tree"]
    code, hir = run(hir_command, hir_env, output, "hir")
    if code:
        raise RuntimeError("HIR discovery failed before any Flux check")
    methods = ["slice_offset", "slice_len", "as_slice", "validate_range",
               "fd_write_m1_slice_accessors_identity"]
    selectors, matched = discover(hir, "wiggle", methods)
    report["hir_owners"] = matched
    report["selection"] = ["def:" + item for item in selectors]
    record()

    def attempt(name, selected, mutation=None):
        case_dir = OUTPUT / name
        case_dir.mkdir(exist_ok=True)
        selectors = ["def:" + item for item in selected]
        case = {
            "name": name,
            "selectors": selectors,
            "expected_checked_bodies": len(matched_for(selected, methods, matched)),
            "mutation": mutation or False,
            "snapshot_source_sha256": sha(source.read_bytes()),
            "runs": [],
        }
        report["cases"].append(case)
        current_env = dict(
            env,
            FD_WRITE_M1_CASE_OUTPUT=str(case_dir),
            FD_WRITE_M1_SELECTORS=json.dumps(selectors),
        )
        for mode in ("ordinary", "flux"):
            current_env["FD_WRITE_M1_MODE"] = mode
            current = command + ["--cfg", "fd_write_m1_" + name.replace("-", "_") + "_" + mode]
            code, log = run(current, current_env, case_dir, mode)
            case["runs"].append({"mode": mode, "command": current, "exit_code": code})
            if mode == "ordinary":
                if code:
                    case["status"] = "ordinary-compilation-failed"
                    record()
                    raise RuntimeError(name + ": ordinary Rust compilation failed")
                continue
            case["status"] = classify(code, log, case["expected_checked_bodies"])
            case["summaries"] = SUMMARY.findall(log)
            record()
            if CRASH.search(log):
                report["status"] = "stopped-on-stock-Flux-crash"
                record()
                raise RuntimeError(name + ": stop after stock Flux crash")
            return case
        return case

    identity = attempt("identity", [
        "slice_offset", "slice_len", "fd_write_m1_slice_accessors_identity"
    ])
    if identity["status"] != "positive-checked-mutations-required":
        report["status"] = "identity-open; mutations-not-run"
        record()
        return 1

    for name, before, after in (
        ("wrong-offset",
         "    fn slice_offset(&self) -> u32 {\n        self.pointer.0\n    }",
         "    fn slice_offset(&self) -> u32 {\n        0\n    }"),
        ("wrong-length",
         "    fn slice_len(&self) -> u32 {\n        self.pointer.1\n    }",
         "    fn slice_len(&self) -> u32 {\n        0\n    }"),
    ):
        original = source.read_text()
        assert original.count(before) == 1
        source.write_text(original.replace(before, after, 1))
        try:
            result = attempt(
                name,
                ["slice_offset", "slice_len", "fd_write_m1_slice_accessors_identity"],
                mutation={"before": before, "after": after},
            )
        finally:
            source.write_text(original)
        if result["status"] != "open-refinement-obligation":
            report["status"] = name + "-control-not-rejected"
            record()
            return 1
        result["accepted_refinement_rejection"] = True
        record()

    accessor = attempt(
        "accessor", ["slice_offset", "slice_len", "as_slice", "validate_range"]
    )
    if accessor["status"] != "positive-checked-mutations-required":
        report["status"] = "accessor-open; M1-remains-open"
        record()
        return 1
    report["status"] = "accessor-and-identity-controls-checked-M1-open"
    record()
    return 0


def matched_for(selected, methods, matched):
    wanted = set(selected)
    if wanted == set(methods):
        return matched
    owners = []
    for method in selected:
        found = [owner for owner in matched if owner.endswith("::" + method)]
        if not found and method in matched:
            found = [method]
        if len(found) != 1:
            raise RuntimeError("Expected one HIR owner for selected body: " + method)
        owners.extend(found)
    return owners


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        (OUTPUT / "infrastructure-error.txt").write_text(repr(error) + "\n")
        result = OUTPUT / "result.json"
        report = json.loads(result.read_text()) if result.is_file() else {}
        if report.get("status") != "stopped-on-stock-Flux-crash":
            report["status"] = "infrastructure-failed"
        report["reason"] = repr(error)
        save(result, report)
        raise
