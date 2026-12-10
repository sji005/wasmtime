# PathFlags stock-Flux failure and proposed production remedy

An exact unapplied patch and ordinary-Rust differential comparison are now
prepared in [PATHFLAGS_PRODUCTION_REVIEW.md](PATHFLAGS_PRODUCTION_REVIEW.md).
The design excerpt below records the earlier failure checkpoint; no production
or Flux change has followed it.

Implementation work stopped after [run 48532259866](https://github.com/sji005/wasmtime/actions/runs/48532259866).
Source: `13cf79e5a2c00e9065b5f5393a2e9a4e3facae4f`. The exact approved
OpenMode and empty-registry patches are applied. No PathFlags, other flags,
compiler, proof-flag, trust or specification change followed this failure.

## Evidence and scope

The real P1 library compiled as ordinary Rust and all six production runtime
regressions passed. Source scope, pinned compiler/sysroot identity, M0 and
slice-constructor controls passed. The production ReadBuffer positive failed:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
   --> crates/wasi/src/filesystem.rs:413:1
413 | / bitflags::bitflags! {
414 | |     /// Flags determining the method of how paths are resolved.
415 | |     #[derive(Copy, Clone, Debug, PartialEq, Eq)]
416 | |     pub(crate) struct PathFlags: usize {
...
    = note: originates in __impl_public_bitflags

error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<PathFlags as PublicFlags>::Internal`" })
    = note: originates in __impl_public_bitflags_forward
```

The exact [Flux log](evidence/run-48532259866/flux.log), invocation, identity
receipt, job log and complete archive are retained alongside this review.
Driver SHA-256 is the unchanged baseline
62b01678134af6140f98c3ee24ac407d42b3988cfc36e001936c64e4f3ec25f9.
Strict overflow, raw-dereference prohibition, standard specs and timeout 30
remain unchanged. The first positive exits 101. Five ReadBuffer mutations and
every later verification step are skipped. No ReadBuffer proof is claimed.

The failure repeats OpenMode's bitflags mechanisms: generated all() indexes
the flag table, and the public wrapper uses PublicFlags::Internal while its
forwarding constructors name InternalBitFlags. The ICE is a checker
limitation; the preceding unproved bounds obligation is not evidence of a
runtime defect. This run no longer reports the former OpenMode error, but
the invocation aborts and supplies no completed proof for either type.

## Component and behavior to retain

PathFlags is crate-private. P1's From<Lookupflags> conversion produces either
SYMLINK_FOLLOW or empty. Filesystem stat_at, set_times_at, open_at and
metadata_hash_at inspect contains(SYMLINK_FOLLOW) to choose symlink following
or no-follow operations; link_at rejects a set SYMLINK_FOLLOW bit with Invalid.
It is a dependency in the P1 crate's checking
environment; it does not represent an fd_read payload or guest memory bound.

The proposed production remedy is the same explicit representation approach
used for OpenMode, specialized to a single known bit:

```rust
#[derive(Copy, Clone, PartialEq, Eq)]
pub(crate) struct PathFlags(usize);

impl PathFlags {
    pub const SYMLINK_FOLLOW: Self = Self(1);
    pub const fn empty() -> Self { Self(0) }
    pub const fn all() -> Self { Self(1) }
    pub const fn contains(&self, other: Self) -> bool {
        self.0 & other.0 == other.0
    }
    // Preserve the remaining existing flags API in the reviewed implementation.
}
```

This is a design excerpt, not a complete replacement or an applied patch.
The complete implementation should retain current methods/constness, raw
unknown-bit semantics, operators, Flags/FLAGS, iteration types/order and Debug
name SYMLINK_FOLLOW, using known mask 1. Existing callers, conversion and host
operations stay unchanged. In particular contains(SYMLINK_FOLLOW) remains
`bits & 1 == 1` for every usize, so symlink-follow and link rejection decisions
are identical.
from_bits rejects values outside mask 1, truncate masks with 1, retain keeps
every bit, and complement masks with 1; raw difference retains a & !b.

The generated hidden PublicFlags hook would be removed for this crate-private
type. This needs approval for PathFlags separately; OpenMode's approval was
specific to that type. The same pinned const iterator constructors would be
needed to preserve its existing exact iterator types and const methods.
No external public type or signature needs to change. The later
PATHFLAGS_PRODUCTION_REVIEW.md now includes the complete unapplied patch and
a passing comparison against the current macro. No new Flux check has been
run for a PathFlags candidate; exact cumulative source registration follows
only after approval to apply.

## Neighboring components still unchanged

| Type | Role and known bits | Current status |
| --- | --- | --- |
| PathFlags | SYMLINK_FOLLOW=1 controls path resolution | Stock Flux failure observed; proposed remedy only |
| OpenFlags | CREATE=1, DIRECTORY=2, EXCLUSIVE=4, TRUNCATE=8 control opening and creation | Same macro pattern, no diagnostic established for this type in this run |
| DescriptorFlags | READ=1, WRITE=2, FILE_INTEGRITY_SYNC=4, DATA_INTEGRITY_SYNC=8, REQUESTED_WRITE_SYNC=16, MUTATE_DIRECTORY=32 describe descriptor access/synchronization | Same macro pattern, no diagnostic established for this type in this run |

OpenFlags and DescriptorFlags may independently encounter the same limitation.
They have not been changed or claimed verified. The next action requires
review of a concrete production workaround; Flux remains unchanged.
