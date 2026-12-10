# OpenMode production workaround — approved and applied

Prepared at `8e91d248054995894b847e9a8482fd0dcd231d80`. **The user approved
this exact patch, including removal of the hidden PublicFlags hook. It is now
applied; ordinary Rust and six production runtime tests passed in run
48532259866. Flux then stopped at PathFlags; no completed proof is claimed.
Flux is unchanged.**
The user requested review before application. The complete one-file change is
[OPENMODE_PRODUCTION_REVIEW.patch](OPENMODE_PRODUCTION_REVIEW.patch), with
source/dependency hashes in [the receipt](OPENMODE_PRODUCTION_REVIEW.json).

## Why this change is proposed

The actual P1 ReadBuffer positive in [run 48491984916](https://github.com/sji005/wasmtime/actions/runs/48491984916)
stopped at `crates/wasi/src/filesystem.rs:130`, inside OpenMode's bitflags macro:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
  = note: originates in __impl_public_bitflags
error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<OpenMode as PublicFlags>::Internal`" })
  = note: originates in __impl_public_bitflags_forward
```

[The archived log](evidence/run-48491984916/flux.log) is the evidence, not a
successful proof or a demonstrated runtime defect. The locked bitflags 2.11.1
source, downloaded and checked against Cargo.lock's archive SHA-256, explains
the two mechanisms: `all()` indexes the Flags::FLAGS table while accumulating
the mask, and the generated public type stores an associated Internal type,
with forwarding constructors naming the concrete InternalBitFlags type.
The macro's predeclared-newtype form avoids the associated wrapper but retains
the indexing. It is therefore insufficient to remove both reported obstacles.
The exact span of the failed bounds obligation is macro-generated; the source
inspection identifies the indexing mechanism, not a separately diagnosed
runtime out-of-bounds operation.

## Proposed production representation

Replace only OpenMode's macro invocation with an explicit private-field
newtype and its public operations:

```rust
#[derive(Copy, Clone, PartialEq, Eq)]
pub struct OpenMode(usize);

impl OpenMode {
    pub const READ: Self = Self(0b1);
    pub const WRITE: Self = Self(0b10);

    pub const fn all() -> Self { Self(Self::READ.0 | Self::WRITE.0) }
    pub const fn contains(&self, other: Self) -> bool {
        self.0 & other.0 == other.0
    }
    // Remaining API is included in the complete patch.
}
```

`all()` becomes the direct mask `3`; the storage field is concrete `usize`.
This removes the two mechanisms above without compiler edits, feature
exclusions, ignored bodies, new trust, weakened contracts or changed proof
flags. It introduces no Flux annotation. This is a proposed remedy; another
stock-Flux failure is possible and must be reported before another repair.

## Behavior and supported public API

The type remains `wasmtime_wasi::OpenMode`, also reachable through the existing
public filesystem module. Re-exports, File/Dir fields and constructors, and
every call site remain unchanged. The tuple field remains private. There is
no conversion of existing descriptors and no I/O, error, scheduling or guest
memory change.

| Component | Retained behavior / API |
| --- | --- |
| Constants and representation | READ=1, WRITE=2; private usize storage; Copy, Clone, PartialEq, Eq and structural constant patterns. Both old and proposed public types use repr(Rust), not a stable C ABI. Size/alignment equality with usize compiled on 32- and 64-bit targets. This does not assert an undocumented stable ABI or transmute contract. |
| Construction and extraction | `empty`, `all`, `bits`, `from_bits`, `from_bits_truncate`, `from_bits_retain` retain exact argument/return types and constness. `from_bits(4)` is None; truncate(7) is 3; retain(7) is 7. All usize values remain representable. |
| Predicates | `is_empty`, `is_all`, `intersects`, `contains` retain constness and full-bit semantics. `is_all` is true when both known bits are present even if unknown bits are also present. No restriction to values 0..=3 is introduced. |
| Set operations | `intersection`, `union`, `difference`, `symmetric_difference`, `complement` remain const and must_use. The first four preserve appropriate unknown bits; complement truncates to mask 3. For all usize a,b: intersection=a&b, union=a\|b, difference=a&!b, symmetric_difference=a^b, complement=(!a)&3. |
| Mutation and operators | `insert`, `remove`, `toggle`, `set`; all existing \|, &, ^, -, ! and assignment traits. In particular a-b preserves the original raw-bit subtraction semantics; it is not replaced with a&!b using OpenMode's truncated complement. |
| Named lookup | `from_name(&str)` still recognizes exactly READ and WRITE, case sensitively; no const capability is removed because it was not const. |
| Generic bitflags API | `bitflags::Flags<Bits=usize>` and its two-entry FLAGS table remain, in READ/WRITE order. Required bits/from_bits_retain methods have the same meaning; the trait's generic defaults are retained. Parser/writer APIs continue to accept OpenMode. |
| Iteration and collection | Exact `bitflags::iter::Iter<OpenMode>` and IterNames return types, const iter/iter_names, IntoIterator, Extend and FromIterator. Named bits are yielded in definition order; iter yields remaining unknown bits last; iter_names exposes those through remaining(). |
| Formatting | Same Binary, Octal, LowerHex and UpperHex delegation to usize, including formatter flags. Debug reproduces the original tuple formatting, including alternate Debug and `OpenMode(0x0)` for empty. A private Debug adapter uses the existing bitflags writer for names and unknown bits. |
| Auto traits and absent APIs | Copy/Clone/Eq, Send/Sync/Unpin and unwind traits checked in the comparison. No new Default, Hash, Ord, Display, FromStr or integer From implementation is proposed; the old public OpenMode did not have these. |
| Actual permissions callers | contains(READ/WRITE), empty(), and \|= at existing filesystem and context call sites have the same raw-bit equations. Descriptor permission checks and permission accumulation therefore retain their result for every usize value. |

The raw-bit equations are the behavior-preservation argument for arbitrary
usize values. The finite comparison below is regression evidence, not an
exhaustive equivalence proof.

## Compatibility boundary requiring explicit review

This preserves the supported flags API, but **does remove the hidden
`bitflags::__private::PublicFlags` implementation**. Code naming that hidden
trait or its generated Internal associated type would cease to compile. It
is a bitflags implementation hook, rather than the supported `bitflags::Flags`
interface, but it is Rust-accessible; this proposal does not claim literal
compatibility with every hidden path. No such use was found in Wasmtime.
If retaining that hidden interface is a requirement, this patch should not be
applied as written; a different design needs review.

To preserve both const iteration and the exact public iterator types, the
implementation uses the same hidden `Iter::__private_const_new` and
`IterNames::__private_const_new` constructors as the existing macro. These
remain a dependency on the pinned bitflags implementation and should be
rechecked on dependency upgrades. No bitflags dependency or lock is changed.

The cost of preserving this surface explicitly is 282 replacement source
lines instead of the seven-line macro invocation. A smaller four-value enum
or contains-only replacement would drop unknown-bit behavior or public API.
This patch changes only OpenMode; PathFlags, OpenFlags and DescriptorFlags
remain unchanged and may encounter the same checker limitation later.

## Validation completed before application (historical)

[openmode_api_review.rs](openmode_api_review.rs) compares the unchanged
production macro with [openmode_proposed.rs](openmode_proposed.rs), using the
exact locked bitflags 2.11.1 source. The original macro text was checked
against the production file. The downloaded archive's SHA-256 matches
Cargo.lock: `c4512299f36f043ab09a583e57bceb5a5aab7a73db1805848e8fef3c9e8c78b3`.

- Ordinary Rust runtime comparison passed on wasm32-wasip1: 339 raw values,
  114,921 ordered pairs, 14 parser/name inputs. Values include 0..255, each
  individual bit, complements, unknown bits, alternating masks and usize::MAX.
  It compares all inherent operations, mutation/operators, iteration,
  remaining bits, collection, 11 formatting cases and parser/writer behavior.
- Native x86_64-pc-windows-msvc metadata compilation and const evaluation
  passed, including the highest bit and usize::MAX. Native runtime comparison
  was not run. Both targets check retained const methods, exact iterator
  types, trait bounds, structural constant patterns, size and alignment.
- The installed compiler was Rust 1.98.0, not the pinned CI nightly. No full
  Wasmtime build, production Flux check or new semantic mutation control was
  run for this unapplied patch.
- `git apply --check` passed. Production source and Flux source remain
  unchanged; the existing source guard remains unchanged.

Reproduce by compiling the checksum-verified bitflags src/lib.rs as an rlib
with `rustc --crate-name bitflags --crate-type rlib --edition 2021`, then
compiling this comparison with `--edition 2024 --extern bitflags=<rlib>`.
Use target wasm32-wasip1 for runtime execution under a WASI runner; use native
`--emit metadata` for the 64-bit compile/const check. Neither uses Flux.

## After approval only

Apply the exact review patch and register that precise production edit in the
existing runtime source manifest. Keep compiler/sysroot identity guards,
strict overflow/raw-dereference restrictions and trust unchanged. Compile
the full crate on the pinned CI toolchain, rerun the existing runtime checks
and stock-Flux positive gate, and stop on any Flux failure before another
production change. ReadBuffer's proof, its five mutations and all later
fd_read obligations remain open until independently checked.
