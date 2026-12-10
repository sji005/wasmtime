"""Production byte-copy/u32 checks and Rust-valid spatial mutation controls."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from baseline_checker import verify
from probe_original import ROOT, HERE


def main():
    identity=verify()
    source=(ROOT/'crates/wiggle/src/lib.rs').read_text()
    output=ROOT/'artifacts/fd-read/integer-reads'; output.mkdir(parents=True,exist_ok=True)
    template=ROOT/'artifacts/fd-read/typed-read-current/dependencies/wiggle/compiler-invocation.json'
    metadata=ROOT/'artifacts/fd-read/vm-read-pointer'
    mutations={
        'missing-range-validation':('let len = u32::try_from(count)?;\n        let range = self.validate_range::<u8>(offset, len)?;', 'let len = u32::try_from(count)?;\n        let range = offset as usize..offset as usize;'),
        'extra-copied-byte':('std::ptr::copy(source, bytes.as_mut_ptr(), count)', 'std::ptr::copy(source, bytes.as_mut_ptr(), len as usize + 1)'),
        'slice-read-starts-at-end':('memory.as_ptr().add(range.start)', 'memory.as_ptr().add(range.end)'),
        'vm-read-starts-at-end':('memory.data_ptr().add(range.start)', 'memory.data_ptr().add(range.end)'),
    }
    cases=[('positive',source)]
    for name,(before,after) in mutations.items():
        if source.count(before)!=1: raise RuntimeError('Mutation anchor drift: '+name)
        cases.append((name,source.replace(before,after)))
    report={'claim':'Actual production unshared byte-copy helper and u32 reader; generated reader/caller remain separate',
            'identity':identity,'production_sha256_lf':hashlib.sha256(source.encode()).hexdigest(),'cases':[],'status':'running'}
    try:
        for name,text in cases:
            case_dir=output/name; case_dir.mkdir(exist_ok=True)
            source_args=[]
            if name!='positive':
                snapshot=case_dir/'wiggle'
                shutil.copytree(ROOT/'crates/wiggle/src',snapshot/'src',dirs_exist_ok=True)
                (snapshot/'src/lib.rs').write_text(text)
                source_args=['--source-copy',str(snapshot)]
            case={'name':name,'source_sha256_lf':hashlib.sha256(text.encode()).hexdigest(),'runs':[]}
            report['cases'].append(case)
            for mode in ('ordinary','flux'):
                command=['python3',str(HERE/'probe_invocation.py'),'--invocation',str(template),
                         '--metadata-from','wasmtime='+str(metadata),
                         '--include','def:read_unshared_bytes',
                         '--include','def:<u32 as guest_type::GuestType>::read',
                         '--output',str(case_dir/mode),*source_args]
                if mode=='ordinary': command.append('--ordinary')
                result=subprocess.run(command,cwd=ROOT,env=os.environ,capture_output=True,text=True,timeout=180)
                (case_dir/(mode+'-runner.log')).write_text(result.stdout+result.stderr)
                log=(case_dir/mode/'flux.log').read_text()
                case['runs'].append({'mode':mode,'exit_code':result.returncode})
                if mode=='ordinary':
                    if result.returncode: raise RuntimeError('Mutation not ordinary-Rust-valid: '+name+'\n'+log[-3000:])
                elif name=='positive':
                    if result.returncode: raise RuntimeError('Production positive failed: '+log[-3000:])
                    timings=json.loads((case_dir/mode/'flux-log/wiggle-timings.json').read_text())
                    paths=[entry['def_path'] for entry in timings['functions']]
                    expected={"GuestMemory::<'a>::read_unshared_bytes",'<u32 as guest_type::GuestType>::read'}
                    if len(paths)!=2 or set(paths)!=expected: raise RuntimeError('Exact integer read coverage drift')
                    case['exact_coverage']=paths
                elif not result.returncode or 'refinement type error' not in log or 'E0999' not in log:
                    raise RuntimeError('Expected spatial refinement rejection: '+name+'\n'+log[-3000:])
            case['status']='checked' if name=='positive' else 'Rust-valid-refinement-rejected'
            print(name+': '+case['status'],flush=True)
        report['status']='production-checked-four-spatial-mutations-rejected'
    finally:
        (output/'result.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__': main()
