#!/usr/bin/env python3
"""Check original range forwarding relative to the approved VM origin contract.

Dependency metadata is emitted by the same pinned Flux, with no dependency
body proof implied. The four named VM observations are explicitly trusted.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from probe_original import ROOT, HERE, TARGET, FLAGS

OUTPUT = ROOT / 'artifacts/fd-read/vm-allocation'


def selectors(snapshot=None):
    # Pinned Flux's position matcher queries synthetic opaque-lifetime HIR
    # nodes and crashes in Rust AST lowering. Name selectors avoid that path.
    return '\n'.join([
        'def:internal_data_size', 'def:into_range_mut',
        'def:MemoryRanges>::len', "def:MemoryRanges<'_>>::len", "def:MemoryRanges<'a>>::len",
        'def:MemoryRanges>::data_range_mut', "def:MemoryRanges<'_>>::data_range_mut", "def:MemoryRanges<'a>>::data_range_mut",
        'def:MemoryRanges::len', "def:MemoryRanges<'_>::len", "def:MemoryRanges<'a>::len", "def:MemoryRanges::<'_>::len", "def:MemoryRanges::<'a>::len",
        'def:MemoryRanges::data_range_mut', "def:MemoryRanges<'_>::data_range_mut", "def:MemoryRanges<'a>::data_range_mut", "def:MemoryRanges::<'_>::data_range_mut", "def:MemoryRanges::<'a>::data_range_mut",
        'def:runtime::memory::{impl#13}::len', 'def:runtime::memory::{impl#13}::data_range_mut',
    ])


def wrap(arguments):
    compiler, *args = arguments
    crate = args[args.index('--crate-name') + 1] if '--crate-name' in args else ''
    # Flux-emitted dependency metadata references the injected spec crates.
    # Ordinary downstream Rust invocations must be able to locate those same
    # libraries; they do not acquire any new contract by adding search paths.
    flux_sysroot = Path(os.environ.get('FLUX_SYSROOT', str(Path(os.environ.get('FLUX_HOME', str(Path.home()/'.flux')))/'sysroot')))
    primitive = json.loads(Path(os.environ['FD_READ_PRIMITIVE_MANIFEST']).read_text())
    search = sorted({flux_sysroot, Path(primitive['artifacts']['rmeta']).parent},key=str)
    for directory in search:
        args.extend(['-L','dependency='+str(directory)])
    if crate not in ('wasmtime_environ', 'wasmtime', 'wiggle'):
        return subprocess.run([compiler, *args], close_fds=False).returncode
    output = Path(os.environ['FD_READ_VM_OUTPUT']) / crate
    output.mkdir(parents=True, exist_ok=True)
    if crate == 'wasmtime' and 'FD_READ_VM_SOURCE' in os.environ:
        matches = [i for i, value in enumerate(args) if value.endswith('crates/wasmtime/src/lib.rs')]
        if len(matches) != 1:
            raise RuntimeError('Unexpected Wasmtime source-root invocation')
        args[matches[0]] = str(Path(os.environ['FD_READ_VM_SOURCE'])/'src/lib.rs')
    if crate == 'wiggle' and 'FD_READ_SOURCE_COPY' in os.environ:
        matches = [i for i,value in enumerate(args) if value.endswith('crates/wiggle/src/lib.rs')]
        if len(matches) != 1:
            raise RuntimeError('Unexpected Wiggle source-root invocation')
        args[matches[0]] = str(Path(os.environ['FD_READ_SOURCE_COPY'])/'src/lib.rs')
    if crate == 'wiggle' and os.environ.get('FD_READ_PROBE_MODE') == 'ordinary':
        command = [compiler,*args]
        (output/'ordinary-compiler-invocation.json').write_text(json.dumps(command,indent=2)+'\n')
        return subprocess.run(command,close_fds=False).returncode
    if crate == 'wasmtime' and os.environ.get('FD_READ_VM_MODE') == 'ordinary':
        command = [compiler, *args]
        (output/'ordinary-compiler-invocation.json').write_text(json.dumps(command,indent=2)+'\n')
        return subprocess.run(command,close_fds=False).returncode
    included = {'wasmtime_environ': 'def:types::DefinedMemoryIndex\ndef:DefinedMemoryIndex>::from_u32',
                'wasmtime': os.environ['FD_READ_VM_SELECTORS'],
                'wiggle': os.environ.get('FD_READ_PROBE_SELECTOR','def:validate_range')}[crate]
    from baseline_checker import verify as verify_baseline
    verify_baseline()
    command = ['flux', *args, *FLAGS, '-Ffull-compilation=on',
               *(f'-Finclude={s}' for s in included.splitlines()),
               '-Flog-dir=' + str(output / 'flux-log')]
    command.append('-Fdump-rty=on')
    if os.environ.get('FD_READ_PROBE_TIMINGS') == '1':
        command.append('-Ftimings=on')
    command.append('-Zunstable-options')
    for kind in ('rmeta', 'rlib'):
        command.extend(['--extern', 'force:fd_read_file_primitive=' + primitive['artifacts'][kind]])
    command.extend(['-L', 'dependency=' + str(Path(primitive['artifacts']['rmeta']).parent)])
    (output/'compiler-invocation.json').write_text(json.dumps(command, indent=2)+'\n')
    result = subprocess.run(command, close_fds=False)
    paths = [str(p.relative_to(output)) for p in output.rglob('*.rty') if 'len' in p.name or 'data_range_mut' in p.name]
    if paths:
        print('FD_READ_VM_SIGNATURE_FILES: '+json.dumps(paths),flush=True)
    return result.returncode


def mutation_controls(env, report):
    original = (ROOT/'crates/wasmtime/src/runtime/memory.rs').read_text()
    mutations = [
        ('removed-guard', 'if range.start > range.end || range.end > len {', 'if false {', 'into_range_mut'),
        ('wrong-slice-length', '                range.len(),', '                range.len() / 2,', 'into_range_mut'),
        ('wrong-memory', 'self.store[self.memory.instance].memory(self.memory.index)',
         'self.store[self.memory.instance].memory(DefinedMemoryIndex::from_u32(0))', 'into_range_mut'),
        ('wrong-observed-extent', 'self.memory.internal_data_size(self.store)',
         'self.memory.internal_data_size(self.store) / 2', 'len'),
        ('wrong-success', '        let definition = self.store[self.memory.instance].memory(self.memory.index);',
         '        return Err(MemoryAccessError { _private: () });\n        let definition = self.store[self.memory.instance].memory(self.memory.index);', 'into_range_mut'),
    ]
    report['mutations'] = []
    for name, before, after, method in mutations:
        case_dir = OUTPUT/name
        snapshot = case_dir/'wasmtime'
        shutil.copytree(ROOT/'crates/wasmtime',snapshot,dirs_exist_ok=True)
        start = original.index("impl<'a> MemoryRanges<'a> {")
        if method == 'into_range_mut':
            start = original.index('    fn into_range_mut(',start)
        end = original.index('\n    }',start) if method == 'len' else len(original)
        body = original[start:end]
        assert body.count(before) == 1, 'Ambiguous mutation: '+name
        mutated = original[:start]+body.replace(before,after)+original[end:]
        (snapshot/'src/runtime/memory.rs').write_text(mutated)
        (case_dir/'mutated-memory.rs').write_text(mutated)
        case = {'name':name,'before':before,'after':after,'source_sha256_lf':hashlib.sha256(mutated.encode()).hexdigest(),'runs':[]}
        report['mutations'].append(case)
        mutant_env = dict(env,FD_READ_VM_SOURCE=str(snapshot),FD_READ_VM_OUTPUT=str(case_dir),FD_READ_VM_SELECTORS=selectors(snapshot))
        for mode in ('ordinary','flux'):
            mutant_env['FD_READ_VM_MODE'] = mode
            command = ['cargo','rustc','--locked','--target',TARGET,'-p','wasmtime','--no-default-features',
                       '--features','runtime','--lib','--','--cfg','fd_read_vm_' + name.replace('-','_')+'_'+mode]
            run = subprocess.run(command,cwd=ROOT,env=mutant_env,text=True,capture_output=True,timeout=900)
            log = run.stdout+run.stderr
            (case_dir/(mode+'.log')).write_text(log)
            case['runs'].append({'mode':mode,'command':command,'exit_code':run.returncode})
            (OUTPUT/'result.json').write_text(json.dumps(report,indent=2)+'\n')
            if mode == 'ordinary' and run.returncode:
                raise RuntimeError('Mutation must compile as ordinary Rust: '+name)
            if mode == 'flux':
                if re.search(r'unsupported|not supported|internal (?:compiler|flux) error|panicked at|timed out',log,re.I):
                    raise RuntimeError('Checker limitation is not a mutation rejection: '+name)
                if not run.returncode or 'error[E0999]: refinement type error' not in log:
                    raise RuntimeError('Expected a refinement rejection: '+name)
        case['status'] = 'rust-valid-refinement-rejection'
        print(name+': '+case['status'],flush=True)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    wrapper = OUTPUT/'rustc-wrapper'
    wrapper.write_text('#!/usr/bin/env python3\nimport sys\nsys.path.insert(0, ' + repr(str(HERE)) + ')\nfrom check_vm_allocation import wrap\nsys.exit(wrap(sys.argv[1:]))\n')
    wrapper.chmod(0o755)
    env = dict(os.environ, RUSTUP_TOOLCHAIN='nightly-2026-10-22', CARGO_INCREMENTAL='0', CARGO_TERM_COLOR='never')
    env.pop('FLUX_DRIVER', None)
    env.pop('FLUX_COMPAT_RECEIPT', None)
    report = {'source_revision': subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
              'boundary': json.loads((HERE/'vm_allocation_contract.json').read_text()),
              'status': 'open', 'runs': [],
              'annotation_manifest_sha256': hashlib.sha256((HERE/'annotations.json').read_bytes()).hexdigest(),
              'claim': 'Original selected MemoryRanges forwarding and validator relative to T-LINMEM. Other bodies, origin machinery and temporal safety are unverified.'}
    try:
        for mode in ('ordinary', 'flux'):
            if mode == 'flux':
                env.update(RUSTC_WORKSPACE_WRAPPER=str(wrapper), FD_READ_VM_OUTPUT=str(OUTPUT), FD_READ_VM_SELECTORS=selectors())
            command = ['cargo','rustc','--locked','--target',TARGET,'-p','wiggle','--no-default-features',
                       '--features','wasmtime,wasmtime/runtime','--lib','--','--cfg','fd_read_vm_allocation_' + mode]
            result = subprocess.run(command,cwd=ROOT,env=env,text=True,capture_output=True,timeout=1200)
            log = result.stdout+result.stderr
            (OUTPUT/(mode+'.log')).write_text(log)
            report['runs'].append({'mode':mode,'command':command,'exit_code':result.returncode})
            lines = log.splitlines()
            for i,line in enumerate(lines):
                if line.startswith('error[E'):
                    print('\n'.join(lines[max(0,i-1):i+14]),flush=True)
                elif line.startswith('summary.'):
                    print(line,flush=True)
                elif line.startswith('FD_READ_VM_SIGNATURE_FILES:'):
                    print(line,flush=True)
            if result.returncode:
                report['status'] = mode+'-failed'
                return 3 if re.search('internal (?:compiler|flux) error|panicked at',log,re.I) else 1
        summaries = re.findall(r'summary\..*?(\d+) checked; (\d+) trusted; (\d+) ignored',log)
        report['positive_summaries'] = summaries
        if not any(int(checked) == 4 and int(ignored) == 0 for checked,_,ignored in summaries):
            raise RuntimeError('Expected all four original Wasmtime forwarding bodies to be checked')
        if not any(int(checked) == 1 and int(ignored) == 0 for checked,_,ignored in summaries):
            raise RuntimeError('Expected original Wasmtime-enabled validator to be checked')
        mutation_controls(env,report)
        report['status'] = 'original-forwarding-and-validator-checked-five-mutations-rejected'
        return 0
    finally:
        (OUTPUT/'result.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__ == '__main__':
    raise SystemExit(main())
