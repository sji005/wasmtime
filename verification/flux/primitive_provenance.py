"""Identify the exact accepted external-spec sources and emitted artifacts."""

import hashlib
import json
import os
from pathlib import Path

from probe_original import HERE


def primitive_context(identity):
    manifest = json.loads(Path(os.environ['FD_READ_PRIMITIVE_MANIFEST']).read_text())
    if manifest['compiler_identity'] != identity:
        raise RuntimeError('Primitive package compiler identity drift')
    source_hashes = {}
    for name, key in (('file_read_specs.rs', 'source_sha256_lf'),
                      ('sequential_vec_specs.rs', 'vector_specs_sha256_lf')):
        digest = hashlib.sha256((HERE / name).read_text().encode()).hexdigest()
        if manifest.get(key) != digest:
            raise RuntimeError('Recompile stale primitive package: ' + name)
        source_hashes[name] = digest
    return {'sources_sha256_lf': source_hashes,
            'artifacts_sha256': {kind: hashlib.sha256(Path(path).read_bytes()).hexdigest()
                                 for kind, path in manifest['artifacts'].items()}}
