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
import subprocess
import sys

from probe_original import ROOT, HERE, TARGET, FLAGS

OUTPUT = ROOT / 'artifacts/fd-read/vm-allocation'


def selectors():
    source = 'crates/wasmtime/src/runtime/memory.rs'
    text = (ROOT / source).read_text()
    anchors = [
        '    pub(crate) fn internal_data_size(',
        '    pub fn len(&self) -> usize {',
        '    pub fn data_range_mut(&mut self, range: Range<usize>)',
        '    fn into_range_mut(',
    ]
    result = []
    for anchor in anchors:
        at = text.rindex(anchor) if 'fn len(' in anchor else text.index(anchor)
        result.append(f'span:{source}:{text[:at].count(chr(10)) + 1}:5')
    return '\n'.join(result)


def wrap(arguments):
    compiler, *args = arguments
    crate = args[args.index('--crate-name') + 1] if '--crate-name' in args else ''
    if crate not in ('wasmtime_environ', 'wasmtime', 'wiggle'):
        return subprocess.run([compiler, *args], close_fds=False).returncode
    output = Path(os.environ['FD_READ_VM_OUTPUT']) / crate
    output.mkdir(parents=True, exist_ok=True)
    included = {'wasmtime_environ': 'def:__no_vm_origin_dependency_body_is_checked__',
                'wasmtime': os.environ['FD_READ_VM_SELECTORS'],
                'wiggle': 'def:validate_range'}[crate]
    command = ['flux', *args, *FLAGS, '-Ffull-compilation=on',
               *(f'-Finclude={s}' for s in included.splitlines()),
               '-Flog-dir=' + str(output / 'flux-log')]
    primitive = json.loads(Path(os.environ['FD_READ_PRIMITIVE_MANIFEST']).read_text())
    command.append('-Zunstable-options')
    for kind in ('rmeta', 'rlib'):
        command.extend(['--extern', 'force:fd_read_file_primitive=' + primitive['artifacts'][kind]])
    command.extend(['-L', 'dependency=' + str(Path(primitive['artifacts']['rmeta']).parent)])
    (output/'compiler-invocation.json').write_text(json.dumps(command, indent=2)+'\n')
    result = subprocess.run(command, close_fds=False)
    return result.returncode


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
                       '--features','wasmtime,wasmtime/runtime,wasmtime/std','--lib','--','--cfg','fd_read_vm_allocation_' + mode]
            result = subprocess.run(command,cwd=ROOT,env=env,text=True,capture_output=True,timeout=1200)
            log = result.stdout+result.stderr
            (OUTPUT/(mode+'.log')).write_text(log)
            report['runs'].append({'mode':mode,'command':command,'exit_code':result.returncode})
            print('\n'.join(line for line in log.splitlines() if line.startswith(('error','summary.'))), flush=True)
            if result.returncode:
                report['status'] = mode+'-failed'
                return 3 if re.search('internal (?:compiler|flux) error|panicked at',log,re.I) else 1
        report['status'] = 'positive-checked-controls-pending'
        return 0
    finally:
        (OUTPUT/'result.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__ == '__main__':
    raise SystemExit(main())
