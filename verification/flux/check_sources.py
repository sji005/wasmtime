#!/usr/bin/env python3
"""Check frozen fd_read dependencies against registered specifications and reviewed runtime changes.

Hashes use UTF-8 source with CRLF normalized to LF, matching Git blob contents.
This is a provenance/change guard, not a call-graph completeness proof.
"""

import hashlib
import json
import re
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def digest(data):
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def baseline_source(baseline, path, created=False):
    if created:
        assert not git('ls-tree', '--name-only', baseline, '--', path).strip(), 'registered new source already exists at baseline'
        return ''
    return git('show', f'{baseline}:{path}').decode().replace('\r\n', '\n')


def specification_only(annotation):
    text = annotation.strip()
    if text.startswith("#![cfg_attr(flux, flux::defs"):
        return text == "#![cfg_attr(flux, flux::defs {\n    fn fd_read_vm_allocation(epoch: int, instance: int, index: int) -> runtime::vm::VMMemoryDefinition;\n})]"
    if text.startswith("#[cfg_attr(flux, flux::defs"):
        return text == '#[cfg_attr(flux, flux::defs {\n    fn fd_read_vm_allocation(epoch: int, instance: int, index: int) -> runtime::vm::VMMemoryDefinition;\n})]'
    prefix = "#[cfg_attr(flux, flux::"
    if not text.startswith(prefix) or any(token in text for token in ('"', '//', '/*')):
        return False
    match = re.match(r"[a-z_]+", text[len(prefix):])
    kind = match.group() if match else None
    if kind not in ("sig", "refined_by", "field", "variant", "assoc", "invariant", "opaque", "trusted", "specs"):
        return False
    # Detached syntax attaches fields and method signatures to macro-generated
    # items. The Flux parser accepts declarations here, not Rust function
    # bodies. Method contracts remain proof obligations, never assumptions.
    if kind == "specs" and any(token in text for token in ("axiom", "trusted", "ignore", "defs")):
        return False
    if kind in ("opaque", "trusted") and text != prefix + kind + ")]":
        return False
    stack = []
    pairs = {')': '(', ']': '[', '}': '{'}
    for index, char in enumerate(text[1:], 1):
        if char in "([{":
            stack.append(char)
        elif char in ")]}":
            if not stack or stack.pop() != pairs[char]:
                return False
            if not stack and index != len(text) - 1:
                return False
    return not stack


def main():
    manifest = json.loads((HERE / "sources.json").read_text())
    baseline = manifest["baseline"]
    annotations = json.loads((HERE / "annotations.json").read_text())
    runtime_changes = json.loads((HERE / "runtime_changes.json").read_text())["changes"]
    created = manifest.get('created_files', [])
    assert len(created) == len(set(created)) and set(created) <= set(manifest['files']), 'invalid new-source registry'
    assert all(any(c['source'] == path for c in runtime_changes) for path in created), 'new source requires an exact runtime creation record'
    assert len({c["source"] for c in runtime_changes}) == len(runtime_changes), "duplicate runtime change source"
    assert all(c["source"] in manifest["files"] for c in runtime_changes), "runtime change outside frozen dependencies"
    boundary = json.loads((HERE / "vm_allocation_contract.json").read_text())
    actual_trusted = sorted((path, a["anchor"]) for path, additions in annotations.items()
                            for a in additions if a["annotation"].strip() == "#[cfg_attr(flux, flux::trusted)]")
    assert actual_trusted == sorted((a["source"], a["anchor"]) for a in boundary["trusted_observations"]), "unregistered trusted production observation"
    assert set(annotations) <= set(manifest["files"]), "annotation outside frozen dependencies"
    assert baseline == json.loads((HERE / "pins.json").read_text())["baseline"], "baseline pin drift"
    subprocess.run(["git", "merge-base", "--is-ancestor", baseline, "HEAD"], cwd=ROOT, check=True)
    for path, expected in manifest["files"].items():
        original = baseline_source(baseline, path, path in created)
        assert digest(original.encode()) == expected, f"baseline hash mismatch: {path}"
        annotated = original
        for change in runtime_changes:
            if change["source"] != path:
                continue
            assert digest((ROOT / change["review_patch"]).read_bytes()) == change["review_patch_sha256"], "reviewed patch changed"
            for replacement in change["replacements"]:
                before, after = replacement["before"], replacement["after"]
                assert annotated.count(before) == 1, "ambiguous approved runtime edit"
                annotated = annotated.replace(before, after)
            annotated += change["append"]
            assert digest(annotated.encode()) == change["runtime_source_sha256_lf"], "approved runtime body drift"
        for addition in annotations.get(path, []):
            anchor, annotation = addition["anchor"], addition["annotation"]
            assert specification_only(annotation), "only a single whitelisted Flux specification attribute is allowed"
            expected_count = addition.get("expected_count", 1)
            occurrence = addition.get("occurrence", 0)
            assert annotated.count(anchor) == expected_count, f"ambiguous specification site: {path}"
            assert 0 <= occurrence < expected_count, "invalid specification occurrence"
            at = -1
            for _ in range(occurrence + 1):
                at = annotated.index(anchor, at + 1)
            annotated = annotated[:at] + annotation + annotated[at:]
        assert (ROOT / path).read_text(encoding="utf-8") == annotated, f"unregistered production change: {path}"
    paths = set(git("diff", "--name-only", baseline, "--").decode().splitlines())
    paths.update(git("ls-files", "--others", "--exclude-standard").decode().splitlines())
    for path in paths:
        assert (path.startswith("verification/flux/") or path in annotations or path in (
            ".github/workflows/flux-fd-read.yml",
            ".github/workflows/flux-sequential.yml",
            "crates/wiggle/tests/fd_read_memory.rs",
            "crates/wasi/tests/fd_read_memory.rs",
        )), f"unregistered production change: {path}"
    coverage = json.loads((HERE / "coverage.json").read_text())
    ids = set()
    for row in coverage["edges"]:
        for field in ("id", "edge", "configuration", "source", "effect", "origin", "offset_count", "original_check", "sink", "status", "trust"):
            assert field in row, f"missing {field}: {row}"
        assert row["id"] not in ids, f"duplicate edge: {row['id']}"
        ids.add(row["id"])
        assert row["source"] in manifest["files"], f"unfrozen edge source: {row['source']}"
        assert row["status"] in ("open", "excluded", "trusted-boundary"), "M0 has no checked production bodies"
    print(f"PASS: {len(manifest['files'])} frozen inputs; {len(ids)} recorded fd_read edges; {sum(map(len, annotations.values()))} registered Flux specification attributes; {len(runtime_changes)} approved runtime refactor(s)")


if __name__ == "__main__":
    main()
