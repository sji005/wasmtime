# OpenFlags stock-Flux failure and proposed production remedy

The complete unapplied patch and passing isolated ordinary-Rust comparison
are now prepared in [OPENFLAGS_PRODUCTION_REVIEW.md](OPENFLAGS_PRODUCTION_REVIEW.md).
The failure/design excerpt below records the earlier checkpoint. Production
and Flux remain unchanged since that failure.

Implementation work stopped after [run 48535119556](https://github.com/sji005/wasmtime/actions/runs/48535119556).
Source: `12936c5cc8213f3f208f58598dc3ff97a9d0b004`. The exact approved
OpenMode and PathFlags workarounds are applied, with their hidden hooks
removed as separately approved. No OpenFlags, DescriptorFlags, compiler,
restriction, contract or trust change followed this failure.

## Exact diagnostic and evidence

The real P1 library compiled as ordinary Rust and all six production runtime
tests passed. Source scope, pinned driver and standard-artifact identity,
M0 and slice-constructor controls passed. The ReadBuffer positive failed:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
   --> crates/wasi/src/filesystem.rs:696:1
696 | / bitflags::bitflags! {
697 | |     /// Open flags used by `open-at`.
698 | |     #[derive(Copy, Clone, Debug, PartialEq, Eq)]
699 | |     pub(crate) struct OpenFlags: usize {
...
    = note: originates in __impl_public_bitflags

error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<OpenFlags as PublicFlags>::Internal`" })
    = note: originates in __impl_public_bitflags_forward
```

The exact [Flux log](evidence/run-48535119556/flux.log), ordinary/Flux commands,
identity record, failed-positive result, job log and complete archive are
retained. The archive SHA-256 is
e573b9d1f3c9c47c07707cc0f4978bc2ec46408bb0306741a11eb5ba1c20e402.
The first positive exits 101; its five semantic mutations and every later
verification step were skipped. No completed PathFlags or ReadBuffer proof
is supplied by this aborted invocation.

This repeats the previous bitflags mechanisms: all() indexes a flag table,
and the public wrapper stores PublicFlags::Internal while forwarding
constructors name InternalBitFlags. The ICE is a checker limitation. The
preceding bounds obligation is unproved; it does not establish a runtime
out-of-bounds defect. No new diagnostic on PathFlags appears in this run,
but that is not a completed proof of PathFlags.

## OpenFlags behavior that must be preserved

OpenFlags is crate-private with CREATE=1, DIRECTORY=2, EXCLUSIVE=4 and
TRUNCATE=8 (known mask 15). P1's From<Oflags> conversion accumulates those
bits from CREAT/DIRECTORY/EXCL/TRUNC respectively. The filesystem open_at
implementation consumes the result in this existing order:

- CREATE selects create_new when EXCLUSIVE is also set, otherwise create;
  it records creation, write access and OpenMode::WRITE.
- TRUNCATE sets truncate/write and OpenMode::WRITE.
- Descriptor read/write and path-follow options are then applied. Unsupported
  descriptor sync requests return Unsupported at their existing check.
- DIRECTORY combined with CREATE, EXCLUSIVE or TRUNCATE returns Invalid.
- Preopen permissions are checked before the host open; read-only denies
  creation or a recorded write mode.
- After the host open, a non-directory result with DIRECTORY set becomes
  NotDirectory; otherwise the existing File/Dir descriptor construction runs.

All these call sites and their ordering must remain unchanged. Unknown bits
should keep their existing raw storage/operation behavior without acquiring
an effect on the four named contains predicates.

## Proposed remedy, not applied

Use the same explicit representation approach as OpenMode/PathFlags, with
the four constants and direct mask 15:

```rust
#[derive(Copy, Clone, PartialEq, Eq)]
pub(crate) struct OpenFlags(usize);

impl OpenFlags {
    pub const CREATE: Self = Self(1);
    pub const DIRECTORY: Self = Self(2);
    pub const EXCLUSIVE: Self = Self(4);
    pub const TRUNCATE: Self = Self(8);
    pub const fn all() -> Self { Self(15) }
    pub const fn contains(&self, other: Self) -> bool {
        self.0 & other.0 == other.0
    }
    // Preserve the rest of the existing flags interface in the complete patch.
}
```

This is a design excerpt, not a complete or applied patch. For each named bit
b, contains(b) remains bits&b==b for every usize. The existing branch decisions
therefore remain identical, including contradictory-flag errors. The full
review should preserve from_bits rejection outside mask 15, truncate=x&15,
retain=x, complement=(!x)&15, raw difference=a&!b, all other operations,
method constness, Flags/FLAGS order, exact iterator types, unknown-bit
iteration and named/numeric formatting.

The generated hidden PublicFlags hook would be removed for this type. That
requires approval specifically for OpenFlags; approvals for other types do
not authorize it. Preserving const iteration with the exact existing iterator
types would retain the pinned hidden const constructors, as in the earlier
reviews. The later OPENFLAGS_PRODUCTION_REVIEW.md contains the exact unapplied
patch and a passing comparison against the current macro. No Flux check was
made for the candidate; application still requires user review.

DescriptorFlags remains macro-generated and may independently encounter the
same limitation. No diagnostic for it was established in this run, and no
change or proof is claimed for that type. Flux remains unchanged.
