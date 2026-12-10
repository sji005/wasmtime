#!/usr/bin/env python3
"""Preserve the fd_read parent and allow only registered fd_write additions."""

import hashlib
import difflib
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
    workaround = json.loads((HERE / "M1_PRODUCTION_WORKAROUND.json").read_text())
    assert workaround["production_file"] == "crates/wiggle/src/lib.rs"
    patch = (HERE / "M1_PRODUCTION_WORKAROUND.patch").read_text()
    assert digest(patch.encode()) == workaround["patch_sha256"], "approved patch changed"

    def insert_annotations(text, path, phase):
        for addition in annotations.get(path, []):
            assert addition.get("phase", "baseline") in ("baseline", "after-workaround")
            if addition.get("phase", "baseline") != phase:
                continue
            anchor, annotation = addition["anchor"], addition["annotation"]
            assert inherited.specification_only(annotation), "only Flux specification attributes allowed"
            count = addition.get("expected_count", 1)
            occurrence = addition.get("occurrence", 0)
            assert text.count(anchor) == count, f"ambiguous anchor: {path}"
            assert 0 <= occurrence < count
            at = -1
            for _ in range(occurrence + 1):
                at = text.index(anchor, at + 1)
            text = text[:at] + annotation + text[at:]
        return text

    for path, expected in manifest["files"].items():
        original = git("show", f"{parent}:{path}").decode().replace("\r\n", "\n")
        assert digest(original.encode()) == expected, f"parent hash mismatch: {path}"
        annotated = insert_annotations(original, path, "baseline")
        if path == workaround["production_file"]:
            assert digest(annotated.encode()) == workaround["baseline_sha256"]
            before = annotated
            for operation in workaround["operations"]:
                old, new = operation["before"], operation["after"]
                assert annotated.count(old) == operation["expected_count"]
                occurrence = operation["occurrence"]
                assert 0 <= occurrence < operation["expected_count"]
                at = -1
                for _ in range(occurrence + 1):
                    at = annotated.index(old, at + 1)
                annotated = annotated[:at] + new + annotated[at + len(old):]
            assert digest(annotated.encode()) == workaround["proposed_runtime_only_sha256"]
            actual_patch = "".join(difflib.unified_diff(
                before.splitlines(keepends=True), annotated.splitlines(keepends=True),
                fromfile="a/" + path, tofile="b/" + path))
            assert actual_patch == patch, "runtime edit differs from approved patch"
        annotated = insert_annotations(annotated, path, "after-workaround")
        if path == workaround["production_file"]:
            assert digest(annotated.encode()) == workaround["applied_annotated_sha256"]
        assert (ROOT / path).read_text() == annotated, f"unregistered production edit: {path}"
    changed = set(git("diff", "--name-only", parent, "--").decode().splitlines())
    changed.update(git("ls-files", "--others", "--exclude-standard").decode().splitlines())
    for path in changed:
        assert (path.startswith("verification/fd-write/") or path in annotations
                or path in (".github/workflows/flux-fd-write.yml",
                            "crates/wasi/tests/fd_write_memory.rs",
                            "AGENTS.md")), f"out of scope: {path}"
    coverage = json.loads((HERE / "coverage.json").read_text())["edges"]
    assert len({row["id"] for row in coverage}) == len(coverage)
    for row in coverage:
        for field in ("id", "edge", "configuration", "source", "effect", "origin",
                      "offset_count", "original_check", "sink", "status", "trust"):
            assert field in row, f"missing {field}: {row}"
        assert row["source"] in manifest["files"]
        assert row["status"] in ("open", "excluded", "trusted-boundary")
    print(f"PASS: {len(manifest['files'])} frozen production baselines; 1 exact approved runtime patch; "
          f"{len(manifest['inherited_verification'])} inherited verification files; "
          f"{len(coverage)} fd_write edges; "
          f"{sum(map(len, annotations.values()))} new production attributes")


if __name__ == "__main__":
    main()
