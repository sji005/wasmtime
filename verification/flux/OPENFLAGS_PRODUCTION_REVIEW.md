# OpenFlags production workaround — approved and applied

Prepared at `ab44f0eab723a31ac3259f83d08d000af8839873`. **The user approved
the exact patch, including hidden-hook removal. It is now applied and
registered. Ordinary Rust and six production runtime tests passed in run
48540287872; stock Flux then stopped at DescriptorFlags. No completed proof
is claimed. Flux and restrictions remain unchanged.**
The complete one-file patch is [OPENFLAGS_PRODUCTION_REVIEW.patch](OPENFLAGS_PRODUCTION_REVIEW.patch).
[The receipt](OPENFLAGS_PRODUCTION_REVIEW.json) contains its hashes and the
unchanged conversion-source hashes. Only the OpenFlags macro is replaced.

## Reported Flux failure

The actual P1 ReadBuffer positive in [run 48535119556](https://github.com/sji005/wasmtime/actions/runs/48535119556)
reported at filesystem.rs:696:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
    = note: originates in __impl_public_bitflags
error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<OpenFlags as PublicFlags>::Internal`" })
    = note: originates in __impl_public_bitflags_forward
```

The exact [log](evidence/run-48535119556/flux.log) is retained. bitflags 2.11.1
generates an associated-type storage wrapper and table indexing in all().
This draft replaces both mechanisms with concrete storage and the direct
known mask. It follows the earlier approved OpenMode/PathFlags approach.
No new annotation, compiler edit, ignored body, trust or weaker contract is
introduced. There is no new Flux invocation or claim that Flux accepts it.

## Proposed representation

```rust
#[derive(Copy, Clone, PartialEq, Eq)]
pub(crate) struct OpenFlags(usize);

impl OpenFlags {
    pub const CREATE: Self = Self(1);
    pub const DIRECTORY: Self = Self(2);
    pub const EXCLUSIVE: Self = Self(4);
    pub const TRUNCATE: Self = Self(8);
    pub const fn all() -> Self {
        Self(Self::CREATE.0 | Self::DIRECTORY.0 | Self::EXCLUSIVE.0 | Self::TRUNCATE.0)
    }
    pub const fn contains(&self, other: Self) -> bool {
        self.0 & other.0 == other.0
    }
    // All remaining existing operations are included in the complete patch.
}
```

The type remains crate-private, with a private field. The four constants and
mask 15 are unchanged. No external public type, export, WIT type or signature
changes. All conversion implementations and the complete open_at body remain
unchanged; the patch checks that every byte outside the old macro is retained.

## Why file-open behavior stays the same

For each named bit b in {1,2,4,8}, both implementations use the exact equation
`contains(b) == (bits & b == b)` for every usize. Those are all OpenFlags
predicates consumed by open_at, so its branch decisions remain identical.

The table describes the existing decisions when execution reaches the
corresponding check. Earlier errors keep their precedence.

| Flag combination | Existing behavior retained |
| --- | --- |
| CREATE | Select create(true), record creation and write access/OpenMode::WRITE |
| CREATE + EXCLUSIVE | Select create_new(true) instead of create(true) |
| EXCLUSIVE alone | Does not select create_new; the existing code tests it inside the CREATE branch |
| TRUNCATE | Select truncate(true) and write(true), retain write-mode bookkeeping |
| DIRECTORY alone | After a successful host open, a non-directory result becomes NotDirectory |
| DIRECTORY + any of CREATE / EXCLUSIVE / TRUNCATE | Return Invalid at the existing incompatible-flags check |
| Any known combination plus unknown bits | Same named-bit decisions; unknown bits still survive raw retention and relevant set operations |

Descriptor read/write options and path-follow options remain in their existing
position. Unsupported descriptor sync requests still precede the directory
combination check. Preopen write restrictions are checked after that check
and before host open. Host errors, File/Dir construction, the platform-specific
directory/write branch and task/await behavior are untouched. No memory or
fuel operation changes.

## Each affected component and compatibility boundary

| Component | Preserved behavior / review boundary |
| --- | --- |
| P1 conversion | From<Oflags> maps CREAT/DIRECTORY/EXCL/TRUNC to the same four constants using empty and \|=. No conversion source change. |
| P2 async conversion | From<types::OpenFlags> in p2/host/filesystem.rs retains the same four named-bit mappings. |
| P2 sync bridge | The sync-to-async generated OpenFlags conversion remains unchanged before the shared filesystem conversion. |
| P3 conversion | From<types::OpenFlags> in p3/filesystem/mod.rs retains the same mapping to the shared crate-private type. P3 was inspected for compatibility, not added to the initial fd_read theorem. |
| Host options and result handling | Entire filesystem open_at body is unchanged; options, validation, permission, host-open and result branches keep their order. |
| Storage / derives | Concrete usize newtype; Copy, Clone, PartialEq, Eq and structural constant patterns retained. Both types use repr(Rust); size/alignment with usize compile on 32/64-bit targets. No stable ABI or transmute guarantee is asserted. |
| Raw construction | empty=0, all=15; bits and from_bits_retain keep all bits; from_bits rejects bits outside mask 15; from_bits_truncate(x)=x&15. E.g. from_bits(16)=None, truncate(31)=15, retain(31)=31. |
| Predicates and set operations | is_all includes every known bit even with unknown bits present. contains/intersects preserve raw-bit behavior; intersection=a&b, union=a\|b, difference=a&!b, symmetric_difference=a^b, complement=(!a)&15. No restriction to representable values 0..15 is introduced. |
| Mutation and operators | insert, remove, toggle, set; \|, &, ^, -, ! and assignment forms retain semantics. Difference/remove keep raw-bit subtraction rather than using the truncated flags complement. |
| Named/generic API | from_name recognizes exactly CREATE, DIRECTORY, EXCLUSIVE, TRUNCATE. bitflags::Flags<Bits=usize>, its FLAGS table/order and trait defaults remain. |
| Iteration / collection | Same const iter/iter_names, exact Iter<OpenFlags>/IterNames<OpenFlags> types, IntoIterator, Extend and FromIterator. Named flags follow definition order; unknown bits are the final iter item or iter_names remaining bits. |
| Formatting | Same Debug tuple/name/unknown-bit output, including alternate Debug; Binary/Octal/LowerHex/UpperHex keep formatter behavior. |
| Other API details | Existing method signatures, constness and must_use annotations retained. No Default, Hash, Ord, Display, FromStr or integer From trait is added. Auto-trait bounds are checked in the comparison. |
| Hidden hook | Proposes removing OpenFlags' bitflags::__private::PublicFlags implementation. That associated-type hook is not the supported Flags API, but direct users of it would lose the interface. No such use exists in Wasmtime; the type is crate-private. Approval for other types does not authorize this removal for OpenFlags. |
| Iterator implementation dependency | Retains the same hidden const iterator constructors used by the existing macro, to preserve constness and exact iterator types. Recheck them on bitflags upgrades. Cargo.toml/Cargo.lock remain unchanged. |
| Other flags | Applied OpenMode/PathFlags implementations and existing DescriptorFlags macro remain unchanged. No DescriptorFlags diagnostic or proof is claimed. |

The raw equations establish the behavior-preservation argument for arbitrary
usize values. Finite testing is regression evidence, not an exhaustive
equivalence proof. Preserving the complete flags interface requires 294
replacement lines instead of the current 14-line macro invocation.

## Completed checks before application

[openflags_api_review.rs](openflags_api_review.rs) compares the exact production
macro with [openflags_proposed.rs](openflags_proposed.rs). The macro text was
checked against the current source. The locked bitflags 2.11.1 archive has
SHA-256 c4512299f36f043ab09a583e57bceb5a5aab7a73db1805848e8fef3c9e8c78b3;
all 42 extracted source files were compared against that archive.

- wasm32-wasip1 differential runtime passed: 339 raw values, 114921 ordered
  pairs, 21 parser/name inputs. It covers all 16 known combinations, unknown
  bits, every individual bit/high bit, alternating masks and usize::MAX.
  Checks include operations/mutations/operators, collections, iteration and
  remaining bits, Flags defaults, parsers/writers and 11 formatter cases.
  Every sampled value also checks each named contains predicate against its
  exact raw-bit equation.
- Native x86_64 metadata compilation/const evaluation passed, including all
  four constants, highest-bit and usize::MAX cases, const methods, exact
  iterator types, structural constant patterns and size/alignment. Native
  runtime comparison was not run.
- Compiler: installed rustc 1.98.0 (88d9e12ae 2026-08-18), not the pinned CI
  nightly. No full production build or Flux invocation on this candidate.
- Patch applicability, unchanged production/configuration, existing source
  guard and clean pinned Flux source checks are recorded in the receipt.

[Runtime output](openflags_api_review-runtime.log) and hashes are retained.
To reproduce, build the checksum-verified bitflags src/lib.rs with rustc
--crate-name bitflags --crate-type rlib --edition 2021; compile the comparison
with --edition 2024 --extern bitflags=<rlib>. Use target wasm32-wasip1 under a
WASI runner, or native --emit metadata for the 64-bit compile/const check.
Neither invokes Flux.

## After approval only

Apply the exact patch and extend the existing cumulative filesystem runtime
record, preserving the prior approved OpenMode/PathFlags replacements and
patch receipts. The empty annotation-registry entry is already present.
Do not change frozen hashes, guard logic, compiler, flags, contracts or trust.
Then rerun the production Rust/runtime and stock-Flux gate. Stop and explain
any Flux failure before another implementation change. DescriptorFlags may
independently encounter the same macro limitation; it is outside this patch.
ReadBuffer and the complete fd_read theorem remain unverified.
