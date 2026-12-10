#!/usr/bin/env python3
"""Apply the accepted immutable primitive to exact original data() text.

This is a file-relocated full-crate snapshot diagnostic, not an original
arrangement proof. No VM, allocation or local accessor contract is added.
"""

import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

from m1_immutable_probe import prepare
from m1_probe import FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m1-constructor-callers"


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("Compilation and verification run only on Linux Actions")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    if gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline":
        raise RuntimeError("Unchanged M0 must pass")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("A compatibility driver is not permitted")
    accepted_path = ROOT / "artifacts/fd-write/immutable-slice-spec/result.json"
    accepted = json.loads(accepted_path.read_text())
    if accepted["status"] != "isolated-constructor-controls-passed":
        raise RuntimeError("All isolated constructor controls, including borrowed reconstruction, must pass first")
    if accepted["spec_source_sha256"] != sha((HERE / "immutable_slice_specs.rs").read_bytes()):
        raise RuntimeError("Accepted specification source changed")
    artifacts = accepted["spec_artifacts"]
    for artifact in artifacts.values():
        if hashlib.sha256(Path(artifact["path"]).read_bytes()).hexdigest() != artifact["sha256"]:
            raise RuntimeError("Accepted primitive artifact changed")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    files, provenance = prepare(OUTPUT / "wasmtime")
    wrapper = OUTPUT / "rustc-wrapper"
    # Only the selected Wasmtime Flux invocation receives the accepted spec;
    # dependencies and ordinary Rust compilation keep the original arguments.
    wrapper.write_text("""#!/usr/bin/env python3
import json
import os
import sys
sys.path.insert(0, HERE)
from m1_probe import wrap
args = sys.argv[1:]
if (os.environ['FD_WRITE_M1_MODE'] == 'flux' and '--crate-name' in args
        and args[args.index('--crate-name') + 1] == 'wasmtime'):
    artifacts = json.loads(os.environ['FD_WRITE_IMMUTABLE_ARTIFACTS'])
    for kind in ('rlib', 'rmeta'):
        args += ['--extern', 'force:fd_write_immutable_primitive=' + artifacts[kind]['path']]
    from pathlib import Path
    args += ['-L', 'dependency=' + str(Path(artifacts['rmeta']['path']).parent)]
sys.exit(wrap(args))
""".replace("HERE", repr(str(HERE))))
    wrapper.chmod(0o755)
    report = {
        "claim": "Exact original immutable accessor text under accepted primitive; snapshot diagnostic only",
        "source_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "acceptance_report_sha256": sha(accepted_path.read_bytes()),
        "spec_source_sha256": accepted["spec_source_sha256"], "spec_artifacts": artifacts,
        "new_trusted_specifications": ["core::slice::from_raw_parts"],
        "snapshot": provenance, "flags": FLAGS, "cases": [], "status": "running",
        "expected_selected": ["MemoryRanges::data"],
        "excluded": ["all other local bodies", "VM lookup, raw base and extent forwarding",
                     "provenance/initialization/lifetime permissions", "full M1/generated accesses"],
        "production_runtime_changes": [],
    }
    save(OUTPUT / "result.json", report)
    output = OUTPUT / "data-with-accepted-constructor"
    output.mkdir(exist_ok=True)
    selector = "glob:" + str(files["data"]).lstrip("/")
    base_env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0",
                    CARGO_TERM_COLOR="never", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
                    FD_WRITE_M1_CRATE="wasmtime", FD_WRITE_M1_SNAPSHOT=str(OUTPUT / "wasmtime"),
                    FD_WRITE_M1_CASE_OUTPUT=str(output), FD_WRITE_M1_SELECTORS=json.dumps([selector]),
                    FD_WRITE_M1_COMPILER_CWD="/", FD_WRITE_IMMUTABLE_ARTIFACTS=json.dumps(artifacts))
    command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wasmtime",
               "--no-default-features", "--features", "runtime,component-model,async", "--lib", "--",
               "--cfg", "fd_write_m1_witness"]
    case = {"name": "data-with-accepted-constructor", "selector": selector, "runs": []}
    report["cases"].append(case)
    for mode in ("ordinary", "flux"):
        current = command + ["--cfg", "fd_write_m1_constructor_" + mode]
        code, log = run(current, dict(base_env, FD_WRITE_M1_MODE=mode), output, mode)
        case["runs"].append({"mode": mode, "command": current, "exit_code": code})
        if mode == "ordinary":
            if code:
                report["status"] = "ordinary-compilation-failed"
                save(OUTPUT / "result.json", report)
                raise RuntimeError("Original-text snapshot did not compile")
        else:
            case["status"] = classify(code, log, 1)
            case["summaries"] = SUMMARY.findall(log)
            if (case["status"] == "open-refinement-obligation" and
                    "a precondition cannot be proved" in log and
                    "slice::from_raw_parts(definition.base.as_ptr(), definition.current_length())" in log):
                report["status"] = "open-original-constructor-caller-premises"
                report["mutations"] = "not attempted: original caller positive did not pass"
                report["meaning"] = "Accepted exact-length primitive exposes unproved original VM pointer/extent call premises; no unsafe finding or caller proof"
            else:
                report["status"] = "stopped-on-" + case["status"]
            save(OUTPUT / "result.json", report)
            print(json.dumps({"status": report["status"], "case": case["status"]}), flush=True)
            # Preserve an expected open proof obligation as a failed proof job.
            return 1
        save(OUTPUT / "result.json", report)


if __name__ == "__main__":
    sys.exit(main())
