"""Production copy-back/u32 writes and Rust-valid spatial mutation controls."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from baseline_checker import verify
from probe_original import ROOT, HERE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--invocation', type=Path, default=ROOT / 'artifacts/fd-read/actual-worker-current/dependencies/wiggle/compiler-invocation.json')
    parser.add_argument('--output', type=Path, default=ROOT / 'artifacts/fd-read/integer-writes')
    args = parser.parse_args()
    identity = verify()
    source = (ROOT / 'crates/wiggle/src/lib.rs').read_text()
    output = args.output.resolve()
    if not output.is_relative_to((ROOT / 'artifacts/fd-read').resolve()):
        raise RuntimeError('Mutation output must stay inside proof artifacts')
    output.mkdir(parents=True, exist_ok=True)
    mutations = {
        'extra-written-byte': ('std::ptr::copy(bytes.as_ptr(), destination.as_mut_ptr(), count)',
                               'std::ptr::copy(bytes.as_ptr(), destination.as_mut_ptr(), count + 1)'),
        'source-starts-one-byte-late': ('std::ptr::copy(bytes.as_ptr(), destination.as_mut_ptr(), count)',
                                       'std::ptr::copy(bytes.as_ptr().add(1), destination.as_mut_ptr(), count)'),
        'destination-starts-one-byte-late': ('std::ptr::copy(bytes.as_ptr(), destination.as_mut_ptr(), count)',
                                            'std::ptr::copy(bytes.as_ptr(), destination.as_mut_ptr().add(1), count)'),
        'validated-empty-destination': ('.as_slice_mut_at(offset, len)?\n            .expect("unshared memory returns a mutable byte slice")',
                                         '.as_slice_mut_at(offset, 0)?\n            .expect("unshared memory returns a mutable byte slice")'),
    }
    cases = [('positive', source)]
    for name, (before, after) in mutations.items():
        if source.count(before) != 1:
            raise RuntimeError('Mutation anchor drift: ' + name)
        cases.append((name, source.replace(before, after)))
    includes = ('write_unshared_bytes', 'copy_from_bytes_at',
                '<u32 as guest_type::GuestType>::write', 'as_slice_mut_at',
                'validate_range', "GuestMemory::<'a>::write")
    expected = {"GuestMemory::<'a>::" + name for name in
                ('write_unshared_bytes', 'copy_from_bytes_at', 'as_slice_mut_at', 'validate_range', 'write')}
    expected.add('<u32 as guest_type::GuestType>::write')
    report = {'claim': 'Actual production copy-back and u32 write components; caller composition remains separate',
              'identity': identity, 'production_sha256_lf': hashlib.sha256(source.encode()).hexdigest(),
              'cases': [], 'status': 'running'}
    try:
        for name, text in cases:
            case_dir = output / name
            case_dir.mkdir(exist_ok=True)
            source_args = []
            if name != 'positive':
                snapshot = case_dir / 'wiggle'
                shutil.copytree(ROOT / 'crates/wiggle/src', snapshot / 'src', dirs_exist_ok=True)
                (snapshot / 'src/lib.rs').write_text(text)
                source_args = ['--source-copy', str(snapshot)]
            case = {'name': name, 'source_sha256_lf': hashlib.sha256(text.encode()).hexdigest(), 'runs': []}
            report['cases'].append(case)
            for mode in ('ordinary', 'flux'):
                command = ['python3', str(HERE / 'probe_invocation.py'), '--invocation', str(args.invocation),
                           '--output', str(case_dir / mode), *source_args]
                for include in includes:
                    command.extend(['--include', 'def:' + include])
                if mode == 'ordinary':
                    command.append('--ordinary')
                result = subprocess.run(command, cwd=ROOT, env=os.environ, capture_output=True, text=True, timeout=300)
                (case_dir / (mode + '-runner.log')).write_text(result.stdout + result.stderr)
                log = (case_dir / mode / 'flux.log').read_text()
                case['runs'].append({'mode': mode, 'exit_code': result.returncode})
                if mode == 'ordinary':
                    if result.returncode:
                        raise RuntimeError('Mutation not ordinary-Rust-valid: ' + name + '\n' + log[-3000:])
                elif name == 'positive':
                    if result.returncode:
                        raise RuntimeError('Production positive failed: ' + log[-3000:])
                    timings = json.loads((case_dir / mode / 'flux-log/wiggle-timings.json').read_text())
                    paths = [entry['def_path'] for entry in timings['functions']]
                    if len(paths) != len(expected) or set(paths) != expected:
                        raise RuntimeError('Exact integer write coverage drift: ' + repr(paths))
                    case['exact_coverage'] = paths
                elif not result.returncode or 'refinement type error' not in log or 'E0999' not in log:
                    raise RuntimeError('Expected spatial refinement rejection: ' + name + '\n' + log[-3000:])
            case['status'] = 'checked' if name == 'positive' else 'Rust-valid-refinement-rejected'
            print(name + ': ' + case['status'], flush=True)
        report['status'] = 'production-checked-four-spatial-mutations-rejected'
    finally:
        (output / 'result.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
