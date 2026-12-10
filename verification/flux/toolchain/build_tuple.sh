#!/usr/bin/env bash
# Build candidate metadata and driver together without replacing the baseline.
set -euo pipefail
repo_root=$(pwd)
evidence="$repo_root/artifacts/fd-read/tuple-toolchain"
work="$RUNNER_TEMP/fd-read-flux-tuple"
rev=b68c177c5ace7cb3644fdeea140dc5d18669c6cc
patch="$repo_root/verification/flux/toolchain/tuple-index.patch"
mkdir -p "$evidence"
test ! -e "$work"
git init -q "$work"
git -C "$work" remote add origin https://github.com/flux-rs/flux.git
git -C "$work" fetch --depth 1 origin "$rev"
git -C "$work" checkout --detach FETCH_HEAD
test "$(git -C "$work" rev-parse HEAD)" = "$rev"
git -C "$work" apply --check "$patch"
git -C "$work" apply "$patch"
git -C "$work" diff --check
git -C "$work" diff > "$evidence/applied.patch"
(
    cd "$work"
    unset FLUX_DRIVER FLUX_SYSROOT FLUX_COMPAT_RECEIPT
    export CARGO_TARGET_DIR="$HOME/.cache/fd-read-flux-tuple-target"
    export CARGO_BUILD_JOBS=2
    export CARGO_PROFILE_DEV_DEBUG=0
    cargo +nightly-2026-10-22 xtask build-sysroot
    git diff --exit-code -- Cargo.lock
) 2>&1 | tee "$evidence/build.log"
python3 - "$work/sysroot" "$patch" "$evidence/receipt.json" <<'PY'
import hashlib, json, subprocess, sys
from pathlib import Path
sysroot, patch, output = map(Path, sys.argv[1:])
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
receipt = {
    'base_revision': 'b68c177c5ace7cb3644fdeea140dc5d18669c6cc',
    'patches': {patch.name: sha(patch)},
    'driver_sha256': sha(sysroot/'flux-driver'),
    'sysroot': str(sysroot),
    'sysroot_sha256': {str(p.relative_to(sysroot)): sha(p) for p in sorted(sysroot.rglob('*')) if p.is_file()},
    'rustc': subprocess.check_output(['rustc', '+nightly-2026-10-22', '-vV'], text=True),
    'profile': 'dev, debug information disabled; CARGO_BUILD_JOBS=2',
    'scope': 'tuple sorts, tuple value/component relation, tuple field update index reconstruction, generic associated sort templates, fail-closed unresolved type projections; rustc normalization only for sort shape',
    'standard_specs': 'unchanged source, rebuilt in isolated candidate sysroot; no primitive contract edits',
    'status': 'candidate only; requires strict M0 and semantic tuple controls',
}
output.write_text(json.dumps(receipt, indent=2)+'\n')
PY
echo "FLUX_DRIVER=$work/sysroot/flux-driver" >> "$GITHUB_ENV"
echo "FLUX_SYSROOT=$work/sysroot" >> "$GITHUB_ENV"
echo "FLUX_COMPAT_RECEIPT=$evidence/receipt.json" >> "$GITHUB_ENV"
