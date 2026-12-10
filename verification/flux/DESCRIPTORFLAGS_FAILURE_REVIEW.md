# DescriptorFlags stock-Flux failure and proposed production remedy

The complete unapplied patch and passing isolated comparison are now prepared
in [DESCRIPTORFLAGS_PRODUCTION_REVIEW.md](DESCRIPTORFLAGS_PRODUCTION_REVIEW.md).
The failure/design excerpt below records the earlier checkpoint. Production
code and Flux remain unchanged since that failure.

Implementation work stopped after [run 48540287872](https://github.com/sji005/wasmtime/actions/runs/48540287872).
Source: `3455ae400ac62d935a25db75e0d39f9536e5ce09`. The separately approved
OpenMode, PathFlags and OpenFlags patches are applied with their hidden hooks
removed. No further runtime replacement, compiler edit, weakened contract,
restriction relaxation or trust change followed this failure.

## Exact diagnostic and retained evidence

The actual P1 library compiled as ordinary Rust and all six production
runtime tests passed. Source scope, pinned driver/standard metadata identity,
M0 and existing constructor controls passed. The ReadBuffer Flux positive
then failed:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
    --> crates/wasi/src/filesystem.rs:991:1
 991 | / bitflags::bitflags! {
 992 | |     /// Descriptor flags.
...
    = note: originates in __impl_public_bitflags

error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<DescriptorFlags as PublicFlags>::Internal`" })
    = note: originates in __impl_public_bitflags_forward
```

The [Flux log](evidence/run-48540287872/flux.log), ordinary and Flux commands,
baseline identity record, positive-result report, job log and complete
artifact are retained. Archive SHA-256:
7d9f4f3e3e9b8cbce381e664ec88f68751f8d4f4a990cca372f21731409a730a.
The positive exits 101. All five mutation cases and subsequent verification
steps were skipped; no completed OpenFlags or ReadBuffer proof is claimed.

As with the earlier declarations, bitflags generates table indexing in all()
and associated Internal storage with concrete InternalBitFlags constructors.
Flux reports an unproved bounds obligation and then crashes matching those
types. The ICE is a checker limitation. The bounds diagnostic does not
establish a runtime defect; its precise inference failure was not separately
proved. The current run no longer reports the earlier OpenFlags failure,
but it aborts without a completed verification result.

## Component and existing behavior

DescriptorFlags is crate-private with six named bits:

| Flag | Value | Existing role |
| --- | --- | --- |
| READ | 1 | Request/report read access and derive P1 read rights |
| WRITE | 2 | Request/report write access and derive P1 write rights |
| FILE_INTEGRITY_SYNC | 4 | Map/report file-integrity synchronization; currently rejected by open_at |
| DATA_INTEGRITY_SYNC | 8 | Map/report data-integrity synchronization; currently rejected by open_at |
| REQUESTED_WRITE_SYNC | 16 | Map/report requested write synchronization; currently rejected by open_at |
| MUTATE_DIRECTORY | 32 | Report/map directory mutation capability; directory get_flags derives it from OpenMode::WRITE |

The known mask is 63. Unix/Windows get_flags adapters build platform status
bits using empty/set. Shared Descriptor::get_flags adds READ/WRITE for files
and READ/MUTATE_DIRECTORY for directories using recorded OpenMode. P1 fdstat
removes read/write rights when the corresponding flags are absent and maps
the three sync bits to DSYNC/RSYNC/SYNC. P1 path_open constructs the flags
from requested rights and sync flags. P2 and P3 map the six named flags
between generated types and this shared internal type; P2 also has a sync
interface bridge.

filesystem open_at retains read/write option and OpenMode bookkeeping, its
existing read fallback when WRITE is absent, and Unsupported for any of the
three sync bits before the directory-combination/permission checks. Its
Windows directory-with-WRITE IsDirectory branch also remains unchanged.
The proposal must retain these choices and all existing error/host-call order.
Actual permission enforcement remains in the existing filesystem code; the
replacement must not reinterpret the MUTATE_DIRECTORY bit.

## Proposed remedy, not applied

Use a concrete usize newtype with the same six constants and direct mask 63:

```rust
#[derive(Copy, Clone, PartialEq, Eq)]
pub(crate) struct DescriptorFlags(usize);

impl DescriptorFlags {
    pub const READ: Self = Self(1);
    pub const WRITE: Self = Self(2);
    pub const FILE_INTEGRITY_SYNC: Self = Self(4);
    pub const DATA_INTEGRITY_SYNC: Self = Self(8);
    pub const REQUESTED_WRITE_SYNC: Self = Self(16);
    pub const MUTATE_DIRECTORY: Self = Self(32);
    pub const fn all() -> Self { Self(63) }
    pub const fn contains(&self, other: Self) -> bool {
        self.0 & other.0 == other.0
    }
    // Preserve all remaining existing flag operations in the complete patch.
}
```

This is a design excerpt, not a complete or applied patch. For each named bit
b, contains(b) remains bits&b==b for every usize. Existing callers, conversions
and branches stay unchanged. The complete review should preserve unknown
bits in raw storage, from_bits rejection outside mask 63, truncate=x&63,
retain=x, complement=(!x)&63, raw difference=a&!b, constness, all operators,
Flags/FLAGS order, iterator types/order/remaining bits and formatting.

Removing this type's hidden PublicFlags hook requires separate user approval;
approval for another flags type does not authorize it. Retaining exact const
iterators would keep the same pinned hidden constructor dependency as the
earlier patches. The later DESCRIPTORFLAGS_PRODUCTION_REVIEW.md contains the
full exact unapplied replacement and passing comparison, including all 64
known combinations and unknown bits. No candidate Flux invocation, new trust
or production change was made. Application requires user review.
