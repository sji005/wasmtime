#!/usr/bin/env bash
# Build the approved structural-normalization experiment separately from stock Flux.
set -euo pipefail

root="$GITHUB_WORKSPACE"
output="$root/artifacts/fd-write/candidate-toolchain"
work="$(mktemp -d "${RUNNER_TEMP}/fd-write-flux-candidate.XXXXXX")"
revision=b68c177c5ace7cb3644fdeea140dc5d18669c6cc
patches=(
    "$root/verification/flux/toolchain/associated-field-normalization.patch"
    "$root/verification/flux/toolchain/strict-type-projections.patch"
)
mkdir -p "$output"
git init -q "$work/flux"
git -C "$work/flux" remote add origin https://github.com/flux-rs/flux.git
git -C "$work/flux" fetch --depth 1 origin "$revision"
git -C "$work/flux" checkout --detach FETCH_HEAD
test "$(git -C "$work/flux" rev-parse HEAD)" = "$revision"
for patch in "${patches[@]}"; do
    git -C "$work/flux" apply --check "$patch"
    git -C "$work/flux" apply "$patch"
done
git -C "$work/flux" diff --check
git -C "$work/flux" diff --binary > "$output/applied.patch"
(
    cd "$work/flux"
    cargo +nightly-2026-10-22 build --locked --release -p flux-driver
) 2>&1 | tee "$output/build.log"
driver="$output/flux-driver"
install -m755 "$work/flux/target/release/flux-driver" "$driver"
python3 - "$driver" "$output/receipt.json" "${patches[@]}" <<'PY'
import hashlib, json, subprocess, sys
from pathlib import Path
driver, output = map(Path, sys.argv[1:3])
receipt = {
    "base_revision": "b68c177c5ace7cb3644fdeea140dc5d18669c6cc",
    "patches": {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in sys.argv[3:]},
    "driver_sha256": hashlib.sha256(driver.read_bytes()).hexdigest(),
    "rustc": subprocess.check_output(["rustc", "+nightly-2026-10-22", "-vV"], text=True),
    "scope": "Diagnostic structural field normalization and fail-closed unresolved projections only",
    "standard_specs": "Unmodified pinned baseline Flux sysroot",
    "status": "candidate; M0 and projection controls required before use",
}
output.write_text(json.dumps(receipt, indent=2) + "\n")
PY
echo "FLUX_DRIVER=$driver" >> "$GITHUB_ENV"
echo "FLUX_COMPAT_RECEIPT=$output/receipt.json" >> "$GITHUB_ENV"
