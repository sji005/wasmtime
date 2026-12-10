"""Run existing verification entry points with the identical pinned Linux checker."""

import json
import os
from pathlib import Path
import subprocess
import sys

from baseline_checker import verify
from probe_original import HERE, ROOT


def main():
    verify()
    work = ROOT.parent / '.tooling/wiggle-flags-generator-review'
    output = ROOT / 'artifacts/fd-read/local'
    output.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PATH=str(ROOT.parent / '.tooling/baseline-local/bin') + ':' + str(Path.home() / '.cargo/bin') + ':' + os.environ['PATH'],
               RUSTUP_TOOLCHAIN='nightly-2026-10-22', CARGO_INCREMENTAL='0',
               CARGO_PROFILE_DEV_DEBUG='0', CARGO_PROFILE_TEST_DEBUG='0',
               CARGO_BUILD_JOBS='2', CARGO_TERM_COLOR='never', CARGO_NET_OFFLINE='true',
               CARGO_HOME=str(work / 'cargo'), CARGO_TARGET_DIR=str(work / 'target-wasi'),
               GITHUB_ENV=str(output / 'github-env'), FD_READ_PROBE_TIMINGS='1')
    manifest = ROOT / 'artifacts/fd-read/file-primitive-specs/extern-specs.json'
    if manifest.exists():
        env['FD_READ_PRIMITIVE_MANIFEST'] = str(manifest)
    if sys.argv[1:] == ['prepare']:
        commands = [['python3', str(HERE / 'check_environment.py'), '--output-dir', str(output / 'environment')],
                    ['python3', str(HERE / 'compile_primitive_specs.py')]]
    else:
        commands = [sys.argv[1:]]
    for number, command in enumerate(commands):
        name = Path(command[1]).stem if command[0] == 'python3' else Path(command[0]).name
        log = output / f'{name}-{number}.log'
        print('Running', json.dumps(command), flush=True)
        with log.open('w') as stream:
            result = subprocess.run(command, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT)
        lines = log.read_text().splitlines()
        print('\n'.join(lines[-22:]), flush=True)
        print('Exit:', result.returncode, 'log:', log, flush=True)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == '__main__':
    sys.exit(main())
