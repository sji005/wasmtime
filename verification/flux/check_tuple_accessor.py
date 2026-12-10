#!/usr/bin/env python3
"""Candidate-only annotation experiment on copied production Wiggle bodies.

The positive copy changes exactly two Flux attributes, never runtime code.
It is not an accepted original-production or Wasmtime-enabled proof.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from probe_original import ROOT, HERE, TARGET, FLAGS


def main():
    output = ROOT / "artifacts/fd-read/tuple-accessor"
    output.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0", CARGO_TERM_COLOR="never")
    receipt = json.loads(Path(env["FLUX_COMPAT_RECEIPT"]).read_text())
    assert hashlib.sha256(Path(env["FLUX_DRIVER"]).read_bytes()).hexdigest() == receipt["driver_sha256"]
    sysroot = Path(env["FLUX_SYSROOT"])
    assert sysroot.resolve() == Path(receipt["sysroot"]).resolve()
    for name, expected in receipt["sysroot_sha256"].items():
        assert hashlib.sha256((sysroot / name).read_bytes()).hexdigest() == expected, name
    primitive = json.loads(Path(env["FD_READ_PRIMITIVE_MANIFEST"]).read_text())
    assert primitive["source_sha256_lf"] == hashlib.sha256((HERE / "file_read_specs.rs").read_text().encode()).hexdigest()
    original = (ROOT / "crates/wiggle/src/lib.rs").read_text()
    old = next(a["annotation"] for a in json.loads((HERE / "annotations.json").read_text())["crates/wiggle/src/lib.rs"] if "pub fn as_slice_mut(" in a["anchor"])
    new = "    #[cfg_attr(flux, flux::sig(fn(&mut GuestMemory[@m], GuestPtr<[u8]>[@p]) -> Result<Option<&mut [u8]{n: n == p.pointer.1 && n <= m.slice_len}>{present: present == (m.kind != 1)}, GuestError>))]\n"
    helper_anchor = "    fn slice_parts(self) -> (u32, u32) {\n"
    helper_spec = "    #[cfg_attr(flux, flux::sig(fn(GuestPtr<[u8]>[@p]) -> (u32[p.pointer.0], u32[p.pointer.1])))]\n"
    assert original.count(old) == original.count(helper_anchor) == 1
    positive = original.replace(old, new).replace(helper_anchor, helper_spec + helper_anchor)
    assert positive.replace(helper_spec, "").replace(new, old) == original
    helper_body = helper_anchor + "        self.pointer\n"
    assert positive.count(helper_body) == 1
    assert positive.count("&mut slice[range]") == 1
    cases = {
        "positive": positive,
        "swapped-helper": positive.replace(helper_body, helper_anchor + "        let parts = self.pointer;\n        (parts.1, parts.0)\n"),
        "zero-length-result": positive.replace("&mut slice[range]", "&mut slice[range.start..range.start]"),
    }
    wrapper = output / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE)) + ")\nfrom probe_original import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    env.update(RUSTC_WORKSPACE_WRAPPER=str(wrapper), FD_READ_PROBE_CRATE="wiggle",
               FD_READ_PROBE_SELECTOR="def:as_slice_mut\ndef:slice_parts\ndef:validate_range",
               CARGO_TARGET_DIR=str(Path(env["RUNNER_TEMP"]) / "fd-read-tuple-accessor-target"))
    report = {"claim": "annotation-only copy of production bodies, slice-backed configuration only; candidate experiment, no accepted production theorem",
              "checker": receipt, "flags": FLAGS, "status": "running",
              "primitive_specifications": primitive,
              "original_sha256_lf": hashlib.sha256(original.encode()).hexdigest(),
              "positive_sha256_lf": hashlib.sha256(positive.encode()).hexdigest(),
              "annotation_changes": [{"before": old, "after": new}, {"anchor": helper_anchor, "insert": helper_spec}],
              "cases": []}
    try:
        for name, source in cases.items():
            case_dir = output / name
            snapshot = case_dir / "wiggle"
            shutil.copytree(ROOT / "crates/wiggle", snapshot, dirs_exist_ok=True)
            (snapshot / "src/lib.rs").write_text(source)
            case = {"name": name, "source_sha256_lf": hashlib.sha256(source.encode()).hexdigest(), "runs": []}
            report["cases"].append(case)
            case_env = dict(env, FD_READ_SOURCE_COPY=str(snapshot), FD_READ_PROBE_OUTPUT=str(case_dir))
            for mode in ("ordinary", "flux"):
                case_env["FD_READ_PROBE_MODE"] = mode
                command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wiggle", "--no-default-features", "--lib", "--", "--cfg", "fd_read_tuple_accessor_" + name.replace("-", "_") + "_" + mode]
                run = subprocess.run(command, cwd=ROOT, env=case_env, capture_output=True, text=True, timeout=900)
                log = run.stdout + run.stderr
                (case_dir / f"{mode}.log").write_text(log)
                case["runs"].append({"mode": mode, "command": command, "exit_code": run.returncode})
                print(f"{name}/{mode}: exit {run.returncode}\n{log}", flush=True)
                if mode == "ordinary":
                    assert run.returncode == 0, "Not ordinary Rust-valid: " + name
                else:
                    assert not re.search(r"internal (?:compiler|flux) error|panicked at|unsupported|not supported|timed out", log, re.I), "Open checker limitation: " + name
                    if name == "positive":
                        assert run.returncode == 0 and re.search(r"3 checked; \d+ trusted; 0 ignored", log), "Exact annotation experiment did not check all three bodies"
                    else:
                        assert run.returncode != 0 and "error[E0999]: refinement type error" in log, "Not a semantic mutation rejection: " + name
                (output / "result.json").write_text(json.dumps(report, indent=2) + "\n")
        report["status"] = "annotation-copy-checked-two-mutations-rejected"
    except Exception as error:
        report["status"] = "failed"
        report["reason"] = str(error)
        raise
    finally:
        (output / "result.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
