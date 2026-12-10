# PathFlags production workaround — approved and applied

Prepared at `1c86740159daa936fbeecbd8e950b354c17c0d15`. **The user approved
this exact patch, including hidden-hook removal. It is applied and registered;
ordinary Rust and six production runtime tests passed in run 48535119556.
Stock Flux then stopped at OpenFlags; no completed proof is claimed.
Flux and restrictions remain unchanged.**
The exact one-file change is [PATHFLAGS_PRODUCTION_REVIEW.patch](PATHFLAGS_PRODUCTION_REVIEW.patch).
[The receipt](PATHFLAGS_PRODUCTION_REVIEW.json) records its source, dependency
and patch hashes. Only the PathFlags macro invocation would be replaced.

## Failure addressed

The actual P1 ReadBuffer positive in [run 48532259866](https://github.com/sji005/wasmtime/actions/runs/48532259866)
reported at filesystem.rs:413:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
    = note: originates in __impl_public_bitflags
error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<PathFlags as PublicFlags>::Internal`" })
    = note: originates in __impl_public_bitflags_forward
```

[The archived diagnostic](evidence/run-48532259866/flux.log) remains the
evidence. bitflags 2.11.1 generates an associated-type storage wrapper and
table indexing in all(); the proposal replaces these mechanisms with concrete
usize storage and a direct known mask. It follows the approved OpenMode
approach, specialized to one bit. Annotations, compiler changes, new trust,
ignored bodies or weaker contracts are not introduced. No new Flux run was
made for this draft, and acceptance by stock Flux is not established.

## Representation and path behavior

The central code is:

```rust
#[derive(Copy, Clone, PartialEq, Eq)]
pub(crate) struct PathFlags(usize);

impl PathFlags {
    pub const SYMLINK_FOLLOW: Self = Self(0b1);
    pub const fn all() -> Self { Self(Self::SYMLINK_FOLLOW.0) }
    pub const fn contains(&self, other: Self) -> bool {
        self.0 & other.0 == other.0
    }
    // Complete API is included in the patch.
}
```

The type stays crate-private and its field stays private. No external public
type, export, method signature or caller changes. P1's existing conversion
from Lookupflags continues to return SYMLINK_FOLLOW or empty. All existing
filesystem code remains byte-for-byte unchanged outside the macro replacement.

The exact predicate used by callers is unchanged for every usize value:
`contains(SYMLINK_FOLLOW) == (bits & 1 == 1)`. Thus:

| Stored bits | stat_at / set_times_at / open_at / metadata_hash_at | link_at follow-bit check |
| --- | --- | --- |
| 0 | Keep existing no-follow behavior | Does not reject for the follow bit |
| 1 | Keep existing follow behavior | Returns Invalid at the existing follow-bit check |
| 2 (unknown bit) | Keep existing no-follow behavior | Does not reject for the follow bit |
| 3 (follow plus unknown bit) | Keep existing follow behavior | Returns Invalid at the existing follow-bit check |

Other permission/error checks and host operations keep their existing order.
For example, link_at checks directory permissions before inspecting this bit;
the patch does not move that check. No guest memory, scheduling, I/O or fuel
operation changes. This is a crate-checking dependency of fd_read, not a new
payload-pointer or memory-capacity representation.

## Every component of the replacement

| Component | Preserved behavior |
| --- | --- |
| Storage and derives | Private usize field, crate-private type, Copy, Clone, PartialEq, Eq and structural constant patterns. Both old and proposed types use repr(Rust); size and alignment with usize compile on both tested targets. No stable ABI or transmute guarantee is asserted. |
| Constant / known mask | SYMLINK_FOLLOW=1, empty=0, all=1. all no longer indexes FLAGS. |
| Raw constructors | bits returns the complete value; from_bits accepts only 0 or 1; from_bits_truncate(x)=x&1; from_bits_retain(x)=x. Unknown bits remain representable, rather than coercing the type to a boolean. |
| Predicates | is_empty tests zero; is_all tests inclusion of bit 1 even with unknown bits present. contains and intersects retain their full raw-bit equations. |
| Value operations | intersection=a&b, union=a\|b, difference=a&!b, symmetric_difference=a^b, complement=(!a)&1. Existing constness and must_use attributes remain. Difference and remove do not use the truncated flags complement. |
| Mutation / operators | insert, remove, toggle, set; \|, &, ^, -, ! and their assignment forms retain their existing raw-bit meanings. |
| Named lookup / Flags | Exact name SYMLINK_FOLLOW; bitflags::Flags<Bits=usize> with the same one-entry FLAGS table and trait defaults. Other names remain unrecognized. |
| Iteration / collection | Same const iter and iter_names, exact Iter<PathFlags>/IterNames<PathFlags> return types, IntoIterator, Extend and FromIterator. Unknown bits remain a final iter item, or remaining() bits for iter_names. |
| Formatting | Same Binary/Octal/LowerHex/UpperHex and formatter options. Debug retains PathFlags(0x0), PathFlags(SYMLINK_FOLLOW), unknown-bit hex output and alternate tuple formatting. |
| API boundaries | Existing method signatures/constness retained. No new Default, Hash, Ord, Display, FromStr or integer From implementation. Send/Sync/Unpin and unwind trait bounds compile in the comparison. |
| Unchanged surroundings | Applied OpenMode workaround, OpenFlags, DescriptorFlags, P1 conversion/callers, and every other filesystem method stay unchanged. |

These equations explain preservation for arbitrary usize values. The finite
differential test below is regression evidence, not an exhaustive equivalence
proof. The complete replacement is 282 lines in place of the nine-line macro;
retaining the entire existing flags interface accounts for the explicit code.

## Hidden implementation hooks

This draft **removes PathFlags' hidden bitflags::__private::PublicFlags
implementation**. That hook supplies the associated type implicated in the
crash. A caller naming that hidden trait/associated type would lose that
interface. PathFlags is crate-private and no such use exists in Wasmtime;
the supported bitflags::Flags interface is retained. Removal is part of this
new proposal and requires approval separately from OpenMode's prior approval.

As with OpenMode, preserving exact iterator types and const methods uses the
same hidden Iter::__private_const_new and IterNames::__private_const_new
constructors as the current macro. This remains a dependency on the pinned
bitflags implementation and should be rechecked when upgrading it. Cargo.toml
and Cargo.lock are unchanged.

## Validation completed before application

[pathflags_api_review.rs](pathflags_api_review.rs) compares the actual current
macro against [pathflags_proposed.rs](pathflags_proposed.rs). The original
macro text was checked exactly against production. The bitflags 2.11.1
archive matches Cargo.lock SHA-256
`c4512299f36f043ab09a583e57bceb5a5aab7a73db1805848e8fef3c9e8c78b3`;
all 42 extracted dependency source files were compared with the archive.

- wasm32-wasip1 runtime comparison passed: 339 raw values, 114,921 ordered
  pairs and 15 parser/name inputs. It covers all inherent operations, operator
  and mutation forms, collection, exact iterator types/order/remaining bits,
  Flags/default methods, parser/writer behavior and 11 formatter cases. It
  also checks the callers' predicate against bits&1==1 for every sampled value.
- The sample includes 0..255, every single bit, complemented bit masks,
  high-bit/unknown-bit cases, alternating masks and usize::MAX.
- Native x86_64-pc-windows-msvc metadata compilation and const evaluation
  passed, including usize::MAX and the highest bit, method constness,
  structural patterns and size/alignment. Native runtime comparison was not run.
- Compiler: installed rustc 1.98.0 (88d9e12ae 2026-08-18), rather than the pinned
  CI nightly. No full Wasmtime build, production Flux check or new proof claim.
- Patch applicability, the existing source guard and unchanged production/
  compiler checks are recorded in the receipt. No production patch was applied.

The [runtime output](pathflags_api_review-runtime.log) and hashes are retained.
To reproduce, build the checksum-verified bitflags src/lib.rs with rustc
--crate-name bitflags --crate-type rlib --edition 2021, then compile the
comparison with --edition 2024 --extern bitflags=<rlib>. Target wasm32-wasip1
for a WASI runner; use native --emit metadata for the 64-bit compile/const check.
Neither check uses Flux.

## After approval only

Apply the exact reviewed production patch. Extend the existing cumulative
filesystem.rs runtime-change record, retaining the prior OpenMode patch
receipt and exact baseline reconstruction; the approved empty annotation
registry entry is already present. Do not change frozen source hashes, guard
logic, compiler identity, flags, contracts or trust.

Rerun the full production Rust/runtime checks and stock-Flux gate. Any Flux
failure requires a stop and explanation before another code change.
OpenFlags and DescriptorFlags retain the same macro pattern and may encounter
the same limitation later; neither is changed or reported verified by this
proposal. All ReadBuffer and whole-fd_read proof gaps remain open.
