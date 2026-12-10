# Wiggle flags generator workaround — reviewed and applied

Prepared at `6bb6029e383feafe12080505be771612a6ae774b`. The user subsequently
approved both exact patches, including removal of the hidden hooks. Both are
now applied. Flux, proof restrictions and trust remain unchanged. The review
below describes the pre-application candidate evidence; actual verification
results are recorded in STATUS.md.

- [Production patch](WIGGLE_FLAGS_GENERATOR_PRODUCTION_REVIEW.patch): changes
  only crates/wiggle/generate/src/types/flags.rs.
- [Companion registration patch](WIGGLE_FLAGS_GENERATOR_REGISTRATION_REVIEW.patch):
  freezes six additional inputs, registers the exact edit and adds CI path
  triggers. Guard logic, job/check bodies, contracts, trust and flags do not change.
- [Receipt](WIGGLE_FLAGS_GENERATOR_PRODUCTION_REVIEW.json): source/patch hashes,
  complete inventory, test counts and compatibility boundaries.

## Failure addressed

The actual P1 ReadBuffer positive in [run 48547980431](https://github.com/sji005/wasmtime/actions/runs/48547980431)
failed at p0.rs:26, in the Rights type emitted by wiggle::from_witx!:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<Rights as PublicFlags>::Internal`" })
```

The [exact diagnostic](evidence/run-48547980431/flux.log) is retained. The
macro-generated known-mask calculation indexes a flag table, while storage
and forwarding constructors cross the PublicFlags::Internal associated type.
The ICE is a checker limitation; the precise inference failure behind the
unproved bounds obligation is not established. This review does not claim a
runtime defect or a successful Flux proof.

## What the production patch changes

The generator emits a concrete integer field instead of invoking bitflags:

```rust
#[derive(Copy, Clone, PartialEq, Eq)]
pub struct #ident(#repr);

impl #ident {
    #(pub const #names_: Self = Self(#values_);)*
    pub const fn all() -> Self {
        Self(0 #(| #values_)*)
    }
    // Emit the complete existing flags API, operators and matching Debug.
}
```

`#repr` remains the WITX primitive u8/u16/u32/u64. `#names_` and `#values_`
come from exactly the same unchanged naming/member-order/value construction.
The direct mask has no runtime table indexing. The field has no associated
storage type. The rest of the added code preserves functionality previously
expanded by the bitflags macro, rather than adding filesystem behavior.

The generator prefix that constructs names/values, and the entire suffix
starting with Display, are byte-for-byte unchanged. This retains both TryFrom
implementations, From-to-primitive and GuestType without rewriting their logic.
The existing four approved filesystem flag implementations remain unchanged.
Ordinary Rust and Flux would consume the same generated production code.
There is no cfg(flux) alternative implementation, trust, ignore or new unsafe
code in the proposed generator.

## Public API preservation and its explicit exception

| Surface | Retained behavior |
| --- | --- |
| Names/visibility | Same public generated types, module paths, constant names/values/order and private storage. Aliases and metadata generation are unchanged. |
| Inherent API | Same signatures and constness for empty/all/bits, raw constructors, predicates, set operations, mutations, iter and iter_names. from_name remains non-const. Existing must_use annotations remain. |
| Derives/traits | Copy, Clone, PartialEq, Eq and structural constant patterns; matching Debug, Display, numeric formatting, operators/assignment, Extend, FromIterator, IntoIterator and bitflags::Flags<Bits=primitive>. Existing From/TryFrom/GuestType retained. |
| Generic flags API | Same FLAGS table values/names/order and required bits/from_bits_retain implementations. Existing Flags defaults and parser/writer APIs continue to work. |
| Iteration | Same exact Iter<Type>/IterNames<Type> types and const entry points. Named bits retain definition order; unknown bits remain the final iter value or remaining() bits. |
| Formatting | Preserve the Debug tuple/type name, empty 0x0, names, unknown-bit hex and alternate formatting. The existing Display composition is unchanged, including the repeated type name seen in CarConfig(CarConfig(...) (0x...)). |
| Unknown bits | Retain/raw extraction preserve all bits. from_bits rejects unknown bits; truncate masks them; complement truncates; difference/remove use raw a&!b. is_all still means all known bits are included, even when unknown bits remain. Empty/full-width masks retain their existing behavior. |
| Trait availability | No new Default, Hash, Ord, FromStr or GuestTypeTransparent implementation. Send/Sync/Unpin and unwind bounds are checked. Direct primitive storage does not bypass guest validation. |
| Naming hygiene | Core types/traits are qualified to avoid collisions with generated names. Fixtures include Option, FlagsDebug, Self_, Extend and Flags; the private Debug adapter is local and adds no public symbol. |

**Explicit compatibility exception:** the draft removes the hidden
bitflags::__private::PublicFlags implementation for WITX-generated flag types.
Code directly naming that hook or its Internal associated type loses that
interface. The supported bitflags::Flags API remains. This broader removal
requires approval separately from the previous private filesystem types; the
draft does not claim literal compatibility with every hidden Rust-accessible
path.

Preserving exact const iterator methods retains the same pinned bitflags
hidden const constructors. Recheck that dependency on upgrades. Cargo.toml,
the production Cargo.lock and MSRV declarations are unchanged. Validation uses
the pinned nightly and bitflags 2.11.1, not an MSRV/minimal-versions build.

## Guest ABI preservation

| WITX representation | Wasm ABI input type | Guest size/alignment on the tested Linux x64 target |
| --- | --- | --- |
| u8 | i32 | 1 / 1 |
| u16 | i32 | 2 / 2 |
| u32 | i32 | 4 / 4 |
| u64 | i64 | 8 / 8 |

The existing GuestType implementation still delegates size and alignment to
the same primitive. The unchanged record generator therefore receives the
same flag field layout inputs. The new Rust type uses repr(Rust), as the old
public wrapper did; equal native size/alignment was checked, without asserting
a new stable Rust/C ABI guarantee.

The unchanged code preserves these steps:

1. ABI TryFrom performs the checked signed/narrowing conversion to the
   primitive, then validates flag bits. Negative/out-of-range errors retain
   their precedence over InvalidFlagValue.
2. Guest reads perform the same primitive read at the cast pointer, including
   bounds/alignment checks, then the same TryFrom validation. Unknown flag
   bits still produce InvalidFlagValue with the same type name.
3. Guest writes extract the complete primitive and perform the same primitive
   write. Retained unknown bits are written unchanged; no extra flag check is
   introduced on writes. Byte order and write footprint remain those of the
   unchanged primitive implementation.

For example, P0 Rights still has 29 members/mask 0x1fffffff, while P1 has
30/mask 0x3fffffff and includes SOCK_ACCEPT. Bit 29 remains invalid in P0 and
valid in P1. A full-width u64 fixture accepts u64::MAX through primitive
conversion, while -1i64 still fails the original checked ABI conversion.

## Scope and actual validation

The real original generator and a copied candidate generator were compiled
with nightly-2026-10-22, rustc 1.101.0-nightly (1a2c4797e), for Linux x64.
The copied crate differs only in types/flags.rs. Production files were never
replaced. The captured compiler invocations and hashes identify that copy.

The generator produced matching inventories for **48 definitions**:

- 10 P0 flags and 10 P1 flags: Rights, Fdflags, Fstflags, Lookupflags, Oflags,
  Eventrwflags, Subclockflags, Riflags, Roflags and Sdflags.
- 11 flag definitions from existing Wiggle test documents.
- 17 boundary fixtures: empty, partial and full masks for all four widths,
  plus naming cases. Full-width u64 covers the highest bit and all bits set.

The comparison compiles those actual emitted definitions together, using real
Wiggle. It passed:

| Check | Comparisons/cases |
| --- | ---: |
| Raw-value/API/format snapshots | 14,795 |
| Ordered flag-operation pairs | 4,671,443 |
| Parser/name cases | 1,841 |
| Signed ABI conversions | 14,249 |
| Guest read/write comparisons | 414,260 |

Guest-memory cases use both real Unshared and Shared variants, aligned backing,
exact fits, misalignment, out-of-bounds and u32::MAX offsets, valid/invalid
flags and sentinel byte checks. They compare read results/errors, read-only
effects, write results/errors, little-endian values and exact write footprint.
Shared tests are single-threaded compatibility tests, not a concurrency theorem.
The Wasmtime Ranges runtime branch is not exercised by this standalone suite.

The actual **wasmtime-wasi P1 library also type-checked** with the copied
candidate generator and unchanged root --locked dependencies, including P0
bindings. All 32 registry packages in the isolated review lock match the
production lock. Build logs retain existing cfg(flux)/unused-code warnings and
a review-wrapper jobserver warning; no warning-free build is claimed.

These finite checks are compatibility evidence, not an exhaustive equivalence
proof. No full runtime regression suite, Windows/32-bit-host run, or Flux
invocation was performed for this candidate. It establishes no fd_read proof.

## Evidence and registration after approval

[Inventory](evidence/wiggle-flags-generator-review/inventory.tsv),
[runtime results](evidence/wiggle-flags-generator-review/runtime.log), compiler
invocations, original source and a [complete review archive](evidence/wiggle-flags-generator-review/complete-review.zip)
retain the emitted Rust, logs and harness. [The harness](wiggle_flags_review/README.md)
explains reproduction. Source/patch/archive hashes are in the receipt.

The companion registration patch is also unapplied. It retains all existing
frozen hashes and adds exact baseline hashes for flags.rs, names.rs, types/mod.rs,
p0.rs and the two P0 WITX inputs. It adds an empty annotation registry entry
and one exact runtime replacement. Expected counts after approval/application:
37 frozen inputs, 34 edges, 59 annotations and four cumulative source records.
The unchanged guard still checks exact source reconstruction. CI changes only
watch paths for generator/P0/WITX inputs; checks and proof flags stay unchanged.

After approval, apply both exact patches and run the existing unchanged-Flux
pipeline. Stop and explain any Flux failure before another implementation
change. The ReadBuffer and whole-hostcall proofs remain open.
