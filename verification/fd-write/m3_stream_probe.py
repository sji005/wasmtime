#!/usr/bin/env python3
"""Check the original stdout/stderr chunking body in a full WASI snapshot."""

import json
import os
from pathlib import Path
import platform
import shutil
import subprocess

from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m3-stream"


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unmodified M0 must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Compatibility drivers are not permitted")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    snapshot = OUTPUT / "wasi"
    shutil.copytree(ROOT / "crates/wasi", snapshot, dirs_exist_ok=True)
    source = snapshot / "src/p1.rs"
    original = source.read_text()
    start_anchor = "    async fn write(\n"
    end_anchor = "\n    }\n}\n\n#[derive(Debug)]"
    assert original.count(start_anchor) == 1
    start = original.index(start_anchor)
    end = original.index(end_anchor, start) + len("\n    }\n")
    method = original[start:end]
    included = source.with_name("fd_write_m3_stream.rs")
    text = "impl BlockingMode {\n" + method + "\n}\n"
    included.write_text(text)
    source.write_text(original[:start] + original[end:] + '\ninclude!("fd_write_m3_stream.rs");\n')
    for path in (ROOT / "crates/wasi").rglob("*"):
        relative = path.relative_to(ROOT / "crates/wasi")
        if path.is_file() and relative.as_posix() != "src/p1.rs":
            assert (snapshot / relative).read_bytes() == path.read_bytes()

    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    compiler_cwd = Path("/")
    report = {
        "claim": "Original-text stream chunking diagnostic only; no M3 or fd_write theorem",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "checker": "unmodified pinned Flux", "flags": FLAGS,
        "original_source_sha256": sha(original.encode()),
        "original_method_sha256": sha(method.encode()),
        "snapshot_source_sha256": sha(source.read_bytes()),
        "included_source_sha256": sha(included.read_bytes()),
        "selected_body": "BlockingMode::write", "expected_checked": 1,
        "compiler_working_directory": str(compiler_cwd),
        "selection": "stock relative file glob; excluded bodies remain unproved",
        "features": ["--no-default-features", "--features", "p1"],
        "production_runtime_changes": [], "new_trusted_specifications": [],
        "limitations": "Default contract only; no guest source bounds, stream effects, "
                       "allocation, liveness or complete hostcall proof",
        "status": "running", "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    record()
    command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wasmtime-wasi",
               *report["features"], "--lib", "--"]
    base_env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0",
                    CARGO_TERM_COLOR="never", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
                    FD_WRITE_M1_CRATE="wasmtime_wasi", FD_WRITE_M1_SNAPSHOT=str(snapshot),
                    FD_WRITE_M1_COMPILER_CWD=str(compiler_cwd),
                    FD_WRITE_M1_SELECTORS=json.dumps(["glob:" + str(included.relative_to(compiler_cwd))]))

    def attempt(name, expected=1):
        output = OUTPUT / name
        output.mkdir(exist_ok=True)
        case = {"name": name, "source_sha256": sha(included.read_bytes()),
                "expected_checked": expected, "runs": []}
        report["cases"].append(case)
        for mode in ("ordinary", "flux"):
            env = dict(base_env, FD_WRITE_M1_MODE=mode, FD_WRITE_M1_CASE_OUTPUT=str(output))
            current = command + ["--cfg", "fd_write_m3_stream_" + name.replace("-", "_") + "_" + mode]
            code, log = run(current, env, output, mode)
            case["runs"].append({"mode": mode, "command": current, "exit_code": code})
            record()
            if mode == "ordinary" and code:
                raise RuntimeError(name + ": ordinary Rust compilation failed")
            if mode == "flux":
                case["status"] = classify(code, log, expected)
                case["summaries"] = SUMMARY.findall(log)
                print(name + ": " + case["status"], flush=True)
                print("\n".join(line for line in log.splitlines()
                                if line.lstrip().startswith(("error", "summary."))), flush=True)
                record()
                if CRASH.search(log):
                    raise RuntimeError(name + ": Flux crashed")
                if case["status"] not in ("positive-checked-mutations-required",
                                          "open-refinement-obligation"):
                    raise RuntimeError(name + ": unexpected checker result")
        return case, log

    try:
        positive, _ = attempt("positive")
        if positive["status"] == "positive-checked-mutations-required":
            before = "let len = bytes.len().min(4096);"
            assert text.count(before) == 1
            included.write_text(text.replace(before, "let len = usize::MAX;", 1))
            try:
                negative, log = attempt("oversized-split")
            finally:
                included.write_text(text)
            if (negative["status"] != "open-refinement-obligation"
                    or "error[E0999]" not in log or "bytes.split_at(len)" not in log):
                raise RuntimeError("Oversized split was not rejected at the original split")
            report["status"] = "chunk-split-checked-M3-open"

            assertion = "            fd_write_m3_assert(len <= 4096);\n"
            helper = ("\n#[cfg_attr(flux, flux::sig(fn(bool[true])))]\n"
                      "fn fd_write_m3_assert(_: bool) {}\n")
            anchor = "            let (chunk, rest) = bytes.split_at(len);\n"
            assert text.count(anchor) == 1
            instrumented = text.replace(anchor, assertion + anchor, 1) + helper
            included.write_text(instrumented)
            try:
                bounded, _ = attempt("bounded-chunk-instrumented", expected=2)
                if bounded["status"] == "positive-checked-mutations-required":
                    included.write_text(instrumented.replace(before, "let len = bytes.len();", 1))
                    wrong, log = attempt("unbounded-chunk-instrumented", expected=2)
                    if (wrong["status"] != "open-refinement-obligation"
                            or "a precondition cannot be proved" not in log
                            or "fd_write_m3_assert(len <= 4096)" not in log):
                        raise RuntimeError("Unbounded chunk was not rejected at the assertion")
                    report["instrumented"] = "4096-byte bound checked; original body remains distinct"
                else:
                    report["instrumented"] = "4096-byte assertion remains open"
                output_assertion = "            fd_write_m3_assert(chunk.len() <= 4096);\n"
                output_instrumented = text.replace(anchor, anchor + output_assertion, 1) + helper
                included.write_text(output_instrumented)
                output_bound, _ = attempt("bounded-split-output", expected=2)
                if output_bound["status"] == "positive-checked-mutations-required":
                    included.write_text(output_instrumented.replace(before, "let len = bytes.len();", 1))
                    wrong, log = attempt("unbounded-split-output", expected=2)
                    if (wrong["status"] != "open-refinement-obligation"
                            or "a precondition cannot be proved" not in log
                            or "fd_write_m3_assert(chunk.len() <= 4096)" not in log):
                        raise RuntimeError("Unbounded output was not rejected at the assertion")
                    report["split_output"] = "4096-byte slice bound checked; original body remains distinct"
                else:
                    report["split_output"] = "4096-byte slice bound remains open"
                progress = "            fd_write_m3_assert(rest.len() < bytes.len());\n"
                progress_instrumented = text.replace(anchor, anchor + progress, 1) + helper
                included.write_text(progress_instrumented)
                decreasing, _ = attempt("decreasing-remainder", expected=2)
                if decreasing["status"] == "positive-checked-mutations-required":
                    included.write_text(progress_instrumented.replace(before, "let len = 0;", 1))
                    wrong, log = attempt("zero-progress", expected=2)
                    if (wrong["status"] != "open-refinement-obligation"
                            or "a precondition cannot be proved" not in log
                            or "fd_write_m3_assert(rest.len() < bytes.len())" not in log):
                        raise RuntimeError("Zero progress was not rejected at the assertion")
                    report["progress"] = "remainder decreases on each entered iteration; liveness remains open"
                else:
                    report["progress"] = "strict decrease remains open"
                partition = (
                    "            fd_write_m3_assert(chunk.len() == bytes.len() - rest.len());\n"
                )
                partition_instrumented = text.replace(anchor, anchor + partition, 1) + helper
                included.write_text(partition_instrumented)
                partitioned, _ = attempt("partition-lengths", expected=2)
                if partitioned["status"] == "positive-checked-mutations-required":
                    included.write_text(partition_instrumented.replace(
                        anchor, "            let (chunk, rest) = (bytes, bytes);\n", 1
                    ))
                    wrong, log = attempt("duplicate-partition", expected=2)
                    if (wrong["status"] != "open-refinement-obligation"
                            or "a precondition cannot be proved" not in log
                            or "fd_write_m3_assert(chunk.len() == bytes.len() - rest.len())" not in log):
                        raise RuntimeError("Duplicated partition was not rejected at the assertion")
                    report["partition"] = (
                        "split lengths partition the input; contiguity and copy effects remain open"
                    )
                else:
                    report["partition"] = "split-length partition remains open"
                copy = "Vec::from(chunk)"
                assert text.count(copy) == 1
                copy_expr = ("{ let owned = Vec::from(chunk); "
                             "fd_write_m3_assert(owned.len() == chunk.len()); owned }")
                copy_instrumented = text.replace(copy, copy_expr, 1) + helper
                included.write_text(copy_instrumented)
                copied, _ = attempt("owned-copy-length", expected=2)
                if copied["status"] == "positive-checked-mutations-required":
                    included.write_text(copy_instrumented.replace("Vec::from(chunk)",
                                                                 "Vec::from(&chunk[..0])", 1))
                    wrong, log = attempt("empty-owned-copy", expected=2)
                    if (wrong["status"] != "open-refinement-obligation"
                            or "a precondition cannot be proved" not in log
                            or "fd_write_m3_assert(owned.len() == chunk.len())" not in log):
                        raise RuntimeError("Empty owned copy was not rejected at the assertion")
                    report["copy_length"] = "owned copy length checked; copy effects remain open"
                else:
                    report["copy_length"] = "owned copy length remains open"
            finally:
                included.write_text(text)
        else:
            report["status"] = "open-stream-diagnostic"
            report["mutations"] = "not attempted: positive did not pass"
        record()
    except Exception as error:
        report["status"] = "diagnostic-failed"
        report["reason"] = str(error)
        record()
        raise


if __name__ == "__main__":
    main()
