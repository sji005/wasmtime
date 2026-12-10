#!/usr/bin/env python3
"""Preserve the fd_read parent and allow only registered fd_write additions."""

import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def digest(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def main():
    manifest = json.loads((HERE / "sources.json").read_text())
    parent = manifest["parent"]
    subprocess.run(["git", "merge-base", "--is-ancestor", parent, "HEAD"],
                   cwd=ROOT, check=True)
    annotations = json.loads((HERE / "annotations.json").read_text())
    assert set(annotations) <= set(manifest["files"])
    # Use the inherited, frozen whitelist parser rather than accepting arbitrary
    # cfg_attr text. Its contents are checked before importing it.
    for path, expected in manifest["inherited_verification"].items():
        original = git("show", f"{parent}:{path}")
        assert digest(original) == expected, f"parent hash mismatch: {path}"
        assert digest((ROOT / path).read_bytes()) == expected, f"inherited tooling changed: {path}"
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "fd_read_source_guard", ROOT / "verification/flux/check_sources.py")
    inherited = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inherited)
    for path, expected in manifest["files"].items():
        original = git("show", f"{parent}:{path}").decode().replace("\r\n", "\n")
        assert digest(original.encode()) == expected, f"parent hash mismatch: {path}"
        annotated = original
        for addition in annotations.get(path, []):
            anchor, annotation = addition["anchor"], addition["annotation"]
            assert inherited.specification_only(annotation), "only Flux specification attributes allowed"
            count = addition.get("expected_count", 1)
            occurrence = addition.get("occurrence", 0)
            assert annotated.count(anchor) == count, f"ambiguous anchor: {path}"
            assert 0 <= occurrence < count
            at = -1
            for _ in range(occurrence + 1):
                at = annotated.index(anchor, at + 1)
            annotated = annotated[:at] + annotation + annotated[at:]
        if path == "crates/wiggle/src/lib.rs":
            assert digest(annotated.encode()) == (
                "be83764093bcbf6af95524866904da88f14742199900590e98cdd5d591a2e07d"
            ), "unexpected workaround baseline"
            before = (
                "    pub fn as_slice(&self, ptr: GuestPtr<[u8]>) -> Result<Option<&[u8]>, GuestError> {\n"
                "        let range = self.validate_range::<u8>(ptr.pointer.0, ptr.pointer.1)?;\n"
            )
            after = (
                "    pub fn as_slice(&self, ptr: GuestPtr<[u8]>) -> Result<Option<&[u8]>, GuestError> {\n"
                "        let (offset, len) = ptr.slice_parts();\n"
                "        let range = self.validate_range::<u8>(offset, len)?;\n"
            )
            helper_anchor = "impl GuestPtr<str> {\n"
            helper = (
                "impl GuestPtr<[u8]> {\n"
                "    /// Returns the byte offset and element count stored in this guest pointer.\n"
                "    #[cfg_attr(flux, flux::sig(fn(self: GuestPtr<[u8]>[@p]) -> (u32, u32)[p.pointer]))]\n"
                "    fn slice_parts(self) -> (u32, u32) {\n"
                "        self.pointer\n"
                "    }\n"
                "}\n\n"
            )
            assert annotated.count(before) == 1 and annotated.count(helper_anchor) == 1
            annotated = annotated.replace(before, after, 1).replace(
                helper_anchor, helper + helper_anchor, 1
            )
            assert digest(annotated.encode()) == (
                "aab6213ea6723aa2eb85395681d8fdcf8991650e5330a7434051fe108372235b"
            ), "unexpected workaround result"
        assert (ROOT / path).read_text() == annotated, f"unregistered production edit: {path}"
    changed = set(git("diff", "--name-only", parent, "--").decode().splitlines())
    changed.update(git("ls-files", "--others", "--exclude-standard").decode().splitlines())
    for path in changed:
        assert (path.startswith("verification/fd-write/") or path in annotations
                or path in (".github/workflows/flux-fd-write.yml", "AGENTS.md",
                            "crates/wasi/tests/fd_write_memory.rs")), f"out of scope: {path}"
    coverage = json.loads((HERE / "coverage.json").read_text())["edges"]
    assert len({row["id"] for row in coverage}) == len(coverage)
    for row in coverage:
        for field in ("id", "edge", "configuration", "source", "effect", "origin",
                      "offset_count", "original_check", "sink", "status", "trust"):
            assert field in row, f"missing {field}: {row}"
        assert row["source"] in manifest["files"]
        assert row["status"] in ("open", "excluded", "trusted-boundary")
    print(f"PASS: {len(manifest['files'])} frozen production inputs; "
          f"{len(manifest['inherited_verification'])} inherited verification files; "
          f"{len(coverage)} fd_write edges; "
          f"{sum(map(len, annotations.values())) + 1} new production attributes")


if __name__ == "__main__":
    main()
