# Execution checkpoint

## Scope reaffirmed: full path, memory isolation only

The user explicitly wants memory isolation only. Stop extending independent
functional selection/fuel/cursor properties. Retain the auxiliary guarantees
already checked and all controls; continue only the origin/complete-width/bounds
and confinement obligations through fd_read, while preserving runtime behavior.

The byte-write/copy-back component now checks six exact production bodies:
write_unshared_bytes, copy_from_bytes_at, GuestMemory::write, u32::write,
as_slice_mut_at and validate_range. Four ordinary-Rust-valid spatial mutations
are rejected by Flux: an extra copied byte, a shifted source, a shifted
destination and validating an empty destination before a nonempty copy.
Eight runtime regressions pass, including old/new integer writes and byte-copy
footprints/error ordering. These checks cover actual sinks; the async caller,
generated result-store callsite and whole WAVE-derived effects argument remain
open. No Flux, proof-flag or trust change was made. See
`evidence/local-byte-write-checkpoint/receipt.json`.

Since the typed-reader checkpoint, exact conditional pointer displacement and
Iovec layout consistency checked with annotations only; an eighth pointer
mutation (ignoring displacement) was rejected. Declaration-only ResourceTable
metadata now permits checking the original selector and its two fuel support
methods plus ReadBuffer::new: four actual bodies, four constraints, zero ignored,
with tracing statics separately counted. This is not a first-selection or fuel
accounting theorem. The type declaration was included token-for-token at its
original lexical scope, without changing its API/fields/methods or adding trust.
Five scope-guard tests cover the exact logical declaration and baseline absence
of newly created files. The unrelated table-method diagnostic remains open.

The actual synchronous worker read/truncate work is extracted with allocation
before dispatch and owned capture/error conversion retained in the closure.
Its buffer-length contract and original Unix adapter check (two bodies, two
constraints), using the unchanged, already accepted T-VEC definitions now loaded
once by the primitive package. The prior sequential model and extra-byte control
still pass. Scheduling/result forwarding and caller composition remain separate.

A portability review found the draft byte-read branch could change 32-bit
overflow behavior. It is now gated to 64-bit hosts; the exact original typed/
atomic path remains on 32-bit hosts and for shared memory. This is a production
behavior-preservation correction, with no change to the agreed Linux x86-64
proof target. Current source scope: 40 inputs, 37 edges, 89 attributes and ten
cumulative runtime source records. All full-hostcall claims remain open.

## Actual typed reads and generated Iovec methods checked

The original generated P1 `Iovec::{read, guest_size, guest_align}` check passes.
Exact timings show those three methods plus 2522 tracing initializers, not 2525
verified methods. The root has zero ignored functions; all other unselected
bodies remain unverified. Size 8/alignment 4 are checked detached contracts.
Selector/caller and whole-hostcall composition remain open. Evidence is at
`evidence/local-typed-read-checkpoint/receipt.json` and its hashed ZIP.

The first typed-read attempt could not show that the validated typed slice
contained an element. An annotation-only exact-length proposal then reached
`MemoryRanges::data`, whose immutable raw-slice length could not be established
with the fixed existing specs. Both failed proposals were withdrawn after their
diagnostics were saved; they are not assumed by any retained proof.

The applied production workaround copies unshared integer bytes into a local
array using the pinned pointer-copy rule and then decodes little endian. The
original shared atomic path is retained. Bounds precede alignment checks, and
public tuple APIs, record/guest ABI and existing error behavior are preserved.
A checked MemoryRanges pointer accessor forwards the same approved allocation
witness and exports derived non-nullness/nonnegative extent. No trusted
observation was added. Typed-reader contracts explicitly state the already
agreed unshared theorem domain; shared runtime behavior remains present.

Actual byte-copy/u32 bodies check and four Rust-valid spatial mutations are
refinement-rejected. Five VM forwarding/accessor methods check with the same
four existing trusted observations, plus four known static initializers. Six
actual Wiggle runtime regressions pass, including 78144 comparisons between
unshared reads and the retained shared atomics across eight integer widths,
base alignment, truncated ranges and error order. The generated-reader and
retained ReadBuffer coverage guards pass eleven regression tests. Current scope:
38 inputs, 37 inspected edges, 82 attributes, eight runtime source records.
Flux remains unchanged.

Next is exact checked pointer displacement for Iovec stride/field addresses.
Original selector context metadata still needs integration: selecting
ResourceTable by name included unrelated methods and reproduced recorded
cast/bounds/counter limitations. That run is not a table proof. The worker,
copy-back, async composition, final result store and effect framing remain open.

## Named pointer storage applied; production proof pending

The next original dependency check failed at `GuestPtr<[T]>::as_ptr`: Flux
cannot project field 0 from the associated `Pointee::Pointer` sort. Exact
diagnostics are in `evidence/local-selector-associated-tuple/`. An isolated
named-storage design passed and rejected five Rust-valid semantic mutations
with stock Flux. Those checks do not establish a production theorem.

The behavior-preserving production refactor is applied and registered in
POINTER_STORAGE_PRODUCTION_REFACTOR.patch. The public tuple constructor/offset,
default type spelling, casts, scalar/slice/string sizes, alignment, auto traits
and iterator overflow behavior were compared against the previous production
bodies: both passed 324 offset/length pairs and 144 iterator cases. The actual
Wiggle regression suite and production Flux retry are in progress. Details and
the remaining generic tuple limitation are in POINTER_STORAGE_REVIEW.md.
The independent actual production component retry now passes exact coverage of
18 bodies, zero ignored bodies, and seven Rust-valid refinement rejections.
Explicit equivalent type arguments were required in array methods and iterator/
arithmetic outputs because Flux does not normalize the defaulted associated
storage type during structural comparison. Ordinary old/new compatibility was
rerun successfully after those changes. The original selector progressed to a
missing imported Pointee implementation; its metadata is being included now.
Current source guard passes 38 inputs / 34 edges / 76 attributes / six cumulative
runtime records. Flux source is clean at the pinned revision. No added trust,
ignored body, weaker overflow setting or raw dereference permission is used.

## Autonomous selector integration in progress; local checker identity validated

The exact CI checker/standard artifacts were exported in run 48573294743,
artifact 16417633050, and installed locally without overwriting or rebuilding
them. All 12 identities, six guard controls, Fixpoint source-build provenance
and local M0 positive/negative controls passed. Flux source remains unchanged.
The original selector's initial default-contract probe succeeded; this is only
feasibility evidence. Actual selector postconditions are still in progress.

Integration found missing imported refinement metadata, a crate-wide logical
attribute triggering Rust's macro-export absolute-path lint, the known pagemap
Categories bitflags associated-storage ICE, an excluded enum declaration, and
the known source-position selector AST-lowering crash. Exact diagnostic files
are retained under evidence/local-selector-*. No restriction or trust was relaxed.

The existing VM logical declaration was moved unchanged onto a private unit
constant, with an exact allowlist and rejection controls. Categories now uses
equivalent transparent u64 storage; native old/new comparison passed 689 values,
474721 operation pairs and 21 text cases plus const/traits/layout checks. Custom
Debug/Display and ioctl callers are unchanged. These are compatibility checks,
not a pagemap/kernel or whole-hostcall proof. Both exact source patches are
registered. The new memory-kind predicate failed through matches!; exhaustive
equivalent cases now check (one body, three constraints) and expose GuestMemory
metadata without using the crashing position selector. The full selector check
is still running. New input scope: 38 files, 34 edges, 62 attributes, six runtime
source records; original controls and strict proof flags retained.

## Autonomous continuation authorized; production review before minimal refactors

The user now authorizes continued work without per-failure approval, including
minimal behavior-preserving helpers/accessors/representation changes when
annotations are insufficient. Flux, strict restrictions and trust stay unchanged.
The existing scheduling boundary may forward verified callback results; it does
not verify callback bodies, capture discipline or guest effects. First target:
original first_non_empty_iovec_parts, then typed copy and direct/worker/stdin
caller composition. Preserve all existing controls and record actual proofs,
models, capability gaps and runtime changes separately. A complete report is
required at the end; no complete fd_read theorem is currently established.

## Annotation-only strengthening passed; all scheduled baseline gates green

Run 48567978456 (job 149227899136) succeeded on
31dd0756d55386b570e75b9621e3b20b15109da6. The sole production-source edit
was the approved helper postcondition conjunction, registered exactly in
annotations.json. Runtime code, Flux, all old guarantees, proof flags, trust,
selectors and mutation tests remain unchanged. Source scope passes 37 frozen
inputs / 34 edges / 59 attributes / four cumulative runtime records.

Eight coverage controls, 12 checker/standard identities, six identity controls,
M0/primitive/constructor controls and all six production runtime tests passed.
Actual ReadBuffer new/len/prefix passed with exact coverage; all five Rust-valid
semantic mutations were rejected. VM forwarding/validator and its five controls,
the transformed worker/control, and original range/three controls passed.

The slice-backed accessor now checks four production bodies, 14 constraints.
The Wasmtime-enabled no-std accessor checks four Wiggle bodies, 15 constraints,
with four selected Wasmtime forwarding bodies rechecked under the accepted
VM contract; its extra-byte, skipped-validation and wrong-exact-length mutations
are ordinary-Rust valid and refinement-rejected. The prior wrapper result
failure L18 is closed relative to these contracts/configurations. Iovec metadata
and supplied allocation-extent isolated controls passed as well.

The final capability probes retain the known whole-associated-tuple no-field /
mismatched-sort diagnostics (L10/L11). They are expected open capabilities,
not successful exact GuestPtr identity proofs. Concrete tuple control passed
and its swapped-components mutation was rejected. No new unexpected failure.

This is a green baseline pipeline, not a whole fd_read theorem. Original
metadata-to-ReadBuffer selection, typed copy-back and direct/async caller
composition, final result store and effect/error framing remain open. No new
annotation/runtime/compiler change followed the run; only evidence/docs.
Full artifact, reports, logs, invocations and identity are in
evidence/run-48567978456; archive SHA-256:
7760fc85f6940acbc153dcbf63c5abd517b45558b4ad695c798184c7e7df1888.

## Approved accessor annotation strengthening applied; verification pending

The user approved adding the legacy result relation as a conjunction to
as_slice_mut_at's existing postcondition. The exact reviewed annotation and
its annotations.json entry are applied. The old result predicate, exact length,
extent bound and legacy wrapper contract are retained. Runtime bodies, public
signatures, guest ABI, Flux, proof restrictions, trust, selectors and all mutation
tests remain unchanged. Rerun the existing gates and stop on any new failure
before further implementation or annotation changes.

## ReadBuffer and five mutations passed; stopped at accessor result contract

Run 48564582171 tested dd72c4f13ad08cd5b147130a2f0801aeda3a337b.
The approved harness checks exactly new/len/prefix once each; all five original
semantic mutations compiled in ordinary Rust and failed with E0999 refinements.
ReadBuffer's three production method contracts are now checked with stock Flux.
No metadata-to-field identity, typed copy-back, async caller or whole-hostcall
proof follows. Production, compiler, restrictions and trust remain unchanged.

Source scope (37/34/59/four), eight coverage tests, 12 artifact identities,
guard controls and six runtime tests passed. VM forwarding/validator plus five
mutations passed under the existing no-std VM boundary. The transformed
sequential worker/control and original Wiggle range/three mutation checks passed.

The actual slice-backed accessor positive then failed at lib.rs:166:38:
E0999 refinement type error, a postcondition cannot be proved, pointing to the
legacy wrapper's `m.kind != 2 => present == (m.kind == 0)` result relation.
Ordinary Rust passed; Flux exited 101 with no crash. This aborted accessor check
does not establish its four selected bodies. All later steps were skipped.
Stopped: no implementation/annotation/harness changes after this diagnostic.
ACCESSOR_RESULT_CONTRACT_REVIEW.md records the exact error and an unapplied
annotation-only strengthening of the helper's postcondition, retaining all
current guarantees and runtime code. Evidence: evidence/run-48564582171.

## Approved exact-method coverage harness applied; verification pending

The user approved replacing the aggregate-three shortcut with exact per-item
ReadBuffer coverage. The positive now requires new/len/prefix once each,
rejects every other non-tracing body path, separately counts __CALLSITE/META
entries without deduplicating them, requires zero ignored functions and checks
function/static totals against the stock summary. Old timing output is removed
before each Flux invocation so a missing fresh artifact fails closed.
All five semantic mutations and rejection requirements remain unchanged.
Eight local unittest cases (including missing-each-method and counter controls)
pass on the actual pinned-Flux diagnostic artifact. CI runs these controls too.
Flux, production code, strict proof flags, contracts, selectors, trust and source
registries are unchanged. Actual positive/mutation and later verification pending;
stop and explain any failure before further implementation changes.

## Timing retry completed; exact ReadBuffer methods identified; guard unchanged

Run 48561509878 tested 59a55cb2bd3d175c3b197e8b58aff291902b4b62.
The Flux invocation differs from run 48559585070 only by -Ftimings=on.
Production, compiler, selectors, restrictions, trust and coverage guard are
unchanged. Source scope, 12 identities, controls and six production runtime
tests passed again. Ordinary Rust and Flux both exited zero; the guard still
rejects 2525 checked versus its expected three. All mutations/later gates skipped.

Per-item timings contain exactly one entry each for p1::ReadBuffer::{new,len,
prefix}. All other 2522 entries are tracing __CALLSITE (1261) and nested META
(1261) static initializers. There are no other body names. Their counters mix
with method checks; duplicate macro display paths must not be deduplicated.
No accepted ReadBuffer gate yet. Evidence is in evidence/run-48561509878;
READBUFFER_COVERAGE_REVIEW.md records the complete diagnosis and unapplied
proposal for exact-method coverage accounting. Only evidence/docs followed;
report before any further code or coverage changes.

## Authorized per-item timing diagnostic retry pending

The user approved adding the stock -Ftimings=on diagnostic flag for ReadBuffer.
Only check_read_buffer.py's timing opt-in/report metadata and probe_original.py's
conditional diagnostic flag append changed. Production, compiler, contracts,
trust, selectors, strict proof flags and the exact-three-checked coverage guard
are unchanged. The source guard still passes 37 inputs / 34 edges / 59 attributes
/ four runtime records. Run the diagnostic, retain exact per-item timing evidence,
then report before any further implementation or coverage changes.

## Wiggle generator runtime checks passed; ReadBuffer coverage guard stopped

Run 48559585070 tested a676f04b174d891ff87d6e71eca6ebe0c338d399.
Both approved generator patches are applied. Source scope, unchanged checker
identity and guard controls passed. All four production Wiggle and two generated
P1 runtime tests passed. Ordinary Rust and Flux both exited zero for the actual
ReadBuffer positive. The former generated flags errors are absent.

Flux reported 3991 functions processed: 2525 checked; 3988 trusted; 0 ignored.
The exact-three-checked coverage guard rejected this summary. Reading the clean
pinned checker shows that checked includes static initializers, while processed
and trusted count functions. The three-function difference is consistent with
the intended methods, but exact identities remain unenumerated. No accepted
ReadBuffer proof: five mutations and all later steps were skipped. Implementation
and proof work stopped; only read-only diagnosis and evidence/docs followed.
READBUFFER_COVERAGE_REVIEW.md proposes an unapplied timings-only diagnostic rerun,
keeping the current coverage guard intact. Flux, trust, restrictions and coverage
logic remain unchanged. Archive/logs/identity are in evidence/run-48559585070.

## Approved Wiggle generator patches applied; verification pending

The user approved both exact reviewed patches, including removal of the
hidden PublicFlags hooks for generated WITX flags. The production patch
SHA-256 is b26e11b43a9af1f4d9af0909016644a1d8112d6908ce59a65616381cff96d1d6;
the registration patch is
32bda670f4a7e9d464933ca95c814df892c4626e7eb892c6b698ff1b5fff65b9.
Both applied without modification. The source guard passes with 37 frozen
inputs, 34 edges, 59 annotations and four cumulative runtime source records.
Flux source is clean at b68c177c5ace7cb3644fdeea140dc5d18669c6cc.
Proof restrictions, trust, contracts and checker logic remain unchanged.
Production runtime checks and stock-Flux verification are pending. Stop on
any unexpected Flux failure before further implementation changes.

## Wiggle flags generator workaround prepared; production unchanged

WIGGLE_FLAGS_GENERATOR_PRODUCTION_REVIEW.md records an exact unapplied
production generator patch plus an unapplied registration/CI-path companion.
Concrete integer flag storage and direct masks replace only the emitted
bitflags block. Naming/value construction and the entire Display, conversion
and GuestType suffix remain byte-for-byte unchanged. Supported public API and
guest ABI are retained; hidden PublicFlags hooks would be removed for public
WITX-generated flags and require separate approval.

Real original and copied-candidate generators compiled with the pinned
ordinary Rust nightly and emitted matching inventories of 48 definitions:
20 WASI P0/P1, 11 existing test and 17 boundary types across all four unsigned
widths. Native comparison passed 4671443 ordered pairs, 14249 signed ABI
cases and 414260 real unshared/shared guest read/write comparisons. Shared
cases are single-threaded. The actual P1 library type-check with the copied
candidate also passed using unchanged --locked production dependencies.
No Flux invocation, full runtime regression suite or hostcall proof occurred.

Review artifacts/evidence only: production, compiler, specs, flags, contracts,
trust and actual source registries remain unchanged. The companion would
freeze six extra inputs and register the exact edit, keeping guard logic and
59 annotations unchanged. Approval to apply both patches is pending.
Both patches pass git apply --check. The actual unchanged source guard passes
with 31 inputs, 34 edges, 59 attributes and three cumulative records. Flux
source remains clean at the pinned revision; no Flux invocation occurred.

## DescriptorFlags runtime checks passed; stopped at generated P0 Rights failure

[Run 48547980431](https://github.com/sji005/wasmtime/actions/runs/48547980431)
tested source 003311e2a6d386c3eb87658d28ae7f0b9fc0f6d3 with all four exact
approved filesystem flag replacements. Source scope passed: 31 frozen inputs,
34 edges, 59 attributes and three cumulative records. Driver and 11 standard
artifacts matched the pinned identity; six guard controls, M0, primitive
loading and constructor controls passed. All four production Wiggle and both
generated P1 runtime tests passed. The actual P1 library compiled as ordinary
Rust for the ReadBuffer positive.

Flux then failed in Rights emitted by wiggle::from_witx! at p0.rs:26:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<Rights as PublicFlags>::Internal`" })
```

The same bitflags mechanisms now arise in generated bindings. The former
DescriptorFlags error is absent, but this aborted invocation establishes no
completed DescriptorFlags or ReadBuffer proof. The positive exits 101; all
five mutations and subsequent verification were skipped. Implementation work
stopped; only evidence/review documentation followed. Flux and restrictions
remain unchanged.

lib.rs includes p0 under the existing p1 feature. Its public Rights has WITX
representation u64. crates/wiggle/generate/src/types/flags.rs emits bitflags
plus Display, integer conversions and GuestType code. A production generator
remedy needs separate public API/guest-ABI review; no feature exclusion,
generator edit or trust/ignore workaround was adopted.

Artifact 16407676355 and exact logs/invocations/identity/report records are
retained in evidence/run-48547980431. Archive SHA-256:
`9c905a0f83dffe404a73117384d1d84bb5adbde93a57da0aaab91d030acee292`.
GENERATED_FLAGS_FAILURE_REVIEW.md records the broader unapplied proposal.

## Approved DescriptorFlags patch applied; verification pending

The user approved the exact DESCRIPTORFLAGS_PRODUCTION_REVIEW.patch,
including removal of its hidden PublicFlags hook. The unchanged SHA-256 is
37fabf14ddc014b54c0ebfb1d8734d0e0ad64a6fa030082a84755aedb9e2273c.
It is applied exactly. The cumulative filesystem source record retains all
earlier approved OpenMode/PathFlags/OpenFlags replacements and patch receipts
and adds only the approved DescriptorFlags replacement. All reviewed caller
hashes still match. No annotation, trust, compiler, contract, specification,
proof flag, workflow or source-guard logic change was made. Production runtime
and stock-Flux verification are pending; stop on any Flux failure before
another implementation change.

## DescriptorFlags workaround prepared for review; not applied

DESCRIPTORFLAGS_PRODUCTION_REVIEW.md and its exact patch propose replacing
only the DescriptorFlags macro with concrete usize storage, direct mask 63
and the complete existing flags interface. All six constants, raw unknown
bits, constness, operators, Flags, iteration and formatting are preserved.
Status adapters, P1/P2/P3 conversions, shared descriptor reporting and open_at
are unchanged. The hidden PublicFlags hook would be removed, requiring
separate approval; exact const iterator constructors remain a dependency.

The isolated comparison against checksum-verified bitflags 2.11.1 passed:
339 raw values, 114921 ordered pairs and 22 parser/name cases, including all
64 known-bit combinations. Native x86_64 metadata/const checks also passed;
no native runtime, production build, host filesystem test or Flux invocation.
Only review artifacts/docs changed. Production, runtime manifests, compiler,
restrictions, contracts, trust and source-guard logic remain unchanged.
Patch applicability and the unchanged source guard passed. Flux source is
clean at the pinned revision. The DescriptorFlags patch remains unapplied.

## OpenFlags runtime checks passed; stopped at stock-Flux DescriptorFlags failure

[Run 48540287872](https://github.com/sji005/wasmtime/actions/runs/48540287872)
tested source 3455ae400ac62d935a25db75e0d39f9536e5ce09 with the exact approved
OpenFlags patch. Source scope passed: 31 frozen inputs, 34 edges, 59 attributes
and three cumulative source records. The pinned driver and 11 standard
artifacts matched; all six identity guard controls were rejected. M0, external
primitive loading and slice-constructor controls passed. All four production
Wiggle tests and both generated P1 runtime tests passed. The real P1 library
also compiled as ordinary Rust for the ReadBuffer positive.

The first production Flux positive failed at filesystem.rs:991 in the next
bitflags declaration, DescriptorFlags:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<DescriptorFlags as PublicFlags>::Internal`" })
```

The bounds obligation originates in __impl_public_bitflags; the ICE originates
in __impl_public_bitflags_forward. The macro mechanisms repeat L12-L14.
The former OpenFlags diagnostic is absent, but the aborted invocation gives
no completed OpenFlags or ReadBuffer proof. The positive exits 101; all five
semantic mutation cases and every later verification step were skipped.
Implementation work stopped immediately. Only evidence/review documentation
followed; Flux, restrictions, contracts and trust remain unchanged.

Artifact 16404225044 and selected exact logs/invocations/identity/report
records are retained in evidence/run-48540287872. Archive SHA-256:
`7d9f4f3e3e9b8cbce381e664ec88f68751f8d4f4a990cca372f21731409a730a`.
DESCRIPTORFLAGS_FAILURE_REVIEW.md records the component and a proposed
mask-63 production representation. No DescriptorFlags patch is applied or
verified; the next runtime repair requires separate review.

## Approved OpenFlags production patch applied; verification pending

The user approved the exact OPENFLAGS_PRODUCTION_REVIEW.patch, including
removal of its hidden PublicFlags hook. Its unchanged SHA-256 is
561f4defded0f0b90ee5ae76900b6da038f59ec408a3066429bd0a0dcd455019.
It is applied exactly. The existing cumulative filesystem.rs source record
retains the OpenMode/PathFlags replacements and patch receipts and adds the
approved OpenFlags replacement. Conversion sources and open_at are unchanged.
No annotation, trust, compiler, specification, proof flag, workflow or guard
logic change was made. Production runtime and stock-Flux verification are
pending. Stop and explain any Flux failure before another implementation edit.

## OpenFlags workaround prepared for review; not applied

OPENFLAGS_PRODUCTION_REVIEW.md and its exact patch propose replacing only the
OpenFlags macro with concrete usize storage, mask 15 and the complete existing
flags interface. CREATE=1, DIRECTORY=2, EXCLUSIVE=4, TRUNCATE=8 and all raw-bit
predicates remain unchanged. All P1/P2/P3 conversions and open_at decisions,
error precedence and host operations stay unchanged. The hidden PublicFlags
hook would be removed; exact const iterator constructors remain a dependency.
The user has not approved applying this OpenFlags patch.

The isolated comparison against checksum-verified bitflags 2.11.1 passed:
339 raw values, 114921 ordered pairs, 21 parser/name cases on wasm32; native
x86_64 metadata/const checks also passed. No native runtime, full pinned
production build or Flux check was run. Production sources, runtime manifests,
compiler, proof flags, contracts, trust and guard logic remain unchanged.
Patch applicability and the unchanged source guard passed. Flux source is
clean at the pinned revision. Only review artifacts/docs changed.

## PathFlags runtime checks passed; stopped at stock-Flux OpenFlags failure

[Run 48535119556](https://github.com/sji005/wasmtime/actions/runs/48535119556)
tested source 12936c5cc8213f3f208f58598dc3ff97a9d0b004 with the exact approved
PathFlags patch and cumulative source registration. Source scope passed:
31 frozen inputs, 34 edges, 59 attributes and three cumulative runtime records.
Identity controls matched the unchanged driver and 11 standard artifacts and
rejected all six guard mutations. M0, external primitive loading and existing
slice-constructor controls passed. All four production Wiggle tests and both
generated P1 runtime tests passed. The actual P1 library also compiled as
ordinary Rust for the ReadBuffer positive gate.

The first production Flux positive then failed at filesystem.rs:696, in the
next bitflags declaration, OpenFlags:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<OpenFlags as PublicFlags>::Internal`" })
```

The bounds diagnostic originates in __impl_public_bitflags; the ICE originates
in __impl_public_bitflags_forward. This repeats the L12/L13 macro mechanisms
on OpenFlags. The earlier PathFlags diagnostic is absent, but the aborted
invocation supplies no completed PathFlags or ReadBuffer proof. The positive
exits 101. All five mutation cases and subsequent verification steps were
skipped. Implementation work stopped immediately; only evidence and review
documentation followed. Flux, proof flags, contracts and trust are unchanged.

Complete artifact 16398789955 and selected exact invocation/identity/log/report
files are retained under evidence/run-48535119556. Archive SHA-256:
`e573b9d1f3c9c47c07707cc0f4978bc2ec46408bb0306741a11eb5ba1c20e402`.
OPENFLAGS_FAILURE_REVIEW.md records the component and an unapplied mask-15
production representation proposal. Another production repair needs review.

## Approved PathFlags production patch applied; verification pending

The user approved the exact PATHFLAGS_PRODUCTION_REVIEW.patch, including
removal of its hidden PublicFlags hook. The unchanged reviewed SHA-256 is
bd2d62060713b73f867955cd5a857710bdee387a32e9e7f1ab4a6612033d3aca.
The patch is applied exactly; filesystem.rs now has explicit OpenMode and
PathFlags implementations. Its cumulative runtime-change record preserves
the prior OpenMode replacement and reviewed patch receipt, and adds only
the approved PathFlags replacement. No new annotation, trust, compiler,
proof flag, specification, workflow or source-guard logic change was made.
Production runtime and stock-Flux checks are pending. Stop on any Flux failure
before another implementation change.

## PathFlags workaround prepared for review; not applied

PATHFLAGS_PRODUCTION_REVIEW.md and its exact patch propose replacing only the
PathFlags macro with a concrete crate-private usize newtype and existing flags
API. SYMLINK_FOLLOW=1 and contains(follow)==(bits&1==1) remain unchanged; P1
conversion, follow/no-follow choices and link_at rejection order stay intact.
Unknown bits, const methods, operators, Flags, iteration and formatting are
preserved. The hidden PublicFlags hook would be removed; the existing hidden
const iterator constructors would remain. Approval to apply is pending.

The isolated ordinary-Rust comparison against checksum-verified bitflags
2.11.1 passed: wasm32 runtime covers 339 raw values, 114921 ordered pairs and
15 parser/name cases. Native x86_64 metadata/const compilation also passed;
no native runtime or pinned-toolchain production/Flux run was made.
Patch applicability and the unchanged source guard passed; Flux source is
clean at the pinned revision. The proposal remains unapplied.
Only review artifacts/docs changed. Production sources, manifests, Flux,
proof flags, contracts, trust and source-guard logic remain unchanged.

## OpenMode runtime checks passed; stopped at stock-Flux PathFlags failure

[Run 48532259866](https://github.com/sji005/wasmtime/actions/runs/48532259866)
tested source 13cf79e5a2c00e9065b5f5393a2e9a4e3facae4f, which contains the exact
approved OpenMode implementation and empty annotation-registry entry.
Source scope passed (31 frozen inputs, 34 edges, 59 attributes, three approved
runtime refactors). Identity checks matched the unchanged pinned driver and
11 standard artifacts, and rejected all six guard controls. M0 and existing
slice-constructor positives/negative controls passed. All four production
Wiggle tests and both generated P1 runtime tests passed. The actual P1 library
also compiled as ordinary Rust for the ReadBuffer positive gate.

The production Flux positive then failed at filesystem.rs:413, the next
bitflags declaration, PathFlags:

```text
error[E0999]: assertion might fail: possible out-of-bounds access
error: internal compiler error: crates/flux-refineck/src/type_env/place_ty.rs:917:47:
Query(Bug { location: "crates/flux-infer/src/infer.rs:1142:22",
msg: "incompatible base types: `InternalBitFlags` - `<PathFlags as PublicFlags>::Internal`" })
```

The bounds diagnostic originates in __impl_public_bitflags; the ICE originates
in __impl_public_bitflags_forward. This repeats L12's macro mechanisms on a
different type. The previous OpenMode diagnostic is absent in this run, but
the aborted invocation supplies no completed OpenMode or ReadBuffer proof.
The first positive exits 101; its five semantic mutation cases and all later
verification steps were skipped. No new runtime or checker workaround was
applied after the failure. Flux, proof flags, trust and contracts are unchanged.

Complete artifact, job log, exact ordinary/Flux invocation, identity record
and failed-positive report are retained in evidence/run-48532259866.
Artifact 16399656869 SHA-256:
`f5c2478b73e213990987538adab5a2e5b5e4b668584d4630cb0d7827b33251b4`.
PATHFLAGS_FAILURE_REVIEW.md explains the component and the proposed next
production representation. The proposal is not applied or Flux-verified;
the user must review it before another production repair.

## Empty registration entry approved and applied; source guard passed

The user approved OPENMODE_REGISTRATION_REVIEW.patch. The exact empty
filesystem.rs annotation-registry entry is now applied; it adds no annotations.
The unchanged source guard passes: 31 frozen inputs, 34 recorded edges,
59 registered attributes and three approved production refactors.
The exact OpenMode production patch remains unchanged. Flux source is clean
at b68c177c5ace7cb3644fdeea140dc5d18669c6cc. Production runtime and stock-Flux
checks are resuming; stop on any Flux failure before another code change.

## Stopped at source-registration guard failure after approved application

The exact OpenMode patch is applied. The first source-guard check failed at
check_sources.py:100 with:
`AssertionError: unregistered production change: crates/wasi/src/filesystem.rs`.
The preceding frozen-source reconstruction, reviewed patch hash, replacement
hash and actual file equality checks completed. The final changed-path check
admits annotation-registry paths, but not runtime-only registry paths.
filesystem.rs is now the first runtime-refactored file without an annotation
registry entry. This is a verification-harness registration failure, not a
Flux invocation or proof diagnostic. No production Rust/Flux CI run, commit
or push followed. Flux remains clean at the pinned revision.

Stopped under the user's instruction to explain any verification failure
before further changes. OPENMODE_REGISTRATION_REVIEW.patch is an unapplied
one-line proposal adding `"crates/wasi/src/filesystem.rs": []` to the existing
annotation registry. It adds no annotations, trust, contracts or guard-logic
changes. The baseline source hash and exact reviewed runtime reconstruction
remain enforced. No further production/harness implementation edits applied.

## Approved OpenMode production workaround applied; validation pending

The user approved the exact OPENMODE_PRODUCTION_REVIEW.patch, including
removal of bitflags::__private::PublicFlags. Its unchanged SHA-256 is
95777427e1dd544de3c9f5d03a1595acd00f9761c5c581d952fe01476d5e253a.
It is applied to filesystem.rs and registered as the third exact production
refactor in runtime_changes.json. Public operations, constness, Flags,
iteration, formatting and unknown-bit semantics are retained as reviewed.
The baseline CI also watches filesystem.rs directly. No proof flags, contracts,
trust, standard specifications or compiler sources were changed.
Production Rust/runtime and stock-Flux validation are pending. Stop on any
verification failure before another implementation change.

## OpenMode workaround prepared for review; not applied

OPENMODE_PRODUCTION_REVIEW.md and its exact patch propose replacing only the
public OpenMode macro with a concrete usize newtype and explicit flags API.
This removes associated-type storage and generated all() table indexing.
Flux and all production sources remain unchanged; no new Flux run occurred.
Supported methods/constness, operators, Flags, iterator types, formatting and
unknown-bit behavior are retained. The hidden bitflags::__private::PublicFlags
implementation is removed, an explicit compatibility boundary for review.
The proposal retains hidden const iterator constructors from pinned bitflags.

The isolated ordinary-Rust comparison against checksum-verified bitflags
2.11.1 passed on wasm32: 339 raw values, 114921 ordered pairs, 14 parser/name
inputs. Native x86_64 metadata compilation and const checks passed; native
runtime and the full pinned-toolchain crate build were not run. Patch
applicability passed. These are compatibility checks, not Flux proof evidence.
All current proof gaps and restrictions remain. Await review before application.

## Refactor applied; stopped at stock-Flux OpenMode failure

[Run 48491984916](https://github.com/sji005/wasmtime/actions/runs/48491984916)
tested source 4fed5277f351268ab9ac8884650f0ed8f7cbc51b. Compiler/standard
metadata identity, strict M0 and existing constructor controls passed.
All four Wiggle memory regressions passed, including explicit-helper empty,
alignment, error-order and write-boundary cases. Both generated P1 tests
passed, exercising stdin/metadata/result-alias cases and direct/worker reads.
The full P1 crate also compiled as ordinary Rust for the ReadBuffer gate.

The first production ReadBuffer Flux positive did not establish a proof.
Flux reported a possible out-of-bounds access in the bitflags macro at
crates/wasi/src/filesystem.rs:130, then crashed at
flux-refineck/src/type_env/place_ty.rs:917:47 with an internal subtyping error:
`InternalBitFlags` versus `<OpenMode as PublicFlags>::Internal`.
This is recorded as a checker limitation, not a semantic mutation rejection
or a demonstrated runtime defect. No ReadBuffer identity proof is claimed.

The gate stopped immediately. Its five semantic mutations, subsequent VM,
range/accessor and exact-count checks were skipped. No implementation change,
compiler edit, flag relaxation or trust expansion followed the failure.
The user was shown the diagnostic; another production workaround needs review.
OpenMode is public and re-exported, so a replacement must preserve its public
bitmask behavior/API; other bitflags definitions may share this limitation.

Complete artifact and selected exact invocation/log/identity records are in
evidence/run-48491984916; artifact SHA-256:
`af9570e6ccc52a857aa7676c0f83d8cea488ec0ece8c6fc9fd991c7566741f95`.

## Approved scalar-payload production refactor applied; validation pending

The user approved POINTER_IDENTITY_PRODUCTION_REVIEW.patch and instructed
stopping to explain any verification failure before further implementation
changes. The exact reviewed patch is applied to Wiggle lib.rs and WASI p1.rs.
No Flux compiler, standard specification, proof flag or trust change was made.

ReadBuffer now carries the selected payload's concrete offset/count through
fd_read. New scalar-input accessor/copy helpers contain the original memory
operations; old APIs delegate. The metadata reader/iterator, typed-copy,
async and generated result-store obligations remain open. These are proposed
proof boundaries, not completed proofs.

The source guard reconstructs both production files from frozen originals,
exact approved runtime replacements and registered attributes: 31 frozen
inputs, 59 attributes, two cumulative runtime-change records. Existing frozen
hashes and the reviewed patch digest are unchanged. New checks select the
actual production ReadBuffer methods and four accessor/range/helper bodies;
mutations target the relocated validator and exact scalar length contract.
Runtime tests cover explicit-helper empty/error behavior and existing generated
P1 direct/worker/metadata/alias paths. Any positive failure stops dependent work.

## Earlier proposal checkpoint, before approval

The user requested an explanation and a production-code workaround before
application. POINTER_IDENTITY_PRODUCTION_REVIEW.md explains the stock-Flux
no-field tuple-sort failure and inventories the proposed two-file change.
The patch retains GuestPtr/Pointee representations, introduces a private
concrete selected-payload descriptor in P1, and passes offset/count directly
to new Wiggle memory helpers. Existing validation, empty-copy semantics,
fuel calls, read/copy order and public entry signatures are retained.

Only review artifacts were written. Production sources and Flux are unchanged.
Patch applicability and draft Rust syntax parsing passed; full Rust/Flux and
behavioral validation remain pending approval. This proposal is not a proof
checkpoint and does not close the iovec metadata or full fd_read obligations.

## Unmodified compiler restoration verified

[Run 48485814980](https://github.com/sji005/wasmtime/actions/runs/48485814980)
passed on source 5f4a15e9cece9766a258d291f470003e72edda02. All 12 recorded
baseline driver/standard-metadata artifacts matched. Four environment overrides
and two incorrect expected identities were rejected without altering compiler
files. Strict M0, constructor controls, original VM forwarding, worker,
range/accessor, iovec arithmetic and mutation gates passed. The original
Wasmtime-enabled accessor remains a three-body / 12-constraint bounds result
in the existing no-std diagnostic configuration. No new runtime code, trust
boundary or proof-flag change was introduced.

The direct/associated whole-tuple capability probes still report the known
unsupported sort diagnostics. Their successful diagnostic collection is not
exact pointer/count verification. The full fd_read theorem is open.

Complete artifact SHA-256:
`8014224b7b3a93bafa6cae8e1772af3f7228cadff54a8bcfe758a21ceb91e615`.
This fresh stock-Flux run is independent of all invalidated compiler
experiments. It does not revalidate their adapter/async/layout claims.

## Standing constraint: never modify Flux

All results obtained using any modified Flux compiler are invalid verification
evidence, including the older compatibility/async/adapter experiments, not only
the tuple experiment. invalidated_compiler_results.json identifies 23 older
experiment commits, eight tuple commits and the archived candidate receipts.
The blanket rule applies even to historical executions not listed there.
The older full-crate Unix adapter count claim must be re-established with
unmodified Flux before it can be counted as verified.

The old compatibility builder and all compiler patches/regressions were
removed from active tooling and the full workflow. The local historical Flux
source checkout was restored to clean pinned revision
b68c177c5ace7cb3644fdeea140dc5d18669c6cc. baseline_checker.py now rejects driver
overrides, alternate sysroots and mismatched compiler/standard-metadata
artifacts using baseline_checker.json. M0 and production wrappers require
this identity. Existing production bodies, proof flags and trust are unchanged.

On any unexpected Flux positive-check failure, stop dependent work and prompt
the user with the diagnostic, its meaning and a proposed production workaround
that preserves behavior. Wait for review before changing runtime code.
The current planning estimate is 4–8 focused weeks for the initial Linux
unshared full-path scope, conditional on finding acceptable stock-Flux
workarounds. See VERIFICATION_ESTIMATE.md for the breakdown and limitations.

The user reaffirmed that Flux must never be changed, including an isolated
candidate. Workarounds must use Wasmtime production code and annotations,
with verification restrictions and accepted trust unchanged. See AGENTS.md.

The tuple compiler experiment in commits ed071b7 through fa282bd was reverted.
Its workflow, compiler patch, builder, probes and proposed annotation patch
were removed from the active branch. Runs 48481615888 and 48482478668 used a
modified candidate and are not accepted evidence under this requirement.
The historical commits and GitHub runs remain a record of the discarded
experiment. No production runtime code or accepted annotation changed during
that experiment or its reversal.

The last accepted original-production bounds checkpoint below remains valid.
Exact GuestPtr tuple identity/count is still open with the unmodified pinned
compiler. Continue by preparing a production representation/accessor change
that stock Flux can check; report the concrete proposed runtime changes first.

## Approved tuple-accessor refactor: production bounds checked

[Run 48452374872](https://github.com/sji005/wasmtime/actions/runs/48452374872),
source `0f5f2d69e996bbd4c53ee62a2028cf66d978be47`, passed the diagnostic baseline.
The checker used the actual production Wiggle crate root, not a rewritten
positive snapshot. as_slice_mut, slice_parts and validate_range checked:
three bodies, 12 constraints, 100 excluded/trusted and zero ignored. The same
production bounds contract checked for slice-backed and Wasmtime-enabled
memory, with Wasmtime std disabled for the existing pagemap limitation.
Skipped-validation and extra-byte mutations compiled as Rust and were rejected
with refinement errors. The four original Wasmtime forwarding bodies still
checked with 14 constraints and all five existing mutation gates passed.

The new capability probes checked concrete tuple component identity and
rejected swapped concrete components. Direct and associated whole-GuestPtr
identity specifications still report the expected unsupported sort diagnostics.
Their successful collection is not an exact GuestPtr identity/count proof.
No tuple identity assumption, new trusted helper, checker patch or proof-flag
change was added. The Flux driver digest still matches the pinned baseline.
Full fd_read identity/effect/async composition and full std remain open.

The complete artifact and selected exact invocations/logs are archived under
evidence/run-48452374872; SHA-256
`725392e44b4959ef50a14af8dba936f676329e4947c68af6a997ab4e9932bf08`.

### Implementation and stronger-contract attempts

The user approved applying SLICE_ACCESSOR_REFACTOR_REVIEW.patch. Production
as_slice_mut now reads the concrete tuple through the private slice_parts
method before calling the unchanged validator. runtime_changes.json registers
this one exact refactor; check_sources.py reconstructs it before adding the
registered annotations and rejects all other runtime drift. Local checks pass:
31 frozen inputs, 33 edges, 52 annotations and one approved runtime refactor.

The checker now reads the actual production crate for its positive case; it
does not rewrite a snapshot to obtain a passing body. It checks the existing
bounds/result contract and the helper's default concrete-tuple contract; the
helper is not trusted. Two production controls skip validation or extend the
mutable access by one byte. Exact original GuestPtr tuple identity and exact
requested-count propagation remain open, with required targets preserved in
pointer_identity.rs and classified capability diagnostics. A successful bounds
check is not an identity proof. VM trust, pinned checker, strict overflow/raw-
dereference flags and the no-std scope are unchanged.

Run 48450572442 compiled the refactored production body as ordinary Rust and
passed the source and VM forwarding gates, but rejected the new exact helper
annotation: `no field 0/1` on the unresolved Pointee::Pointer sort at lib.rs:684.
Run 48451318658 tried associated offset/count refinements and also failed:
expected unit sort, found the abstract Pointee::Pointer sort. Pinned Flux's
sort_of.rs maps Rust tuple types to unit. Those stronger candidate annotations
were not accepted as production specifications or replaced by a trusted helper.
The existing approved bounds contract is retained in production, and the
stronger identity goal stays explicitly unproved in the capability probes.
Both failed candidates and checksum-verified artifacts are archived. See
POINTER_IDENTITY_REVIEW.md before changing representation, checker or trust.

## Selected VM contract and original forwarding checked

[Run 48447833151](https://github.com/sji005/wasmtime/actions/runs/48447833151),
source `41c24c1b2386149f18cc38fe2c133e61db2c328d`, passed the diagnostic baseline.
The original Memory::internal_data_size, MemoryRanges::len, into_range_mut and
data_range_mut checked: four bodies, 14 constraints, 2931 other bodies
excluded/trusted, zero ignored. The original Wasmtime-enabled validate_range
checked: one body, seven constraints, 101 excluded/trusted. Removing the guard,
halving the actual slice length, selecting memory index zero instead of the
handle's index, halving the observed extent and returning Err on the success
path all compiled as Rust and were rejected with refinement errors.

The existing temporary concrete-tuple accessor experiment now checks with
the Wasmtime dependency contracts: three Wiggle bodies, 12 constraints,
100 excluded/trusted, zero ignored. This includes the formerly failing expect.
It is a source snapshot experiment, not verification of the unchanged original
associated-tuple accessor. Wasmtime std is disabled to isolate the recorded
pagemap checker crash. The full fd_read theorem, full std configuration and
original accessor projection remain open. The workflow for the full original
hostcall was skipped by the existing baseline-only commit marker.
The already-tested tuple workaround is saved, unapplied, in
[SLICE_ACCESSOR_REFACTOR_REVIEW.patch](SLICE_ACCESSOR_REFACTOR_REVIEW.patch),
with its scope and approval boundary in
[SLICE_ACCESSOR_REFACTOR_REVIEW.md](SLICE_ACCESSOR_REFACTOR_REVIEW.md).

The four explicitly trusted VM observations are inventoried in
vm_allocation_contract.json. The producer of the selected live allocation,
borrow/generation stability and Rust unsafe validity remain explicit premises.
The first-order model uses a store-generation token and a symbolic lookup by
token/instance/index; it adds no lookup axiom. Runtime bodies and strict
overflow/raw-dereference flags are unchanged. The Flux driver SHA-256 still
matches `62b01678134af6140f98c3ee24ac407d42b3988cfc36e001936c64e4f3ec25f9`.

All existing constructor, sequential-worker, original slice-backed range,
extent-model, iovec and runtime controls also passed. Source-scope checks passed.
The complete artifact is archived under evidence/run-48447833151; SHA-256
`11bb6906034f5df048200b36b1aac8516abe82e64331d94888c35b221e744cd2`.

## VM contract implementation history

The user approved the selected-allocation origin/representation boundary.
The implementation adds four narrowly inventoried trusted observations and
ties the MemoryRanges length and base lookups to one store-scoped map entry.
Production bodies and proof flags remain unchanged. The new checker emits
dependency refinement metadata using the pinned Flux and checks the original
forwarding bodies and Wasmtime-enabled range validator. No new successful
production result is claimed until its positive and mutation checks pass.

Initial runs 48444574599/48444954406/48445414213 corrected declaration syntax
and metadata search paths. Run 48445725645 reached substantive checking:
it reported an excluded external DefinedMemoryIndex type, an undetermined
MemoryRanges ghost `definition`, and the previously recorded std/pagemap
bitflags compiler crash (`InternalBitFlags` versus PublicFlags::Internal at
place_ty.rs:917). The next candidate exports the index type, determines the
allocation map directly from the store field, and reuses the existing no-std
diagnostic configuration. Full std/pagemap remains open; no checker patch,
ignore annotation, runtime rewrite or proof-flag relaxation is introduced.

Run 48446300923 exposed function-field call syntax, trait Output structural
compatibility and the pinned source-position selector's AST-lowering ICE.
Run 48447012177 then reported unsupported function-sort refinement parameters
in fields/output equality. The accepted encoding uses a first-order generation
token, named lookup function and the existing Index::output_pred mechanism.
Name selectors avoid the position matcher. Run 48447540959 checked the original
constructor and internal size forwarding plus validator, but correctly failed
the coverage gate because two methods were not selected. The final run checked
all four and all mutations. Exact intermediate diagnostics and artifacts are
retained under their run-number directories.

## Constructor and conditional slice-success proofs checked

The approved constructor contract passed in
[run 48440003420](https://github.com/sji005/wasmtime/actions/runs/48440003420)
and was repeated in
[run 48441399449](https://github.com/sji005/wasmtime/actions/runs/48441399449),
source `47e566c0ba60acfa115916db827e8837993b59ee`. Four local probe bodies
checked with 18 constraints. Wrong length, missing byte capacity, treating
u32 elements as bytes, missing alignment, a nullable ZST pointer and missing
isize-size bounds all compiled as Rust and were rejected by Flux. The old
bounded-pointer constructor probe now checks (four combined bodies, 16
constraints). Standard-library semantics remain an explicit trusted contract.

The real-reference range/expect model passed first in run 48440904551 and was
repeated in run 48441399449: five bodies, 23 constraints, no trusted/ignored
local bodies. Given one matching live allocation and length, it checks the
original-shaped guard, pointer addition, actual mutable slice, exact Ok
condition and a caller's expect/returned length. Missing caller bounds, wrong
length and a weakened guard were rejected. This is conditional model evidence;
it does not establish the production VM lookup or generic hostcall composition.

In the original MemoryRanges probe, the former slice-length postcondition
failure is gone. E0999 still reports unproved pointer-add capacity and the
slice constructor's input requirements (non-null, base/remaining capacity,
nonwrapping address and isize-sized extent). The Wasmtime-enabled Wiggle
accessor still cannot establish data_range_mut's Ok guarantee for expect.
These failures remain visible; the overall workflows are failed, not green.

The added original VMMemoryDefinition probe checked three bodies with zero
constraints and 4322 excluded/trusted bodies. This is feasibility only: no
spatial/extent relationship was specified. It did not report a raw-dereference
restriction. The isolated exposed-provenance extent contract remains unproved.
No proof flag, production body or VM-origin trust assumption has been changed.
The next boundary decision is laid out, without implementation, in
[VM_ALLOCATION_CONTRACT_REVIEW.md](VM_ALLOCATION_CONTRACT_REVIEW.md).

Evidence is retained under `evidence/run-48440003420/` and
`evidence/run-48441399449/`, including full checksum-verified artifacts. The
initial run 48439693349 stopped on unsupported `const` extern-spec syntax;
it did not reach constructor controls. The declaration was corrected in dcf99b1
without changing the contract or standard-library/runtime implementation.

## Approved raw-slice constructor contract: controls prepared

The user approved proceeding with annotations and the narrow standard-library
constructor contract. `file_read_specs.rs` now supplies exact element length
for `core::slice::from_raw_parts_mut` under explicit byte-capacity, non-null,
alignment, isize-size and address-space bounds. Initialization, exclusivity
and lifetime remain Rust unsafe obligations; no local body is trusted.
The prepared controls cover u8, u32, zero-sized elements, a borrowed-slice
caller, wrong length and removed safety premises. The old bounded-pointer
constructor probe must now pass. Production bodies, VM provenance assumptions
and proof flags remain unchanged. No new positive result is claimed yet.

## Rebuilt solver accepted; successful-offset contract checked

[Run 48263914611](https://github.com/sji005/wasmtime/actions/runs/48263914611),
source `6672ada7c178a469ae121980a4d06df2d333be0f`, completed the approved
Fixpoint source rebuild using Stack 3.7.1, GHC 9.10.1 and the unchanged lock.
The rebuilt solver SHA-256 is
`36b3a477f009b065eba550c1298871b8c757a0362bb9d61b8294eb53710af1bb`.
The source/configuration/identity checks and all three M0 negative controls
passed. The Flux driver SHA-256 still matches the historical baseline:
`62b01678134af6140f98c3ee24ac407d42b3988cfc36e001936c64e4f3ec25f9`.
This is a new solver binary, not a historical binary-equivalence claim.

The new annotation-only iovec probe checked the unchanged specialized
`checked_mul(...).and_then(...)` expression with a successful-value contract:
if the result is Some, its value is exactly `base + index * 8`. Together with
the two existing isolated functions, Flux checked three bodies and solved 15
constraints, with no trusted/ignored local bodies. The wrong-stride and
wrong-base variants both compiled as Rust and failed this contract. The old
exact-success contract still fails at `and_then`; this weaker success-value
result cannot justify an unwrap/expect that requires guaranteed success.
The generic production GuestPtr and iterator remain open.

The same run repeated the original range proof (one body, seven constraints,
101 excluded/trusted), three range mutations, the slice-backed accessor
snapshot proof, the sequential worker bound and its extra-byte mutation, four
file-read tests, and the extent snapshot controls. Unselected bodies remain
unverified. No compiler crash occurred.

The final step failed at the known production composition gap, rather than in
the solver recovery. The original MemoryRanges probe reports E0999 at
`memory.rs:1782` for pointer-add capacity and at `memory.rs:1781` for the exact
returned slice length. The Wasmtime-enabled accessor snapshot reports E0999
at `lib.rs:172`, on `data_range_mut(range).expect("range was validated")`.
The isolated constructor and exposed-provenance probes still fail their
postconditions. These are open refinement obligations, not a bug finding.

Full artifact SHA-256:
`183ab387f2129d4a88235fcd23db511c884d01b4b9b164b5b84cd826f115cba2`.
Its archive, build receipt/configuration, gate report and selected exact
diagnostics are retained under `evidence/run-48263914611/`. No production body,
Flux specification, proof flag or trust boundary was relaxed. A proposed
primitive-contract step is recorded in [SLICE_CONTRACT_REVIEW.md](SLICE_CONTRACT_REVIEW.md)
for discussion before implementation. The full fd_read theorem remains open.

## Approved same-source Fixpoint rebuild

The user approved the recorded recovery proposal. The prepared installer builds
Fixpoint revision `0b924442ce26a8f270bffac18ba6295bc7411646` with its unchanged
Stack resolver and lock, using checksum-pinned Stack 3.7.1. Build source and
configuration are checked before/after compilation. Build receipts identify
the new executable separately from the old archive. Cache identity is checked
and the environment gate still requires all existing controls. Flux/Rust/Z3
pins, production bodies, proof flags and trusted specifications are unchanged.
No source-build success or new proof result is claimed yet.

## Actions restored; bootstrap checksum block

The signed-in Actions page confirmed "Actions Enabled." The subsequent push
created [run 48262377587](https://github.com/sji005/wasmtime/actions/runs/48262377587)
at `335e6a55b5b21cbb72ff44b13e6c4b6fd19e95c1`. Source/syntax checks, pinned
Rust installation and formatting passed. Bootstrap accepted the Z3 checksum
but rejected the downloaded Fixpoint archive's checksum. No Flux function was
checked in this run. The original pinned Fixpoint asset now returns 404, while
the moving nightly release advertises a different artifact digest.

The checksum requirement remains intact. [TOOLCHAIN_RECOVERY.md](TOOLCHAIN_RECOVERY.md)
records a concrete proposal to build the same historical solver source revision
with its checked-in dependency lock and fresh controls. This changes binary
provenance and has not been implemented pending user discussion. The full job
log and failure receipt are in `evidence/run-48262377587/`.

## December 9 continuation: annotation-only offset experiment prepared

After the user completed GitHub sign-in, the Actions page visibly confirmed
"Actions Enabled." The fork-level runner block is cleared. A follow-up push
includes the iovec runner in the workflow's Python syntax check and names the
prepared successful-offset experiment in its step label. No production body,
checker setting or trusted specification is changed by this restart.

Commit `a2a0c8017d2917d99b4a5f0e7ff221566c3f2bef` adds an alternative
successful-value contract to the unchanged specialized `and_then` expression:
if it returns `Some(offset)`, the offset equals `base + index * 8`. It does
not claim the operation returns Some whenever the arithmetic fits. The old
exact-success probe remains alongside it, so that gap stays visible. The runner
also requires two Rust-compilable mutations (wrong stride and wrong base) to
fail Flux, and records commands, source hashes and diagnostics in result.json.
This remains an isolated specialization, not a generic GuestPtr/iterator proof.

No new Flux result is claimed. The commit was pushed to the existing fork
branch, but no Actions run was created. The GitHub workflow page states:
"Workflows are not currently being run on this fork due to the scale of GitHub
Actions usage. A repository maintainer can choose to re-enable these."
The GitHub connector reports the workflow active; that API state does not
override the fork-level UI restriction. Re-enable the existing Actions workflow
or prepare the pinned checker in WSL before accepting a new proof result.
Local WSL has x86-64 Ubuntu 26.04.1 and Python 3.14.4, but no Flux/Rustup/solvers
were found on its PATH. No verifier setup or trust expansion has been made.

Local Rust 1.98.0 on Windows successfully compiled metadata for the positive
partial contract and both new mutation bodies, with Flux annotations disabled.
This is ordinary Rust compilation only, not Linux/pinned-Flux evidence.
The component map's 42 local links resolve, and all 33 coverage edge IDs appear.
The three previously retained evidence archives (44405335255, 44408846497,
44410691101) match their recorded SHA-256 digests; all 23 retained log/driver
files match original archive contents after line-ending normalization.
The existing `check_sources.py` guard passed using WSL Python: 29 frozen
inputs, 33 recorded edges and exactly 22 registered production Flux attributes.
Python syntax compilation and the original/generated iovec source anchors
passed as well. These checks do not execute Flux.

[COMPONENTS.md](COMPONENTS.md) records 18 major components, their code sources,
proof status, error ordering, trust boundaries and six compiler-reported gaps.
The user's continuation instruction requires reporting exact diagnostics and
discussing proposed workarounds before changing production bodies, checker or
specification machinery, trusted assumptions, or verification restrictions.
Production bodies and existing strict verifier settings remain unchanged.

## Earlier checked results and open obligations

The checked target is x86-64 Linux with WASI P1, which enables P2. The branch
`flux/fd-read-memory-isolation` starts at `7c83a428028b44e1a73b40aa6a912d6700983624`.
The source guard verifies that production differences consist of registered
Flux attributes. The `fd_read` theorem remains open.

Current scope decision (November 18, 2026): task scheduling and faithful result
forwarding are explicitly trusted under [T-TASK](SCHEDULING.md). Scheduler
internals are no longer a proof target. Worker logic, capture discipline and
guest-memory effects remain open proof obligations. This documents an authorized
assumption; it adds no Flux forwarding specification or positive proof result.
Accepted runs must use the unmodified pinned checker. Historical
candidate-driver records below retain provenance for diagnostics only and
are invalid as proof evidence.

New baseline checkpoint: [run 44394963511](https://github.com/sji005/wasmtime/actions/runs/44394963511)
checked both synchronous experimental worker bodies and rejected a well-typed
extra-byte mutation. Four real file-read tests passed. It uses the unmodified
checker and explicit T-FILE/T-VEC specifications. This proves the transformed
worker's returned-buffer bound only; original hostcall composition remains open.
The earlier [run 44394247063](https://github.com/sji005/wasmtime/actions/runs/44394247063)
had an ordinary postcondition failure before the missing Vec length contracts
were supplied; neither run crashed Flux.

Latest baseline checkpoint: [run 44396215837](https://github.com/sji005/wasmtime/actions/runs/44396215837)
checked the original slice-backed range validator using `def:validate_range`
instead of the crashing source-position selector: one body, seven constraints,
101 excluded bodies counted trusted. Shifted-start, removed-guard and
halved-width mutations compiled as Rust and were rejected by unmodified Flux.
The existing Range clone/length controls passed too. The subsequent original
`GuestMemory::as_slice_mut` probe crashed in `fold_unfold.rs:567:26` while handling
`Pointee::Pointer` for `[u8]`. This is an associated-type representation problem,
not scheduling. Further proof attempts stopped for user review, with no trust
expansion. Exact diagnostics and mutation evidence are in `evidence/run-44396215837`.

The [accessor experiment](https://github.com/sji005/wasmtime/actions/runs/44400890395)
replaced the two nested tuple field accesses in a full Wiggle source snapshot
with `let (offset, len) = ptr.slice_parts()`. The accessor returns `self.pointer`
directly. Ordinary Cargo compilation passed. Unmodified Flux checked the accessor,
mutable slice construction, and range validator together, with 11 constraints
solved and 100 unselected bodies counted as trusted. No local proof body was
explicitly trusted. The Linux check used `--no-default-features`. This result
covers the refactored slice-backed path. The accessor has no separate Flux
contract for tuple identity; the exact forwarding is visible in its body.
The frozen production source and the Wasmtime `MemoryRanges` path are outside
this result. Logs and the compiler invocation are in `evidence/run-44400890395`.

The [baseline MemoryRanges run](https://github.com/sji005/wasmtime/actions/runs/44401676665)
compiled the original Wasmtime configuration and repeated the successful
slice-backed accessor check. In `MemoryRanges::into_range_mut`, Flux could not
prove the pointer-add precondition or the returned-slice postcondition. It then
crashed in the unrelated `pagemap.rs` bitflags expansion while comparing
`InternalBitFlags` with `<Categories as PublicFlags>::Internal`. The later
Wasmtime-enabled Wiggle check was skipped. Work stopped at the crash for user
review. The trust boundary is unchanged. See `evidence/run-44401676665`.

The [isolated extent run](https://github.com/sji005/wasmtime/actions/runs/44403043130)
checked the pointer offset and raw slice descriptor under the existing live
allocation assumption. Baseline Flux solved seven constraints and rejected a
weakened guard that allowed the end to exceed the extent. This experiment takes
the matching base and extent as inputs and returns a raw descriptor, without
proving the Wasmtime VM lookup or the creation of a Rust mutable reference.

The original constructor probe excluded `pagemap` by disabling `std`. Flux
completed with ordinary refinement failures at the pointer addition and slice
postcondition. Wasmtime-enabled Wiggle also reached the `expect` on
`data_range_mut`, whose success is still unproved. The next shared obligation
is carrying the selected allocation's extent into the VM pointer refinement and
establishing the success and exact-length contract of `data_range_mut`.
No checker crash occurred in either probe. Evidence is in `evidence/run-44403043130`.

The [range success run](https://github.com/sji005/wasmtime/actions/runs/44405335255)
checked the guard and a caller's `Result::expect` in the isolated raw descriptor
model. Given the matching allocation and extent, the result is `Ok` exactly
when `start <= end <= len`, and the returned byte count is `end - start`.
Unmodified Flux checked two functions with ten constraints and rejected a
weakened guard, a wrong width, and a caller without the range precondition.
With an already-bounded pointer, the original `slice::from_raw_parts_mut`
still failed the exact-length postcondition using the existing specifications.
The production VM lookup and Wasmtime-enabled Wiggle `expect` remain open.
There was no checker crash and no new trusted specification. Diagnostics are
in `evidence/run-44405335255`.

The [VM definition run](https://github.com/sji005/wasmtime/actions/runs/44408846497)
checked a snapshot model whose base and length fields share one extent.
Baseline Flux checked three functions with ten constraints. Removing the
length-field refinement caused the caller to fail the matching-extent
precondition. In a separate probe, the exact pointer reconstruction expression
from `VmPtr::as_non_null`, `with_exposed_provenance_mut(addr)`, could not
establish a returned pointer with the supplied extent. The raw slice length
and production Wiggle `expect` still failed their refinements. The snapshot's
input relationship remains to be established at the production VM lookup.
No checker crash occurred and no new trusted specification was added.
Diagnostics are in `evidence/run-44408846497`.

The [P1 iovec arithmetic run](https://github.com/sji005/wasmtime/actions/runs/44410691101)
checked the eight-byte stride and the two aligned, in-bounds four-byte field
ranges in standalone bodies. The harness checked its layout against the
archived generated P1 reader. Baseline Flux checked two bodies with 14
constraints and rejected a wrong stride, a shifted field, and removal of the
memory bound. The probe specialized from `GuestPtr::add` still failed its
postcondition at `and_then`. The generic iterator, generated typed reads,
and first-non-empty selection remain open. No checker crash or new trusted
specification was introduced. Diagnostics are in `evidence/run-44410691101`.

Historical table: **all modified-compiler proof results in this table are
invalid**, including the adapter, arithmetic, layout, async and captured-borrow
experiments identified in invalidated_compiler_results.json. The text is
retained as an execution record, not as accepted verification. Later stock-Flux
reruns above stand only on their own independently recorded evidence.

| Historical evidence | Historical result (invalid when modified Flux was used) | Scope |
| --- | --- | --- |
| [Baseline run 44240968739](https://github.com/sji005/wasmtime/actions/runs/44240968739) | Passed M0 with three positive functions and three rejected mutations. Ordinary builds, three boundary regressions and fresh P1 expansion passed. | Environment, original behavior on tested inputs, and generated source inspection |
| [Adapter run 44249865966](https://github.com/sji005/wasmtime/actions/runs/44249865966) | The original Unix adapter's success-count contract checked in full WASI. The temporary full-crate `Ok(usize::MAX)` mutation compiled as Rust and failed refinement checking. | One original function. Count bound relative to the external FileExt contract. Heap effects and caller composition remain open. |
| [Arithmetic run 44250912386](https://github.com/sji005/wasmtime/actions/runs/44250912386) | The original `validate_range` checked with strict overflow. Successful intervals start at the requested offset, are ordered, and have byte width at most `u32::MAX`. Shifting the start by one was rejected. | Original Wiggle crate. No memory length in that revision's postcondition. |
| [Slice bounds run 44252707563](https://github.com/sji005/wasmtime/actions/runs/44252707563) | The original `validate_range` also proved `end <= slice_len` for `Unshared` and `Shared`. The shift and removed bounds check mutations compiled as Rust and were rejected. The external `Range<usize>::clone` control checked both endpoints and rejected the wrong end. | One of 102 functions selected for Flux. The 101 excluded bodies remain unverified. The run's integration job passed. A later, independent generic tuple sort control failed. |
| [Integer layout and ABI run 44255286310](https://github.com/sji005/wasmtime/actions/runs/44255286310) | Original macro-expanded integer `guest_size` and `guest_align` matched the Rust size and alignment. Returning zero failed each contract. The generated P1 binding executed short read, truncated metadata, invalid result pointer and all-empty EOF cases. | One original WASI entry point tested on four concrete inputs. The typed access and end-to-end effect theorem remain open. |
| [Exact byte count run 44256865241](https://github.com/sji005/wasmtime/actions/runs/44256865241) | Successful `validate_range` results have width equal to the element count times the layout size for types with the checked size equality. The shifted offset, removed guard and halved width mutations were rejected. | Layout equality checked for the original integer implementations. Width and slice-backed bounds still need composition at the effects. |
| [Slice construction and nested async run 44258374102](https://github.com/sji005/wasmtime/actions/runs/44258374102) | Original `as_slice_mut` checked when built with the two slice-backed variants. The added byte at the end of the selected range failed. An index mutation inside a nested async block also failed. | The slice construction result uses the exact original body without the optional Wasmtime `Ranges` variant. The all-features probe still fails. The nested async control checks block contents, with the block's output using the default refinement. |
| [File and alias execution run 44259617175](https://github.com/sji005/wasmtime/actions/runs/44259617175) | The generated binding passed distinct direct file and worker copy-back fixtures. It also passed a case in which the result pointer aliases the payload. | Runtime execution. The environment job reached a downstream Rust metadata loader error after the original-body checks. |
| [Worker and range length run 44260731718](https://github.com/sji005/wasmtime/actions/runs/44260731718) | The `Range<usize>::len` specification checked and rejected an incorrect width. A small closure that owns a Vec reproduced the original worker's inference error. The controls using a mutable slice or a Vec outside a closure checked. | The original Wasmtime slice constructor still lacks the pointer provenance and return-length refinement. The standalone metadata loader error persisted. |
| [Cargo composition and borrow run 44262624159](https://github.com/sji005/wasmtime/actions/runs/44262624159) | The real Cargo consumer used the checked Wiggle width contract. It rejected a wrong width and the otherwise identical build without Flux metadata. The borrow patch moved the original caller beyond the captured Vec inference failure. Both Actions jobs passed. | The actual caller now has two open copy-back subrange preconditions and one tracing-generated precondition. Standalone direct closure invocation still has an unresolved `FnOnce::Output` projection. |
| [Captured precondition run 44264393737](https://github.com/sji005/wasmtime/actions/runs/44264393737) | The positive captured-buffer call checked through a `FnOnce` parameter. Removing the known positive length caused a refinement rejection at the mutable slice call. Both Actions jobs passed. | Checker regression. The original caller and `MemoryRanges` still have the open obligations below. |

The immutable Action archives and their SHA-256 receipts are retained under
`evidence/`. The range bound for `Shared` concerns the validator's returned
interval only. Shared memory effects, atomics, raw copies and concurrency remain
separate obligations.

## Invalid historical modified-compiler experiments — not proof evidence

All results in this section and all other modified-compiler results are
invalidated by the user's constraint. Their logs remain historical diagnostic
material only. No passing claim below is an accepted proof checkpoint.

The original pinned driver fails selection on synthetic opaque lifetime nodes
and unrelated macro expansions. The separate candidate fixes that selection,
normalizes Rust field shapes in their MIR owner's parameter environment, and
leaves unresolved type projections open when Rust-only normalization would
erase refinements. The candidate repeated the strict M0 positive and negative
checks and passed the selected function and unrefined associated field controls.
Each run retains the patch and binary digests.

The full crate pointer annotations remain experimental. Flux can lower the
associated field for structural analysis but cannot yet use its tuple refinement
in `GuestPtr<[T]>`. Generic constructor and accessor checks encounter unresolved
associated type projections. The tuple control separates direct tuple refinements
from this generic associated sort problem.

A free async function checks and rejects a wrong result. The native async trait,
explicit `impl Future + Send` trait and nested async examples reproduce the
synthetic opaque failure seen in the original `fd_read`. The signature
compatibility candidate applies rustc's mapping from a trait method's own
synthetic return projection to its original opaque type for structural
comparison. In [run 44254101472](https://github.com/sji005/wasmtime/actions/runs/44254101472)
that candidate reached output subtyping for the original `fd_read`. Flux then
tried to compare an implementation lifetime with the trait's `Self` type.
The next candidate uses the existing projection-bound checker for corresponding
trait/implementation opaques, including the `Future::Output` contract. Its
regression includes an implementation that satisfies its own weaker output
contract but violates its trait's contract. The native and explicit
`impl Future + Send` trait controls passed. The weakened implementation and
wrong body results were rejected. The original `fd_read` then reached a
`Future::Output` projection for tracing's nested async block. The new candidate
checks explicit local async block bodies before using their compiler-provided
default output type. A separate nested array access control requires checking
the block itself. That control passed and rejected the out-of-bounds index
mutation. The original `fd_read` now reaches its worker closure and has a
parameter inference failure on the `&mut buf` argument to the Unix adapter.
No preservation of an input-dependent result refinement across a nested
`await` has been shown.

For the worker, the candidate opens a strong place's existing existential
before introducing the callee's inference variables. It keeps the original
subtyping check and place blocking. The regression checks that a captured
buffer must still establish a callee's positive-length precondition.
The original caller reaches the two subrange calls. The remaining plain
closure projection prevented the direct-call fixture from completing. The
strong-borrow contract check now also exercises the closure through a
`FnOnce` parameter, as the original worker does. The positive-length
case checked and the negative case was rejected at the missing precondition.

## Open production obligations

- The generated linker uses `GuestMemory::Ranges`. Establish that
  `MemoryRanges::len` and raw slice formation refer to the same selected
  allocation and logical extent. Then prove the original range guard, byte
  footprint and returned slice against that extent. The original lookup chain
  and the source-level provenance argument are in [MEMORY_RANGES.md](MEMORY_RANGES.md).
- Relate pointer stride, typed widths, alignment and complete metadata reads.
  Check the original iterator and first non-empty iovec selection.
- Compose the direct file branch with the verified slice and the external file
  confinement assumption. Check worker and stdin copy-back, ownership through
  await and cancellation, and error ordering.
- Check the generated result store against its guest supplied pointer and its
  four-byte width. Account for reachable exits and aliasing.
- Keep shared memory effects, Windows and 32-bit targets outside the current
  theorem until each configuration's obligations are checked.
