"""Replay an actual production compiler invocation with explicit checked items.

This does not establish caller composition or replace the ordinary-Rust and
mutation gates. Output is isolated from Cargo's build artifacts.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tomllib

from baseline_checker import verify
from probe_original import ROOT, FLAGS
from primitive_provenance import primitive_context


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--invocation',type=Path,required=True)
    parser.add_argument('--include',action='append',required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--dump-constraints', action='store_true')
    parser.add_argument('--metadata-from', action='append', default=[])
    parser.add_argument('--source-copy', type=Path)
    parser.add_argument('--ordinary', action='store_true')
    args=parser.parse_args()
    identity=verify()
    primitives=primitive_context(identity)
    template=json.loads(args.invocation.read_text())
    if template[0]!='flux': raise RuntimeError('Expected original Flux invocation')
    for flag in FLAGS:
        if [a for a in template if a.startswith(flag.split('=',1)[0]+'=')]!=[flag]:
            raise RuntimeError('Proof restriction drift: '+flag)
    if any(a.startswith(('-Finclude-trusted','-Fignore')) for a in template):
        raise RuntimeError('Unexpected trust/ignore in original invocation')
    output=args.output.resolve()
    if not output.is_relative_to((ROOT/'artifacts/fd-read').resolve()):
        raise RuntimeError('Output must remain under artifacts/fd-read')
    output.mkdir(parents=True,exist_ok=True)
    command=[]; i=0
    source_copy=None
    if args.source_copy:
        source_copy=args.source_copy.resolve()
        if not source_copy.is_relative_to((ROOT/'artifacts/fd-read').resolve()):
            raise RuntimeError('Mutation source must remain inside proof artifacts')
        if not (source_copy/'src/lib.rs').is_file(): raise RuntimeError('Missing mutation source root')
    replacements={}
    for entry in args.metadata_from:
        name, directory=entry.split('=',1)
        directory=Path(directory).resolve()
        if not directory.is_relative_to((ROOT/'artifacts/fd-read').resolve()):
            raise RuntimeError('Replacement metadata must be a local proof output')
        receipt=json.loads((directory/'result.json').read_text())
        if (receipt.get('exit_code')!=0 or receipt['identity']!=identity
                or receipt.get('tool','flux')!='flux'
                or receipt.get('mutation_source_sha256_lf') is not None):
            raise RuntimeError('Replacement metadata has no successful baseline receipt')
        if receipt.get('primitive_context') != primitives:
            raise RuntimeError('Replacement metadata external-spec provenance drift; recheck its bodies')
        prefixes={'wasmtime':('crates/wasmtime/','crates/environ/'), 'wiggle':('crates/wiggle/',)}
        if name not in prefixes: raise RuntimeError('Unsupported replacement crate: '+name)
        registered=json.loads((ROOT/'verification/flux/sources.json').read_text())['files']
        relevant={source for source in registered if source in ('Cargo.toml','Cargo.lock') or source.startswith(prefixes[name])}
        if not relevant <= set(receipt['production_sha256_lf']):
            raise RuntimeError('Replacement receipt omits newly frozen production sources')
        for source, digest in receipt['production_sha256_lf'].items():
            if source in ('Cargo.toml','Cargo.lock') or source.startswith(prefixes[name]):
                if hashlib.sha256((ROOT/source).read_text().encode()).hexdigest()!=digest:
                    raise RuntimeError('Replacement metadata source drift: '+source)
        candidates=list(directory.glob('lib'+name+'-*.rmeta'))
        if len(candidates)!=1: raise RuntimeError('Ambiguous replacement metadata')
        replacements[name]=candidates[0]
    while i<len(template):
        arg=template[i]
        if arg=='--out-dir': command.extend([arg,str(output)]); i+=1
        elif source_copy and arg.endswith('crates/wiggle/src/lib.rs'):
            command.append(str(source_copy/'src/lib.rs'))
        elif arg.startswith('--emit='): command.append('--emit=metadata')
        elif arg.startswith(('-Finclude=','-Flog-dir=','-Ftimings=')): pass
        elif '=' in arg and arg.split('=',1)[0] in replacements and arg.endswith('.rmeta'):
            command.append(arg.split('=',1)[0]+'='+str(replacements[arg.split('=',1)[0]]))
        else: command.append(arg)
        i+=1
    command.extend(['-Flog-dir='+str(output/'flux-log'),'-Ftimings=on'])
    if args.dump_constraints:
        command.extend(['-Fdump-constraint=on','-Fdump-checker-trace=info'])
    command.extend('-Finclude='+s for s in args.include)
    for path in replacements.values(): command.extend(['-L','dependency='+str(path.parent)])
    if args.ordinary:
        command[0]='rustc'
        command=[a for a in command if not a.startswith('-F')]
    for p in (output/'flux-log').glob('*-timings.json'): p.unlink()
    sources={p:hashlib.sha256((ROOT/p).read_text().encode()).hexdigest()
             for p in json.loads((ROOT/'verification/flux/sources.json').read_text())['files']}
    # Cargo supplies these during the original compile. Derive the same public
    # version values from the checked-in manifest for a standalone replay.
    version=tomllib.loads((ROOT/'Cargo.toml').read_text())['workspace']['package']['version']
    cargo_values={'CARGO_PKG_VERSION':version,'CARGO_PKG_VERSION_MAJOR':version.split('.')[0]}
    crate=template[template.index('--crate-name')+1]
    package={'wasmtime_wasi':'wasi','wiggle':'wiggle','wasmtime':'wasmtime','wasmtime_environ':'environ'}[crate]
    cargo_values.update(CARGO_MANIFEST_DIR=str(source_copy or ROOT/'crates'/package),
                        CARGO_MANIFEST_PATH=str((source_copy or ROOT/'crates'/package)/'Cargo.toml'),
                        CARGO_PKG_NAME={'wasmtime_wasi':'wasmtime-wasi','wasmtime_environ':'wasmtime-environ'}.get(crate,crate))
    env=dict(os.environ,**cargo_values)
    result=subprocess.run(command,cwd=ROOT,env=env,capture_output=True,text=True,timeout=300)
    log=result.stdout+result.stderr
    (output/'flux.log').write_text(log)
    report={'claim':'Selected actual production body diagnostic only; exact contract/coverage and mutation review required',
            'identity':identity,'production_sha256_lf':sources,'command':command,
            'primitive_context':primitives,
            'template_sha256':hashlib.sha256(args.invocation.read_bytes()).hexdigest(),
            'tool':command[0],
            'mutation_source_sha256_lf':({str(p.relative_to(source_copy)):hashlib.sha256(p.read_text().encode()).hexdigest()
                                         for p in source_copy.rglob('*.rs')} if source_copy else None),
            'metadata_replacements':{name:{'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
                                     for name,path in replacements.items()},
            'cargo_version_environment':cargo_values,'exit_code':result.returncode}
    (output/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    for line in log.splitlines():
        if line.startswith('summary.'):
            print(line,flush=True)
        elif line.startswith('{'):
            try: data=json.loads(line)
            except ValueError: continue
            if data.get('level')=='error': print(data.get('rendered',data.get('message',''))[:2200],flush=True)
    for p in (output/'flux-log').glob('*-timings.json'):
        data=json.loads(p.read_text())
        paths=[entry['def_path'] for entry in data['functions'] if '__CALLSITE' not in entry['def_path']]
        print('Checked item timings:',json.dumps(paths),flush=True)
    return result.returncode


if __name__=='__main__': raise SystemExit(main())
