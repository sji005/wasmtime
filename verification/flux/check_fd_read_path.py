"""Production-path diagnostics with actual Flux dependency metadata; no theorem by default."""

import argparse
from collections import Counter
import hashlib
import inspect
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

from baseline_checker import verify
from probe_original import HERE, ROOT, TARGET


def check_iovec_reader_coverage(timings, log):
    expected=Counter({'<p1::types::Iovec as wiggle::GuestType>::'+name:1
                      for name in ('read','guest_size','guest_align')})
    methods=Counter(); statics=Counter()
    for entry in timings['functions']:
        path=entry['def_path']
        if re.search(r'::__CALLSITE(?:::META)?$',path): statics[path]+=1
        else: methods[path]+=1
    if methods!=expected: raise RuntimeError('Exact generated Iovec coverage mismatch: '+repr(dict(methods)))
    plain=re.sub(r'\x1b\[[0-9;]*m','',log)
    summaries=re.findall(r'^summary\. (\d+) functions processed: (\d+) checked; (\d+) trusted; (\d+) ignored\.',plain,re.M)
    # Cargo logs also contain dependency summaries; the root summary is last.
    if not summaries: raise RuntimeError('Missing root coverage summary')
    processed,checked,trusted,ignored=map(int,summaries[-1])
    if ignored or processed-trusted!=3 or checked!=len(timings['functions']):
        raise RuntimeError('Generated reader summary disagrees with exact timing identities')
    return {'methods':dict(methods),'tracing_static_entries':sum(statics.values()),
            'processed_functions':processed,'unverified_functions':trusted,'ignored_functions':ignored}


def wrap(arguments):
    compiler, *args = arguments
    crate = args[args.index('--crate-name') + 1] if '--crate-name' in args else ''
    if crate == 'wasmtime_wasi':
        identity = verify()
        primitive = json.loads(Path(os.environ['FD_READ_PRIMITIVE_MANIFEST']).read_text())
        for path in (Path(identity['sysroot']), Path(primitive['artifacts']['rmeta']).parent):
            args.extend(['-L', 'dependency=' + str(path)])
        from probe_original import wrap as wasi_wrap
        return wasi_wrap([compiler, *args])
    if crate in ('wasmtime_environ', 'wasmtime', 'wiggle'):
        # Dependency contracts must come from the same actual feature configuration.
        # Exclusion from body checking is recorded explicitly; it is not proof.
        os.environ['FD_READ_PROBE_MODE'] = 'flux'
        os.environ['FD_READ_VM_MODE'] = 'flux'
        os.environ['FD_READ_PROBE_SELECTOR'] = os.environ['FD_READ_WIGGLE_SELECTORS']
    from check_vm_allocation import wrap as dependency_wrap
    return dependency_wrap([compiler, *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--selector')
    parser.add_argument('--case', choices=('selector','iovec-reader','worker'), default='selector')
    parser.add_argument('--output', type=Path, default=ROOT / 'artifacts/fd-read/path-current')
    args = parser.parse_args()
    if args.selector is None:
        if args.case=='iovec-reader':
            args.selector='\n'.join('def:<p1::types::Iovec as wiggle::GuestType>::'+name
                                    for name in ('read','guest_size','guest_align'))
        elif args.case=='worker':
            args.selector='def:read_fd_buffer\ndef:read_at_cursor_unspecified'
        else:
            args.selector='\n'.join(('def:p1::WasiP1Ctx::first_non_empty_iovec_parts',
                                     'def:p1::WasiP1Ctx::consume_fuel','def:p1::ReadBuffer::new'))
    identity = verify()
    from primitive_provenance import primitive_context
    primitives = primitive_context(identity)
    from check_sources import main as check_source_scope
    check_source_scope()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    dependency_selector = '\n'.join('def:' + name for name in (
        'is_shared_memory', '::new', '::iter', '::from_parts',
        '::store', '::restore', '::as_array', '::as_ptr',
        '::offset_base', '::len', '::offset', '::cast', '::add',
        'Pointee', 'DefaultStorage', 'Sealed',
        "GuestMemory::<'a>::read",
        'guest_type::GuestType::',
        '<GuestPtr<T> as guest_type::GuestType>::read',
        '<u32 as guest_type::GuestType>::read',
        '<u32 as guest_type::GuestType>::guest_size',
        '<u32 as guest_type::GuestType>::guest_align',
        '<u8 as guest_type::GuestType>::guest_size',
        'read_unshared_bytes',
        'write_unshared_bytes', 'copy_from_bytes_at', 'as_slice_mut_at', 'validate_range',
        "GuestMemory::<'a>::write",
        '<u32 as guest_type::GuestType>::write',
    ))
    wrapper = ROOT / 'artifacts/fd-read/path-rustc-wrapper'
    wrapper.write_text('#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, ' + repr(str(HERE))
                       + ')\nfrom check_fd_read_path import wrap\nsys.exit(wrap(sys.argv[1:]))\n')
    wrapper.chmod(0o755)
    from check_vm_allocation import selectors
    vm_selection = (selectors() + "\ndef:runtime::memory::MemoryRanges::<'a>::data_ptr"
                    + '\nglob:crates/wasmtime/src/runtime/component/resource_table/definition.rs'
                    + '\ndef:runtime::component::resource_table::sealed')
    env = dict(os.environ, RUSTC_WORKSPACE_WRAPPER=str(wrapper), CARGO_INCREMENTAL='0',
               RUSTUP_TOOLCHAIN='nightly-2026-10-22', CARGO_TERM_COLOR='never',
               FD_READ_PROBE_CRATE='wasmtime_wasi', FD_READ_PROBE_SELECTOR=args.selector,
               FD_READ_PROBE_OUTPUT=str(output), FD_READ_PROBE_TIMINGS='1',
               FD_READ_VM_OUTPUT=str(output / 'dependencies'), FD_READ_VM_SELECTORS=vm_selection,
               FD_READ_WIGGLE_SELECTORS=dependency_selector)
    configuration = {
        'wiggle': dependency_selector, 'wasmtime': vm_selection,
        'wrapper': hashlib.sha256(inspect.getsource(wrap).encode()).hexdigest(),
        'dependency_wrapper': hashlib.sha256((HERE / 'check_vm_allocation.py').read_bytes()).hexdigest(),
        'primitives': primitives,
        'driver': identity['files_sha256']['flux-driver']}
    stamp = ROOT / 'artifacts/fd-read/path-dependency-configuration.json'
    previous = json.loads(stamp.read_text()) if stamp.exists() else {}
    if configuration != previous:
        # Cargo does not track our selector environment. Invalidate only build
        # artifacts when dependency selection changes, never reuse stale proof metadata.
        target = Path(env.get('CARGO_TARGET_DIR', str(ROOT / 'target'))).resolve()
        if not any(target.is_relative_to(base.resolve()) for base in (ROOT, ROOT.parent / '.tooling')):
            raise RuntimeError('Refusing to clean a target directory outside the build workspace')
        packages = ['wiggle'] if all(previous.get(key) == value for key, value in configuration.items()
                                     if key != 'wiggle') else ['wasmtime-environ', 'wasmtime', 'wiggle']
        command = ['cargo', 'clean', '--target-dir', str(target), '--target', TARGET]
        for package in packages:
            command += ['-p', package]
        print('Invalidating package build artifacts:', packages, 'under', str(target), flush=True)
        subprocess.run(command, cwd=ROOT, env=env, check=True, capture_output=True, text=True)
        # This is an invalidation receipt, never a proof receipt. A failed Cargo
        # compilation remains failed and will be rebuilt on the next attempt.
        stamp.write_text(json.dumps(configuration, indent=2) + '\n')
    report = {'claim': 'Actual selected production bodies; exact target contracts and coverage must be reviewed separately',
              'source_revision': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
              'working_tree': subprocess.check_output(['git', 'status', '--short'], cwd=ROOT, text=True),
              'production_sha256_lf': {path: hashlib.sha256((ROOT / path).read_text().encode()).hexdigest()
                                       for path in json.loads((HERE / 'sources.json').read_text())['files']},
              'compiler_identity': identity, 'selector': args.selector,
              'primitive_context': primitives,
              'wiggle_declaration_selector': dependency_selector,
              'unchecked': 'All unselected dependency bodies; accepted VM/OS/Rust assumptions remain unchanged',
              'runs': [], 'status': 'running'}
    try:
        for mode in ('ordinary', 'flux'):
            env['FD_READ_PROBE_MODE'] = mode
            invocation = output / ('ordinary-compiler-invocation.json' if mode == 'ordinary' else 'compiler-invocation.json')
            invocation.unlink(missing_ok=True)
            # A new root invocation is required even for the same selection.
            # Cargo does not track the output/selector environment variables.
            selection = hashlib.sha256(args.selector.encode()).hexdigest()[:12] + '_' + uuid.uuid4().hex[:12]
            command = ['cargo', 'rustc', '--locked', '--target', TARGET, '-p', 'wasmtime-wasi',
                       '--no-default-features', '--features', 'p1', '--lib', '--', '--cfg', 'fd_read_path_' + mode + '_' + selection]
            result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=1800)
            log = result.stdout + result.stderr
            (output / (mode + '.log')).write_text(log)
            if invocation.exists():
                stamp.write_text(json.dumps(configuration, indent=2) + '\n')
            report['runs'].append({'mode': mode, 'command': command, 'exit_code': result.returncode})
            lines = log.splitlines()
            for i, line in enumerate(lines):
                if line.startswith('error') and not line.startswith('error: could not compile'):
                    print('\n'.join(part for part in lines[i:i+15]
                                    if len(part) < 1000 and not part.startswith('  process')), flush=True)
                elif line.startswith('summary.'):
                    print(line, flush=True)
            print(mode, 'exit', result.returncode, flush=True)
            if result.returncode:
                report['status'] = mode + '-failed'
                return result.returncode
            if not invocation.is_file():
                raise RuntimeError('Selected compiler was not invoked; cached output is not proof')
        report['status'] = 'selected-bodies-checked-coverage-and-contract-scope-review-required'
        if args.case=='iovec-reader' and args.selector=='\n'.join('def:<p1::types::Iovec as wiggle::GuestType>::'+name for name in ('read','guest_size','guest_align')):
            timing_path=output/'flux-log/wasmtime_wasi-timings.json'
            report['exact_coverage']=check_iovec_reader_coverage(json.loads(timing_path.read_text()),log)
            report['status']='original-generated-iovec-reader-and-layout-checked-controls-pending'
        return 0
    finally:
        (output / 'result.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    sys.exit(main())
