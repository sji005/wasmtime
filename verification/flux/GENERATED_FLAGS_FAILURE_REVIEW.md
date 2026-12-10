# Generated P0 Rights failure and proposed production remedy

The exact unapplied production/registration patches and passing native
API/guest-ABI comparison are now prepared in
[WIGGLE_FLAGS_GENERATOR_PRODUCTION_REVIEW.md](WIGGLE_FLAGS_GENERATOR_PRODUCTION_REVIEW.md).
The failure/design discussion below records the earlier checkpoint. Neither
production nor Flux has changed since the reported failure.

Implementation work stopped after [run 48547980431](https://github.com/sji005/wasmtime/actions/runs/48547980431),
source `003311e2a6d386c3eb87658d28ae7f0b9fc0f6d3`. The four separately
approved filesystem flag replacements are applied. No generator, generated
binding, feature, Flux, restriction, contract or trust change followed.

## Exact failure and evidence

The actual P1 library compiled as ordinary Rust. All six production runtime
tests, source scope, pinned compiler/standard identity and primitive controls
passed. The ReadBuffer Flux positive failed:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
  --> crates/wasi/src/p0.rs:26:1
26 | / wiggle::from_witx!({
27 | |     witx: ["witx/p0/wasi_unstable.witx"],
...
   = note: originates in __impl_public_bitflags

error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<Rights as PublicFlags>::Internal`" })
   = note: __impl_public_bitflags_forward from wiggle::from_witx
```

The [exact log](evidence/run-48547980431/flux.log), ordinary/Flux invocations,
identity, failed-positive report, job log and complete artifact are retained.
Archive SHA-256:
9c905a0f83dffe404a73117384d1d84bb5adbde93a57da0aaab91d030acee292.
The positive exits 101; all five mutations and later verification steps were
skipped. No completed ReadBuffer or DescriptorFlags proof is claimed.

The same bitflags mechanisms recur: all() indexes FLAGS, and the wrapper
stores PublicFlags::Internal while constructors name InternalBitFlags.
The ICE is a checker limitation. The bounds obligation is unproved, not a
demonstrated runtime defect; its exact inference failure is not established.

## Why the P1 check reaches P0

lib.rs declares both p0 and p1 under cfg(feature="p1"). The actual invocation
enables p1, so P0 is included. Cargo's p0 feature is an alias enabling p1;
it is not the gate currently guarding that module. P0 provides wasi_unstable
compatibility bindings and adapters to WasiP1Ctx. Its generated types enter
the same actual crate compilation and prevent the selected gate finishing.
No module, generated item or feature was excluded to bypass the failure.

## Production generator and preservation requirements

[flags.rs](../../crates/wiggle/generate/src/types/flags.rs) derives names and
primitive/ABI representations from WITX, assigns 1<<index in member order,
and emits the bitflags invocation. It also emits the following interfaces:

| Component | Behavior to retain in a production workaround |
| --- | --- |
| WITX flag constants | Same names, bit values, order and primitive width; observed P0 Rights uses u64 |
| Supported flags API | Same methods/constness, raw unknown-bit behavior, operators, Flags/FLAGS, exact iterators and formatting |
| Display | Preserve existing type-name, Debug and raw-hex composition |
| TryFrom<primitive> | Reject unknown bits with the same InvalidFlagValue and type name |
| TryFrom<Wasm ABI integer> | Preserve checked primitive conversion before flag validation, including signed/out-of-range errors and order |
| From<flags> for primitive | Return all stored bits, including retained unknown bits |
| GuestType layout | Same primitive guest_size and guest_align; unchanged WITX guest ABI |
| GuestType read | Same primitive read at the cast location, then flag validation; unchanged range/alignment/error order |
| GuestType write | Same raw-bit conversion and primitive write; no extra validation |
| Rust API | Generated type remains public, with existing derives/traits and private storage |

## Proposed remedy, not applied

Prepare a separately reviewed production change to Wiggle's flags generator
to emit concrete integer-backed types and direct masks from the same WITX
names/values. Illustrative quote output, not a complete patch:

```rust
#[derive(Copy, Clone, PartialEq, Eq)]
pub struct #ident(#repr);

impl #ident {
    #(pub const #names_: Self = Self(#values_);)*
    pub const fn all() -> Self {
        Self(0 #(| #values_)*)
    }
    // Emit the complete preserved flags API and matching Debug implementation.
}
```

The direct mask avoids table indexing; concrete primitive storage avoids the
associated-type comparison. Ordinary Rust and Flux would consume the same
generated production code. Existing Display/conversion/GuestType bodies
should remain unchanged. This is Wasmtime's production binding generator;
the proposal changes no Flux compiler or standard specification.

The scope is broader than the earlier private filesystem types: public
generated flags across WITX bindings are affected. Removing their hidden
PublicFlags hooks requires explicit review; earlier per-type approvals do
not cover them. Supported APIs, exact const iterators and any retained hidden
iterator-constructor dependency need a complete compatibility audit.

Before application, prepare an exact patch, inventory affected representations
and bindings, compare generated behavior/API to the current macro, and test
primitive/ABI conversion plus guest read/write boundaries. Add baseline
source receipts for the generator and relevant inputs without dropping frozen
inputs or relaxing the source guard. No candidate, comparison, registration
change or new Flux run was made here. The generator was read-only inspected
and its hash retained in the evidence receipt. User review is required before
another production implementation change; verification remains stopped.
