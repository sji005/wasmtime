"""Validate the isolated storage design and reject semantic mutations, not a production proof."""

import hashlib
import json
import os
from pathlib import Path
import subprocess

from baseline_checker import verify
from probe_original import ROOT, HERE, TARGET, FLAGS


def main():
    identity = verify()
    output = ROOT / 'artifacts/fd-read/pointer-storage-probe'
    output.mkdir(parents=True, exist_ok=True)
    source = (HERE / 'pointer_storage_v2_probe.rs').read_text()
    mutations = {
        'tuple-store-swapped': ('Parts { offset: pointer.0, len: pointer.1 }', 'Parts { offset: pointer.1, len: pointer.0 }'),
        'tuple-restore-swapped': ('(storage.offset, storage.len)', '(storage.len, storage.offset)'),
        'wrong-array-length': ('pub fn len(&self) -> u32 { self.pointer.len }', 'pub fn len(&self) -> u32 { self.pointer.offset }'),
        'wrong-array-base': ('from_parts(self.offset(), len)', 'from_parts(0, len)'),
        'swapped-named-parts': ('pointer: Parts { offset, len }, marker: PhantomData', 'pointer: Parts { offset: len, len: offset }, marker: PhantomData'),
    }
    cases = [('positive', source)]
    for name, (before, after) in mutations.items():
        assert source.count(before) == 1, name
        cases.append((name, source.replace(before, after)))
    env = dict(os.environ, RUSTUP_TOOLCHAIN='nightly-2026-10-22')
    report = {'claim': 'Isolated design and compatibility controls only; no production GuestPtr proof',
              'identity': identity, 'cases': [], 'status': 'running'}
    try:
        for name, text in cases:
            path = output / (name.replace('-', '_') + '.rs')
            path.write_text(text)
            case = {'name': name, 'source_sha256_lf': hashlib.sha256(text.encode()).hexdigest(), 'runs': []}
            report['cases'].append(case)
            for tool in ('rustc', 'flux'):
                command = [tool, '--edition=2024', '--crate-type=lib', '--emit=metadata', '--target', TARGET,
                           '--out-dir', str(output), str(path)]
                if tool == 'flux':
                    command += ['--cfg', 'flux', *FLAGS]
                result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
                log = result.stdout + result.stderr
                (output / (name + '-' + tool + '.log')).write_text(log)
                case['runs'].append({'tool': tool, 'command': command, 'exit_code': result.returncode})
                if tool == 'rustc' and result.returncode:
                    raise RuntimeError('Not ordinary Rust-valid: ' + name)
                if tool == 'flux':
                    if name == 'positive':
                        if result.returncode or '0 trusted; 0 ignored.' not in log:
                            raise RuntimeError('Positive prototype failed: ' + log[-3000:])
                    elif not result.returncode or 'error[E0999]: refinement type error' not in log:
                        raise RuntimeError('Mutation not refinement-rejected: ' + name)
            print(name + ': accepted' if name == 'positive' else name + ': Rust-valid refinement rejection', flush=True)
        report['status'] = 'isolated-design-checked-five-mutations-rejected'
        return 0
    finally:
        (output / 'result.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    raise SystemExit(main())
