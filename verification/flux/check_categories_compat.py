"""Ordinary-Rust differential checks for the concrete Linux page-map flags."""

import json
import os
from pathlib import Path
import subprocess

from baseline_checker import verify
from probe_original import ROOT, HERE, TARGET


def main():
    verify()
    output = ROOT / 'artifacts/fd-read/categories-compat'
    output.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, RUSTUP_TOOLCHAIN='nightly-2026-10-22', CARGO_TERM_COLOR='never')
    command = ['cargo', 'rustc', '--locked', '--target', TARGET, '-p', 'bitflags', '--lib',
               '--message-format=json', '--', '--emit=metadata,link']
    build = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, check=True)
    (output / 'build.log').write_text(build.stdout + build.stderr)
    artifacts = []
    for line in build.stdout.splitlines():
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if record.get('reason') == 'compiler-artifact' and record['target']['name'] == 'bitflags':
            artifacts.extend(Path(path) for path in record['filenames'])
    libraries = {path.suffix: path for path in artifacts if path.suffix in ('.rmeta', '.rlib')}
    if '.rmeta' not in libraries and '.rlib' in libraries:
        libraries['.rmeta'] = libraries['.rlib'].with_suffix('.rmeta')
    if set(libraries) != {'.rmeta', '.rlib'} or not all(path.is_file() for path in libraries.values()):
        raise RuntimeError('Missing exact bitflags code/metadata artifacts')
    binary = output / 'comparison'
    command = ['rustc', '--edition=2024', '--target', TARGET, '-O']
    for suffix in ('.rmeta', '.rlib'):
        command += ['--extern', 'bitflags=' + str(libraries[suffix])]
    command += [str(HERE / 'pagemap_categories_api_review.rs'), '-o', str(binary)]
    (output / 'compiler-invocation.json').write_text(json.dumps(command, indent=2) + '\n')
    compile_run = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
    (output / 'compile.log').write_text(compile_run.stdout + compile_run.stderr)
    if compile_run.returncode:
        print(compile_run.stdout + compile_run.stderr)
        return compile_run.returncode
    result = subprocess.run([str(binary)], cwd=ROOT, env=env, capture_output=True, text=True)
    (output / 'runtime.log').write_text(result.stdout + result.stderr)
    print(result.stdout + result.stderr)
    return result.returncode


if __name__ == '__main__':
    raise SystemExit(main())
