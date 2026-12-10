#!/usr/bin/env python3
"""Check the approved production tuple accessor without modifying Flux.

The positive helper uses the actual production source arrangement. Mutations
use full-crate copies. The combined caller uses byte-identical method text
relocated solely for selection and is labeled as a snapshot diagnostic.
"""

import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

from m1_probe import FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m1-accessor"
HELPER = "    fn slice_parts(self) -> (u32, u32) {\n        self.pointer\n    }"


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("All compilation and verification runs on Actions Linux x86-64")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unchanged M0 must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Modified Flux is forbidden")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    production = ROOT / "crates/wiggle"
    source = production / "src/lib.rs"
    original = source.read_text()
    if original.count(HELPER) != 1:
        raise RuntimeError("Approved production accessor anchor changed")
    receipt = json.loads((HERE / "M1_PRODUCTION_WORKAROUND.json").read_text())
    if sha(source.read_bytes()) != receipt["applied_annotated_sha256"]:
        raise RuntimeError("Registered production source changed")
    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    report = {
        "claim": "Approved production accessor identity and limited exact-text caller diagnostic; full M1 open",
        "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "production_source_sha256": sha(source.read_bytes()), "approved_workaround": receipt,
        "checker": "unmodified pinned Flux", "flags": FLAGS,
        "new_trusted_specifications": [], "trusted_local_helpers": [],
        "features": ["--no-default-features", "--features", "wasmtime,wasmtime/runtime,wasmtime/std"],
        "cases": [], "status": "running",
        "limitations": "Excluded bodies are counted as trusted by Flux and are not proved. Helper identity alone gives no guest bounds, VM extent or generated access theorem. Combined caller is a file-relocated snapshot, not original source arrangement proof.",
    }

    def persist():
        save(OUTPUT / "result.json", report)

    persist()
    base_env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0",
                    CARGO_TERM_COLOR="never", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
                    FD_WRITE_M1_CRATE="wiggle", FD_WRITE_M1_COMPILER_CWD="/")
    command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wiggle",
               *report["features"], "--lib", "--"]

    def attempt(name, crate_source, selectors, expected, scope):
        output = OUTPUT / name
        output.mkdir(exist_ok=True)
        case = {"name": name, "scope": scope, "source_sha256": sha((crate_source / "src/lib.rs").read_bytes()),
                "selectors": selectors, "expected_checked": expected, "runs": []}
        report["cases"].append(case)
        persist()
        env = dict(base_env, FD_WRITE_M1_SNAPSHOT=str(crate_source),
                   FD_WRITE_M1_CASE_OUTPUT=str(output), FD_WRITE_M1_SELECTORS=json.dumps(selectors))
        for mode in ("ordinary", "flux"):
            current = command + ["--cfg", "fd_write_m1_accessor_" + name.replace("-", "_") + "_" + mode]
            code, log = run(current, dict(env, FD_WRITE_M1_MODE=mode), output, mode)
            case["runs"].append({"mode": mode, "command": current, "exit_code": code})
            if mode == "ordinary" and code:
                case["status"] = "ordinary-compilation-failed"
                persist()
                raise RuntimeError(name + ": ordinary Rust did not compile")
            if mode == "flux":
                case["status"] = classify(code, log, expected)
                case["summaries"] = SUMMARY.findall(log)
                persist()
                print(name + ": " + case["status"], flush=True)
                print("\n".join(line for line in log.splitlines() if line.lstrip().startswith(("error", "summary."))), flush=True)
                return case, code, log

    try:
        case, code, log = attempt("production-identity", production, ["def:slice_parts"], 1,
                                  "Actual approved production file; no copy or relocation")
        if case["status"] != "positive-checked-mutations-required":
            report["status"] = "stopped-unexpected-production-identity-failure"
            report["mutations"] = "not attempted: identity positive did not pass"
            report["next"] = "Show exact diagnostic and propose a behavior-preserving production workaround for user review; do not modify Flux, weaken contracts or expand trust"
            persist()
            return 1

        for name, body in (
            ("wrong-offset", "        let pair: (u32, u32) = self.pointer;\n        (0, pair.1)"),
            ("wrong-length", "        let pair: (u32, u32) = self.pointer;\n        (pair.0, 0)"),
        ):
            snapshot = OUTPUT / name / "wiggle"
            shutil.copytree(production, snapshot)
            mutant = snapshot / "src/lib.rs"
            mutant.write_text(original.replace(HELPER,
                "    fn slice_parts(self) -> (u32, u32) {\n" + body + "\n    }", 1))
            case, code, log = attempt(name, snapshot, ["def:slice_parts"], 1,
                                      "Full-crate temporary mutation; never executed")
            if (case["status"] != "open-refinement-obligation" or
                    "a postcondition cannot be proved" not in log):
                report["status"] = "stopped-unexpected-identity-control-result"
                report["next"] = "Show exact diagnostic and review a production remedy before continuing"
                persist()
                return 1
            case["accepted_negative"] = True
            persist()

        snapshot = OUTPUT / "caller" / "wiggle"
        shutil.copytree(production, snapshot)
        path = snapshot / "src/lib.rs"
        signature = "    pub fn as_slice(&self, ptr: GuestPtr<[u8]>) -> Result<Option<&[u8]>, GuestError> {"
        start = original.index(signature)
        # Retain the exact existing Flux annotation with the method.
        start = original.rfind("    #[cfg_attr(flux, flux::sig(", 0, start)
        end = original.index("\n    /// Same as [`GuestMemory::as_slice`] but for strings.", start)
        method = original[start:end]
        included = path.with_name("fd_write_m1_as_slice.rs")
        included.write_text("impl GuestMemory<'_> {\n" + method + "\n}\n")
        path.write_text(original[:start] + original[end:] + '\ninclude!("fd_write_m1_as_slice.rs");\n')
        report["caller_relocation"] = {
            "exact_method_sha256": sha(method.encode()), "method_text_unchanged": True,
            "included_source_sha256": sha(included.read_bytes()),
            "other_production_methods_unchanged": True,
        }
        selectors = ["def:slice_parts", "def:validate_range", "glob:" + str(included).lstrip("/")]
        case, code, log = attempt("caller", snapshot, selectors, 3,
                                  "Full-crate snapshot: exact as_slice text relocated only for selection; helper/range text unchanged")
        if (case["status"] == "open-refinement-obligation" and
                "memory.data()[range]" in log):
            report["status"] = "production-identity-controls-checked-caller-VM-obligation-open"
            report["mutations"] = "Caller mutations not attempted: combined positive did not pass"
        elif case["status"] == "positive-checked-mutations-required":
            report["status"] = "production-identity-controls-checked-caller-positive-needs-controls"
            report["limitations"] += " No caller mutation/composition theorem is claimed."
        else:
            report["status"] = "stopped-unexpected-caller-failure"
            report["next"] = "Show exact diagnostic and review a behavior-preserving production remedy before continuing"
        persist()
        return 1
    except Exception as error:
        report["status"] = "stopped-infrastructure-or-control-failure"
        report["reason"] = str(error)
        persist()
        raise


if __name__ == "__main__":
    sys.exit(main())
