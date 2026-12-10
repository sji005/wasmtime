#!/usr/bin/env python3
"""Check actual production P1 ReadBuffer methods; stop on positive failure."""

import hashlib
from collections import Counter
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from baseline_checker import verify
from probe_original import ROOT, HERE, TARGET, FLAGS


def check_positive_coverage(timings, log):
    """Require exact method identities; account for known tracing statics separately."""
    expected = Counter({f"p1::ReadBuffer::{name}": 1 for name in ("new", "len", "prefix")})
    entries = timings["functions"]
    methods = Counter()
    statics = Counter()
    for entry in entries:
        path = entry["def_path"]
        if re.search(r"::__CALLSITE(?:::META)?$", path):
            statics[path] += 1
        else:
            methods[path] += 1
    if methods != expected:
        raise RuntimeError(f"Exact ReadBuffer coverage mismatch: {dict(methods)}")
    plain = re.sub(r"\x1b\[[0-9;]*m", "", log)
    summaries = re.findall(r"^summary\. (\d+) functions processed: (\d+) checked; (\d+) trusted; (\d+) ignored\.", plain, re.M)
    if len(summaries) != 1:
        raise RuntimeError("Missing or ambiguous Flux coverage summary")
    processed, checked, trusted, ignored = map(int, summaries[0])
    if ignored != 0 or processed - trusted != 3 or checked != len(entries):
        raise RuntimeError("Flux summary disagrees with exact method/static coverage")
    return {"methods": dict(methods), "tracing_static_entries": sum(statics.values()),
            "distinct_static_display_paths": len(statics), "total_body_entries": len(entries),
            "processed_functions": processed, "trusted_functions": trusted, "ignored_functions": ignored}


def main():
    output = ROOT / "artifacts/fd-read/read-buffer"
    output.mkdir(parents=True, exist_ok=True)
    identity = verify()
    source = (ROOT / "crates/wasi/src/p1.rs").read_text()
    selectors = "def:ReadBuffer::new\ndef:ReadBuffer>::new\ndef:ReadBuffer::len\ndef:ReadBuffer>::len\ndef:ReadBuffer::prefix\ndef:ReadBuffer>::prefix"
    wrapper = output / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE)) + ")\nfrom probe_original import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0", CARGO_TERM_COLOR="never",
               RUSTC_WORKSPACE_WRAPPER=str(wrapper), FD_READ_PROBE_CRATE="wasmtime_wasi", FD_READ_PROBE_SELECTOR=selectors,
               FD_READ_PROBE_TIMINGS="1")
    env.pop("FD_READ_SOURCE_COPY", None)
    report = {"claim": "Actual production ReadBuffer constructor, length and prefix only; metadata, selector, copy-back and whole fd_read unverified",
              "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "production_sha256_lf": hashlib.sha256(source.encode()).hexdigest(), "compiler_identity": identity,
              "flags": FLAGS, "diagnostic_flags": ["-Ftimings=on"], "selectors": selectors, "status": "running", "cases": []}
    mutations = {
        "swapped-constructor": ("        Self { offset, len }", "        Self { offset: len, len: offset }"),
        "wrong-length": ("    fn len(&self) -> u32 {\n        self.len", "    fn len(&self) -> u32 {\n        self.offset"),
        "changed-prefix-base": ("Some(Self::new(self.offset, len))", "Some(Self::new(0, len))"),
        "wrong-prefix-length": ("Some(Self::new(self.offset, len))", "Some(Self::new(self.offset, self.len))"),
        "missing-prefix-guard": ("if len <= self.len {", "if true {"),
    }
    cases = [("positive", source)]
    for name, (before, after) in mutations.items():
        assert source.count(before) == 1, name
        cases.append((name, source.replace(before, after)))
    try:
        for name, body in cases:
            case_dir = output / name
            case_dir.mkdir(exist_ok=True)
            case_env = dict(env, FD_READ_PROBE_OUTPUT=str(case_dir))
            if name != "positive":
                snapshot = case_dir / "wasi"
                shutil.copytree(ROOT / "crates/wasi", snapshot, dirs_exist_ok=True)
                (snapshot / "src/p1.rs").write_text(body)
                case_env["FD_READ_SOURCE_COPY"] = str(snapshot)
            case = {"name": name, "p1_sha256_lf": hashlib.sha256(body.encode()).hexdigest(), "runs": []}
            report["cases"].append(case)
            for mode in ("ordinary", "flux"):
                case_env["FD_READ_PROBE_MODE"] = mode
                timings_path = case_dir / "flux-log/wasmtime_wasi-timings.json"
                if mode == "flux":
                    timings_path.unlink(missing_ok=True)
                command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wasmtime-wasi", "--no-default-features", "--features", "p1", "--lib", "--", "--cfg", "fd_read_buffer_" + name.replace("-", "_") + "_" + mode]
                result = subprocess.run(command, cwd=ROOT, env=case_env, text=True, capture_output=True, timeout=1200)
                log = result.stdout + result.stderr
                (case_dir / f"{mode}.log").write_text(log)
                case["runs"].append({"mode": mode, "command": command, "exit_code": result.returncode})
                for i, line in enumerate(log.splitlines()):
                    if line.startswith("error"):
                        print("\n".join(log.splitlines()[i:i+14]), flush=True)
                    elif line.startswith("summary."):
                        print(line, flush=True)
                print(f"{name}/{mode}: exit {result.returncode}", flush=True)
                if mode == "ordinary":
                    if result.returncode:
                        raise RuntimeError("Ordinary Rust failed; stop for user review: " + name)
                elif re.search(r"internal (?:compiler|flux) error|panicked at|unsupported|not supported|timed out", log, re.I):
                    raise RuntimeError("Checker limitation; stop for user review: " + name)
                elif name == "positive":
                    if result.returncode:
                        raise RuntimeError("Production positive proof failed; stop for user review")
                    case["coverage"] = check_positive_coverage(json.loads(timings_path.read_text()), log)
                    print("Exact ReadBuffer coverage: " + json.dumps(case["coverage"]), flush=True)
                elif not result.returncode or "error[E0999]: refinement type error" not in log:
                    raise RuntimeError("Expected semantic mutation rejection was not established: " + name)
            case["status"] = "production-checked" if name == "positive" else "rust-valid-refinement-rejection"
            (output / "result.json").write_text(json.dumps(report, indent=2) + "\n")
        report["status"] = "production-read-buffer-checked-five-mutations-rejected"
    except Exception as error:
        report["status"] = "failed-stop-for-user-review"
        report["reason"] = str(error)
        raise
    finally:
        (output / "result.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
