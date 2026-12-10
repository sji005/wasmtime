"""Check actual production pointer bodies and Rust-valid semantic mutations."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from baseline_checker import verify
from probe_original import ROOT, FLAGS


def main():
    identity = verify()
    output = ROOT / 'artifacts/fd-read/pointer-storage-production'
    output.mkdir(parents=True, exist_ok=True)
    invocation = ROOT / 'artifacts/fd-read/path-current/dependencies/wiggle/compiler-invocation.json'
    template = json.loads(invocation.read_text())
    for flag in FLAGS:
        prefix=flag.split('=',1)[0]+'='
        if [arg for arg in template if arg.startswith(prefix)] != [flag]:
            raise RuntimeError('Proof restriction drift in invocation template: '+flag)
    if any(arg.startswith(('-Finclude-trusted', '-Fignore')) for arg in template):
        raise RuntimeError('Unexpected trust/ignore selector in invocation')
    production = (ROOT / 'crates/wiggle/src/lib.rs').read_text()
    mutations = {
        'tuple-store-swapped': ('GuestSliceParts { offset: pointer.0, len: pointer.1 }', 'GuestSliceParts { offset: pointer.1, len: pointer.0 }'),
        'tuple-restore-swapped': ('(storage.offset, storage.len)', '(storage.len, storage.offset)'),
        'wrong-array-base': ('GuestPtr::<[T]>::from_parts(self.pointer, elems)', 'GuestPtr::<[T]>::from_parts(0, elems)'),
        'swapped-named-parts': ('pointer: GuestSliceParts { offset, len }, marker: PhantomData', 'pointer: GuestSliceParts { offset: len, len: offset }, marker: PhantomData'),
        'wrong-element-base': ('GuestPtr::new(self.offset_base())', 'GuestPtr::new(0)'),
        'scalar-store-changed': ('fn store(pointer: u32) -> u32 { pointer }', 'fn store(pointer: u32) -> u32 { 0 }'),
        'wrong-array-length': ('fn len(&self) -> u32 {\n        self.pointer.len', 'fn len(&self) -> u32 {\n        self.pointer.offset'),
        'ignored-pointer-displacement': ('Ok(GuestPtr::new(offset))', 'Ok(GuestPtr::new(self.pointer))'),
    }
    cases = [('positive', production)]
    for name, (before, after) in mutations.items():
        count=production.count(before)
        # Array and str have the same len body; mutate only the first (array).
        if count != (2 if name=='wrong-array-length' else 1):
            raise RuntimeError('Mutation site drift: '+name)
        cases.append((name,production.replace(before,after,1)))
    expected = {
        "GuestMemory::<'a>::is_shared_memory",
        'GuestPtr::<T, R>::new', 'GuestPtr::<T, R>::offset', 'GuestPtr::<T, R>::cast',
        'GuestPtr::<T, u32>::add', 'GuestPtr::<T, u32>::as_array',
        'GuestPtr::<[T], GuestSliceParts>::from_parts',
        'GuestPtr::<[T], GuestSliceParts>::offset_base',
        'GuestPtr::<[T], GuestSliceParts>::len',
        'GuestPtr::<[T], GuestSliceParts>::as_ptr',
        'GuestPtr::<[T], GuestSliceParts>::iter',
        'GuestPtr::<str>::offset_base', 'GuestPtr::<str>::len', 'region::Region::new',
        '<(u32, u32) as private::Storage<GuestSliceParts>>::store',
        '<(u32, u32) as private::Storage<GuestSliceParts>>::restore',
        '<u32 as private::Storage<u32>>::store', '<u32 as private::Storage<u32>>::restore',
    }
    report = {'claim':'Actual production Wiggle pointer component bodies and mutation controls; selector/worker/caller theorem remains open',
              'identity':identity,'production_sha256_lf':hashlib.sha256(production.encode()).hexdigest(),
              'invocation_template_sha256':hashlib.sha256(invocation.read_bytes()).hexdigest(),
              'status':'running','cases':[]}
    try:
        for name, text in cases:
            case_dir=output/name; case_dir.mkdir(exist_ok=True)
            source=case_dir/'wiggle'
            shutil.copytree(ROOT/'crates/wiggle/src',source/'src',dirs_exist_ok=True)
            (source/'src/lib.rs').write_text(text)
            case={'name':name,'source_sha256_lf':hashlib.sha256(text.encode()).hexdigest(),'runs':[]}
            report['cases'].append(case)
            for mode in ('ordinary','flux'):
                command=[]; i=0
                while i<len(template):
                    arg=template[i]
                    if i==0: command.append('rustc' if mode=='ordinary' else 'flux')
                    elif arg.endswith('crates/wiggle/src/lib.rs'): command.append(str(source/'src/lib.rs'))
                    elif arg=='--out-dir': command.extend([arg,str(case_dir)]); i+=1
                    elif arg.startswith('--emit='): command.append('--emit=metadata')
                    elif arg.startswith('-Flog-dir='): pass
                    elif arg.startswith('-Finclude='): pass
                    elif mode=='ordinary' and arg.startswith('-F'): pass
                    else: command.append(arg)
                    i+=1
                if mode=='flux':
                    command.append('-Flog-dir='+str(case_dir/'flux-log'))
                    command.extend('-Finclude=def:'+name for name in (
                        'is_shared_memory','::new','::iter','::from_parts','::store','::restore',
                        '::as_array','::as_ptr','::offset_base','::len','::offset','::cast','::add'))
                    (case_dir/'flux-log/wiggle-timings.json').unlink(missing_ok=True)
                (case_dir/(mode+'-compiler-invocation.json')).write_text(json.dumps(command,indent=2)+'\n')
                result=subprocess.run(command,cwd=ROOT,env=os.environ,capture_output=True,text=True,timeout=300)
                log=result.stdout+result.stderr
                (case_dir/(mode+'.log')).write_text(log)
                case['runs'].append({'mode':mode,'exit_code':result.returncode})
                if mode=='ordinary':
                    if result.returncode: raise RuntimeError('Mutation is not Rust-valid: '+name+'\n'+log[-4000:])
                elif name=='positive':
                    if result.returncode: raise RuntimeError('Actual production positive failed: '+log[-4000:])
                    timings=json.loads((case_dir/'flux-log/wiggle-timings.json').read_text())
                    paths=[entry['def_path'] for entry in timings['functions']]
                    if len(paths)!=len(expected) or set(paths)!=expected:
                        raise RuntimeError('Exact component coverage drift: '+repr(paths))
                    plain = re.sub(r'\x1b\[[0-9;]*m', '', log)
                    summary=re.findall(r'summary\. (\d+) functions processed: (\d+) checked; (\d+) trusted; (\d+) ignored\.',plain)
                    if len(summary)!=1: raise RuntimeError('Missing component coverage summary')
                    processed,checked,trusted,ignored=map(int,summary[0])
                    if ignored or checked!=len(expected) or processed-trusted!=len(expected):
                        raise RuntimeError('Component coverage summary disagrees')
                    case['exact_coverage']=paths
                elif not result.returncode or 'refinement type error' not in log or 'E0999' not in log:
                    raise RuntimeError('Expected refinement rejection: '+name+'\n'+log[-4000:])
            case['status']='checked' if name=='positive' else 'Rust-valid-refinement-rejected'
            print(name+': '+case['status'],flush=True)
        report['status']='production-component-checked-eight-mutations-rejected'
    finally:
        (output/'result.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__': main()
