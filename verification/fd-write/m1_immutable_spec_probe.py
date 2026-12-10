#!/usr/bin/env python3
"""Diagnose original-text immutable accessors with the approved constructor spec."""

import json
import os
import platform
import subprocess

from m1_frontier import relocate
from m1_immutable_probe import prepare
from m1_probe import CRASH, FLAGS, HERE, ROOT, SUMMARY, TARGET, classify, run, save, sha

OUTPUT = ROOT / "artifacts/fd-write/m1-immutable-spec"
SPEC_RESULT = ROOT / "artifacts/fd-write/immutable-slice-spec/result.json"
NONNULL_RESULT = ROOT / "artifacts/fd-write/nonnull-primitive-spec/result.json"


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("The diagnostic requires the pinned x86-64 Linux runner")
    gate = json.loads((ROOT / "artifacts/fd-write/environment/environment.json").read_text())
    spec = json.loads(SPEC_RESULT.read_text())
    nonnull = json.loads(NONNULL_RESULT.read_text())
    required = {"borrowed-positive": "passed", "borrowed-wrong-length": "rejected-as-expected"}
    cases = {case["name"]: case.get("status") for case in spec["cases"]}
    if (gate["status"] != "passed" or gate["checker_variant"] != "unmodified pinned baseline"
            or spec["status"] != "diagnostic-controls-passed-M1-open"
            or nonnull["status"] != "diagnostic-controls-passed-M1-open"
            or any(cases.get(name) != status for name, status in required.items())):
        raise RuntimeError("M0 and all immutable constructor controls must pass first")
    if os.environ.get("FLUX_DRIVER") or os.environ.get("FLUX_COMPAT_RECEIPT"):
        raise RuntimeError("Compatibility drivers are not permitted")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    files, provenance = prepare(OUTPUT / "wasmtime")
    wrapper = OUTPUT / "rustc-wrapper"
    wrapper.write_text("#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, " + repr(str(HERE))
                       + ")\nfrom m1_probe import wrap\nsys.exit(wrap(sys.argv[1:]))\n")
    wrapper.chmod(0o755)
    report = {
        "claim": "Original-text snapshot diagnostics with a trusted constructor; M1 remains open",
        "source_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "flags": FLAGS,
        "snapshot": provenance,
        "constructor_spec_sha256": spec["spec_sha256"],
        "nonnull_spec_sha256": nonnull["spec_sha256"],
        "trust": "Approved immutable constructor; provenance, initialized values, lifetime, VM identity and excluded callees remain unproved",
        "status": "running",
        "cases": [],
    }

    def record():
        save(OUTPUT / "result.json", report)

    record()
    try:
        command = ["cargo", "rustc", "--locked", "--target", TARGET, "-p", "wasmtime",
                   "--no-default-features", "--features", "runtime,component-model,async",
                   "--lib", "--", "--cfg", "fd_write_m1_witness"]
        env = dict(os.environ, RUSTUP_TOOLCHAIN="nightly-2026-10-22", CARGO_INCREMENTAL="0",
                   CARGO_TERM_COLOR="never", RUSTC_WORKSPACE_WRAPPER=str(wrapper),
                   FD_WRITE_M1_CRATE="wasmtime", FD_WRITE_M1_SNAPSHOT=str(OUTPUT / "wasmtime"),
                   FD_WRITE_M1_IMMUTABLE_SPEC_MANIFEST=str(SPEC_RESULT))

        def attempt(name, selected, mutation=False):
            output = OUTPUT / name
            output.mkdir(exist_ok=True)
            selectors = ["glob:" + str(files[key].relative_to(ROOT)) for key in selected]
            case = {"name": name, "selectors": selectors, "expected_checked": len(selected),
                    "mutation": mutation, "runs": []}
            report["cases"].append(case)
            for mode in ("ordinary", "flux"):
                current_env = dict(env, FD_WRITE_M1_MODE=mode, FD_WRITE_M1_CASE_OUTPUT=str(output),
                                   FD_WRITE_M1_SELECTORS=json.dumps(selectors))
                current = command + ["--cfg", "fd_write_m1_spec_" + name.replace("-", "_") + "_" + mode]
                code, log = run(current, current_env, output, mode)
                case["runs"].append({"mode": mode, "command": current, "exit_code": code})
                record()
                if mode == "ordinary" and code:
                    raise RuntimeError(name + ": ordinary Rust failed")
                if mode == "flux":
                    case["status"] = classify(code, log, len(selected))
                    case["summaries"] = SUMMARY.findall(log)
                    record()
                    if CRASH.search(log) or case["status"] not in (
                        "positive-checked-mutations-required", "open-refinement-obligation"
                    ):
                        raise RuntimeError(name + ": unexpected checker result")
                    if mutation and (case["status"] != "open-refinement-obligation"
                                     or "a postcondition cannot be proved" not in log
                                     or "core::ptr::null_mut()" not in log):
                        raise RuntimeError(name + ": expected rejection of the null pointer")
            return case

        data = attempt("data", ["data"])
        if data["status"] == "positive-checked-mutations-required":
            attempt("combined", ["len", "data", "witness"])
        else:
            report["combined"] = "not attempted: data preconditions remain open"

        source = OUTPUT / "wasmtime/src/runtime/vm/provenance.rs"
        pointer_changes, nonnull_changes = {}, {}
        files["vm_as_ptr"] = relocate(
            source, "    pub fn as_ptr(&self) -> *mut T {",
            "\n    /// Similar to `{NonNull,core::ptr}::dangling()` but for `VmPtr`.",
            "fd_write_m1_vm_as_ptr.rs", "impl<T> VmPtr<T>", pointer_changes,
        )
        files["vm_as_non_null"] = relocate(
            source, "    pub fn as_non_null(&self) -> NonNull<T> {",
            "\n    /// Similar to `as_send_sync`, but returns a `*mut T`.",
            "fd_write_m1_vm_as_non_null.rs", "impl<T> VmPtr<T>", nonnull_changes,
        )
        pointer_file = files["vm_as_ptr"]
        text = pointer_file.read_text()
        anchor = "    pub fn as_ptr(&self) -> *mut T {"
        assert text.count(anchor) == 1
        text = text.replace(
            anchor,
            "    #[cfg_attr(flux, flux::sig(fn(&VmPtr<T>) -> *mut{p: p.addr > 0} T))]\n" + anchor,
            1,
        )
        pointer_file.write_text(text)
        report["pointer_snapshot"] = {
            "relocations": {"as_ptr": pointer_changes, "as_non_null": nonnull_changes},
            "annotation": "untrusted as_ptr nonnull result; original method body unchanged",
            "annotated_file_sha256": sha(pointer_file.read_bytes()),
            "limitation": "as_ptr alone and the data group exclude as_non_null; the separate chain checks it",
        }
        record()
        pointer = attempt("vm_as_ptr", ["vm_as_ptr"])
        if pointer["status"] == "positive-checked-mutations-required":
            before = "        self.as_non_null().as_ptr()"
            assert text.count(before) == 1
            pointer_file.write_text(text.replace(before, "        core::ptr::null_mut()", 1))
            try:
                attempt("vm-null-control", ["vm_as_ptr"], mutation=True)
            finally:
                pointer_file.write_text(text)
            attempt("vm_ptr_chain", ["vm_as_ptr", "vm_as_non_null"])
            attempt("data_with_vm_ptr", ["data", "vm_as_ptr"])
        else:
            report["pointer_controls"] = "not attempted: as_ptr positive did not pass"
        env["FD_WRITE_M1_NONNULL_SPEC_MANIFEST"] = str(NONNULL_RESULT)
        report["address_contract"] = (
            "The following cases also trust exposed-provenance address preservation; "
            "no allocation, capacity, provenance, lifetime or identity is assumed"
        )
        address_pointer = attempt("vm_as_ptr_with_address", ["vm_as_ptr"])
        if address_pointer["status"] == "positive-checked-mutations-required":
            before = "        self.as_non_null().as_ptr()"
            assert text.count(before) == 1
            pointer_file.write_text(text.replace(before, "        core::ptr::null_mut()", 1))
            try:
                attempt("vm-null-address-control", ["vm_as_ptr"], mutation=True)
            finally:
                pointer_file.write_text(text)
            attempt("vm_ptr_chain_with_address", ["vm_as_ptr", "vm_as_non_null"])
            attempt("data_with_address", ["data", "vm_as_ptr"])
        else:
            report["address_controls"] = "not attempted: as_ptr positive did not pass"
        report["status"] = "diagnostic-complete-M1-open"
        record()
    except Exception as error:
        report["status"] = "diagnostic-failed"
        report["reason"] = str(error)
        record()
        raise


if __name__ == "__main__":
    main()
