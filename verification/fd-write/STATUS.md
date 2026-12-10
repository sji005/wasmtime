# fd_write execution checkpoint

## Approved accessor compiled; exact identity stopped on an abstract sort

[Run 48636919385](https://github.com/sji005/wasmtime/actions/runs/48636919385),
source `464f13059fc1d5e99a5d03d388d2a8c9d1da4124`, passed source preservation
with the exact approved runtime patch and three registered production
annotations. Unchanged M0, fixed constructor controls, inherited metadata and
the original-text fuel guard passed. Ordinary Rust compiled the actual new
production accessor.

Stock Flux then rejected its exact identity annotation at lib.rs:571:73/91:

```text
error[E0999]: no field `0` on sort `<{b0. T } as Pointee>::Pointer::sort`
error[E0999]: no field `1` on sort `<{b0. T } as Pointee>::Pointer::sort`
```

This is a sort/annotation limitation before body checking, with no positive
summary. The attempt stopped under the continuation rule. No mutations or
caller snapshot ran, and no contract, trust boundary, restriction or checker
was changed after the failure. Independent integration passed all four tests /
33 scenarios. The exact source/commands/diagnostics and verified artifact
archives are retained under `evidence/run-48636919385/`.

The first approved production refactor remains applied, with its identity
contract intact but unproved. M1_REPRESENTATION_REVIEW.md contains a separate
unapplied production candidate: a defaulted concrete representation type
parameter and a non-owning zero-sized marker. It preserves the intended exact
identity but requires API/layout/trait review and a separate approval before
implementation or another Flux attempt. M1 remains open.

## Approved production tuple accessor applied; Actions gates pending

The user approved M1_REVIEW.md's concrete proposal with "yes". The exact runtime
patch is applied to immutable as_slice and a private GuestPtr<[u8]> accessor;
the accessor has an exact offset/count identity annotation. Existing contracts,
strict flags, Flux and trust boundaries are unchanged. No proof is claimed yet.

The source guard now reconstructs the frozen parent plus existing annotations,
checks the approved runtime diff/hash and then the registered identity
annotation. It checks all other production/inherited inputs as before. This is
a precise patch registration, not a blanket exception or new trusted helper.

The focused runner will check actual production helper identity first, require
Rust-compilable wrong-offset/length mutations to fail refinement, then check
helper/range plus exact relocated as_slice text together. The caller stage is
explicitly snapshot-only. Any unexpected Flux failure stops for review. The
workflow no longer reruns the unresolved generic add sort error or old crash.
M0, fixed constructor controls, metadata arithmetic, original-text fuel guard
and independent package/integration tests repeat on Actions. No compiler,
solver or test is run locally. Results are pending; M1 remains open.

## Continuation rule tightened; M1 production workaround awaiting review

The user now requires: never modify Flux; all historical modified-compiler
results are invalid proof evidence; keep annotations first; on unexpected Flux
failure stop, show the exact diagnostic and propose a behavior-preserving
production-code workaround for review. Do not relax restrictions, weaken
contracts or broaden trust. This overrides earlier discussion language that
could suggest such changes might be authorized as a continuation.

The rule is recorded in root AGENTS.md, PLAN.md, TRUST.md and RUNNERS.md.
Historical archives stay intact, but modified-compiler results cannot support
M1 coverage or contracts. The accepted immutable primitive and fuel evidence
used unmodified pinned Flux and retain only their previously recorded claims;
their trust/contract boundaries are unchanged.

Applied to M1: the original as_slice checker crash is stopped for review.
M1_REVIEW.md quotes its exact fold_unfold.rs:567:26 associated-pointer diagnostic
and proposes a private concrete byte-slice tuple accessor, with an exact
unapplied production diff in M1_PRODUCTION_WORKAROUND.patch. The earlier snapshot
only supports trying that source shape; production identity, caller composition
and mutations still need checks after approval. The generic add sort limitation
and ordinary VM precondition gaps remain separately open.

No workaround is applied, no Flux run is restarted, and no production body,
contract, restriction or trusted assumption changes in this checkpoint. The
source guard adds only AGENTS.md as a rules-document path; all frozen production
and inherited-tooling checks remain intact. This simple path registration has
been inspected but not executed locally; runner validation follows review.

## Accepted primitive applied: original VM caller premises remain open

[Run 48627875894](https://github.com/sji005/wasmtime/actions/runs/48627875894),
source `54396e2b863bbaa7e741f4a09e5d96655ee6453a`, passed unchanged M0 and
repeated all 22 constructor acceptance controls. The original-text data()
snapshot compiled as ordinary Rust. Loading the accepted primitive produced
six normal E0999 precondition failures at the original `from_raw_parts` call:
non-nullness, allocation lower bound, nonnegative remaining capacity, byte
extent within capacity, isize size bound and nonwrapping address.

There was no checker crash, positive data() summary or mutation. The
environment job failed on this open original caller obligation; later old
frontier/fuel steps were skipped, with run 48626134548 retaining their latest
results. Integration passed four tests / 33 scenarios with empty formatting
output. The source guard preserved 29 production inputs and 200 inherited
verification files; the baseline driver digest is unchanged. Full verified
artifacts, original diagnostics and receipt are in `evidence/run-48627875894/`.
See M1_EXTENT.md for the exact predicates, their dependencies and the next
annotation-first VM path.
The primitive is now usable under its reviewed premises, but the original
caller and the independent VM length equality remain unproved. M1 stays open.

## Immutable constructor acceptance complete; original caller diagnostic prepared

[Run 48626134548](https://github.com/sji005/wasmtime/actions/runs/48626134548),
source `22458fc31b76a6914260094eccc16cff9fcd34e0`, passed all 22 isolated
constructor controls: eight positive cases each checked one body with zero
trusted/ignored, and fourteen Rust-compilable expected refinement rejections.
Exact borrowed reconstruction passed with seven constraints; its zero-length
return was rejected. Generic T, u16 byte capacity, empty and ZST coverage all
passed. The reviewed specification is unchanged across the three attempts,
SHA-256 `82e665dca683d6b027b670ef21fb773341fa609d54488b63e7b7554ea16ce3a0`.

Unchanged M0 and inherited metadata controls passed. The original-text fuel
guard and missing-guard control both passed their harness gates (one checked,
5184 excluded/trusted, zero ignored, two constraints for the positive). The
environment job still failed at the historical M1 frontier: that probe keeps
inherited specs only, so its exact constructor and independent VM equality
remain open. This does not contradict the separately loaded primitive result.
Integration passed all four tests / 33 scenarios, with empty rustfmt output.
Full digest-verified archives and selected logs are retained under
`evidence/run-48626134548/`; the preceding annotation failure is preserved
under `evidence/run-48625493603/`.

The next `m1_constructor_callers.py` experiment requires the complete accepted
report and matching source/binary hashes before loading the new primitive into
only the selected Wasmtime Flux invocation. It checks exact original data()
text in the full-crate file-relocated snapshot, with no new VM or local-helper
contract. Constructor caller premises remain proof targets. No local compile,
solver or test has run; M1 remains open.

## No-wrap implication checked; empty-control annotation corrected

[Run 48625493603](https://github.com/sji005/wasmtime/actions/runs/48625493603),
source `4add231f26e58552cf6056caf2d9c9b049a80daf`, passed unchanged M0 and
repeated the bounded constructor controls. The no-wrap implication checked
without the new spec (one body / one constraint), while the false strict
upper-bound postcondition was rejected. Constructor calls without an explicit
no-wrap premise also passed through the existing capacity implication.
Omitting allocation lower bound and comparing u16 element count directly
with byte capacity were both rejected by constructor precondition.

The empty positive then stopped on an annotation error: this pinned Flux does
not bind a named `width` for later expressions when written `width: usize[0]`.
Ordinary Rust passed. This is a diagnostic annotation issue, not a constructor
proof failure or checker crash. The retry writes `width: usize` with an
additional `width == 0` requirement, preserving the intended premise. The
external specification remains byte-identical. Remaining empty/ZST and
borrowed controls did not run; M1 remains open.

## First constructor controls: numeric positives pass; redundant control corrected

[Run 48623821936](https://github.com/sji005/wasmtime/actions/runs/48623821936),
source `2b0744b4eeedac78bf4cbc40057ac2af95e2c919`, passed unchanged M0 and
compiled the new external primitive. Bounded u8, u16, unit/ZST and generic T
callers each checked one body, zero trusted/ignored; generic T solved four
constraints. Wrong length and wrong ZST element count were rejected by
postcondition; omitting capacity, alignment, non-nullness or isize bound was
rejected by constructor precondition. Every generated case compiled as Rust.

The environment job stopped because the harness incorrectly required omission
of the explicit nonwrapping premise to fail. That case passed one checked
body / one constraint. Pinned Flux already assumes `p.addr + p.size <=
usize::MAX` for all raw pointers; together with byte capacity this implies
nonwrapping. Its source/blob and invariant tests were read and hashed. This
corrects the earlier review's suspected as_ptr gap, with no spec change.

The retry replaces that invalid negative expectation with a positive implication
and a false strict-upper-bound control, then resumes remaining lower-bound,
byte-unit, empty/ZST and borrowed controls. The specification and strict flags
are unchanged. Later M1 checks were skipped in the first run. Integration
passed independently. Full archives and the original stopped report are retained
under `evidence/run-48623821936/`. M1 remains open.

## Authorized immutable constructor extension: acceptance run pending

The user authorized proceeding with the reviewed narrow immutable primitive.
`immutable_slice_specs.rs` now declares the exact element-count result with
generic byte capacity, non-null/aligned pointer, allocation lower bound,
isize-size and nonwrapping address premises. Initialization, provenance,
lifetime and sharing remain explicit T-RUST/T-LINMEM obligations. No local
helper or VM getter becomes trusted.

`check_immutable_slice_specs.py` will repeat unchanged M0 first, compile/hash
the spec separately, and run ordinary/Flux positive and omitted-premise controls,
including generic elements, byte-versus-element capacity, empty and ZST cases.
It also repeats exact borrowed reconstruction with the reviewed possibility
of an open nonwrapping premise. It exports no new spec to other probes.
No compilation, check or formatting has run locally. Runner results are pending;
the existing M1 gaps and historical results below remain unchanged.

## Original-text fuel subtraction guard checked with a real arithmetic control

[Run 48525222008](https://github.com/sji005/wasmtime/actions/runs/48525222008),
source 9bdb89be734af73c4e75d925c7ca46918cdc0ff2, passed ordinary compilation
of the exact original consume_fuel method in the full WASI snapshot. The
corrected source/output paths isolated exactly one checked body, 5184
excluded/trusted bodies, zero ignored, and two solved constraints. Removing
the guard compiled as ordinary Rust and Flux rejected the unsigned subtraction
at fd_write_m1_fuel.rs:6 with E0999 arithmetic operation may overflow.

The environment job still failed: its control gate expected the literal word
underflow, while this pinned checker uses overflow for the subtraction. The
original report/logs are preserved unchanged. The continuation corrects only
the diagnostic match to accept over/underflow at the same subtraction. Rust
source, mutation and checker flags are unchanged; that classification-only
fix was not recompiled. The positive and genuine negative logs support the
local guard result, not a claim that the historical job succeeded.

Independent integration passed all four tests / 33 scenarios, with empty
formatting output. The later extent-frontier step was skipped after the gate
failure; run 48520900450 remains the recorded result for those gaps. No new
checker crash occurred in this attempt. No trusted specification or production
runtime body changed.

Scope: the existing guard prevents arithmetic failure in the subtraction.
This is an original-text snapshot/default-contract result, not a checked exact
fuel state transition, success/error equivalence, array charging composition,
guest-memory footprint or complete M1 theorem. Selected VM extent, exact
immutable constructor length, generic pointer sorts and generated accesses
remain open. The constructor proposal awaits the user's decision under the
plan's explicit specification/trust discussion rule.

Full digest-verified artifacts and logs:
[evidence/run-48525222008](evidence/run-48525222008/). SHA-256 environment
fc43277e2e478fc9529b6316bd2c2ecb2242fe4f4a29f25831668e0c1a72d74d;
integration 44fc3e415218c15b97af6e36fa9f88db13003d40d398351e1596f7626405aa74.

## Fuel path-normalization attempt: temporary-directory infrastructure failure

[Run 48523987333](https://github.com/sji005/wasmtime/actions/runs/48523987333),
source f0b9e8a6966a43d07dcb3aae25607f1a39732b63, passed ordinary compilation
with compiler working directory `/`. Flux then panicked creating a temporary
directory there: PermissionDenied at global_env.rs:80. This is an output-path
infrastructure failure before the selection experiment produced a result,
not a refinement rejection or recurrence of the bitflags type error. There
was no positive fuel summary or mutation. Integration passed four tests /
33 scenarios. Full digest-verified archives and logs are in
[evidence/run-48523987333](evidence/run-48523987333/).

The pinned flags source provides lean-dir, defaulting to `./`; global_env
creates a temporary directory there even with Lean checking off. The next
retry sets this existing output option to the absolute case artifact path.
The source context, body, glob, checker and strict verification settings stay
as in the last attempt. No permissions are changed. Ordinary compilation and
the exact-count/underflow control gates still apply. See M1_EXTENT.md.

SHA-256: environment
1c4ebe7aa67d6a241d055ab9191dfb9db4d79f6507a769f56a2b0e25b3ebd56b;
integration cc67b63c461a0c06e81006c042c83874b0c0b8097c335c9561d6fd74106bf4de.

## Full WASI fuel attempt stopped on unrelated macro selection

[Run 48522957315](https://github.com/sji005/wasmtime/actions/runs/48522957315),
source d507c9d2aaac91281749964688d21ed49cf86020, passed ordinary compilation
of the full WASI fuel snapshot. Stock Flux conservatively included foreign
bitflags definitions while applying the file glob, then emitted an unrelated
bounds diagnostic and crashed at filesystem.rs:130 OpenMode expansion:
`incompatible base types: InternalBitFlags - <OpenMode as PublicFlags>::Internal`
in refineck/type_env/place_ty.rs:917:47. The attempt stopped before a positive
fuel summary or missing-guard mutation. No fuel proof or unsafe finding is
claimed. Independent integration passed four tests / 33 scenarios; runner
formatting is empty after the archived patch was applied.

The exact case status in the original report is checker-crash. Its exception
handler overwrote the top-level status to infrastructure-or-control-failure;
that evidence is preserved verbatim and the handler is fixed separately.

The next supported-selection experiment changes only the selected compiler
process's working directory to `/`, preserving absolute source, dependency,
log and output paths. Its glob is relative to that directory. Registry real
paths can then normalize under the working directory instead of taking the
pinned selector's conservative outside-directory inclusion branch. Ordinary
compilation must pass first, and success still requires exactly one checked
body, zero ignored, then a real underflow rejection for the missing guard.
Cargo stays in the repository. No checker patch, ignored/trusted annotation,
new primitive specification or production edit is introduced.

Full digest-verified archives/logs:
[evidence/run-48522957315](evidence/run-48522957315/). SHA-256 environment
b25c64b51ab0ad12bf1377fa392509c6c062b558a8615cc08c982ed9aeb4407e;
integration aaef9b16548fcca5aa54ad55f1c8441ae07d1b50839510492bf4504a73db3b9e.

## Constructor and VM-forwarding gaps separated; 33 binding scenarios pass

[Run 48520900450](https://github.com/sji005/wasmtime/actions/runs/48520900450),
source 755f33ad12d7e7a3f721e69335d7cfb01063a91b, passed preservation, M0,
inherited specialized metadata arithmetic/controls and independent integration.
All four regression tests passed, covering 33 scenarios. The 14 new M1 cases
confirmed metadata/result alignment, zero-count behavior, first-nonempty
stopping, bad-descriptor/error ordering, fuel exhaustion and exact fuel.
The runner formatting patch is archived and applied in the continuation.

| Diagnostic | Observed result |
| --- | --- |
| Exact borrowed-slice identity | 1 checked, 0 trusted, 0 ignored; wrong-length Rust control rejected by Flux |
| Borrow-based immutable reconstruction, weak isize bound | 1 checked, 0 trusted, 0 ignored; 1 constraint |
| Same reconstruction, exact input length | Ordinary Rust passed; E0999 at from_raw_parts result postcondition |
| Original-text VM lookup comparison, without slice construction | Ordinary Rust passed; E0999 at expected == definition.current_length() |
| Generic GuestPtr::add annotation | Mismatched sorts: associated Pointee::Pointer sort is not resolved to the arithmetic sort |

The reconstruction takes a real &[u8] and ties the output lifetime to it, so
the constructor diagnostic does not depend on manufacturing validity from a
numeric address. Its exact positive failed; no constructor mutation was run.
The separate VM snapshot selected len, internal_data_size, current_length
and an untrusted comparison caller. The failing group has no passing summary;
do not claim four accepted bodies. Neither experiment crashed the checker.

Thus adding only a constructor length specification could not establish the
matching stable VM extent. Conversely, VM forwarding alone cannot recover
the missing primitive result relation. Generic-pointer sort resolution is a
third, separate specification/checker obstacle, not an arithmetic rejection.
All production bodies and trusted boundaries remain unchanged. M1 is open.

Full digest-verified archives and selected sources/logs are retained in
[evidence/run-48520900450](evidence/run-48520900450/). SHA-256: environment
902a0969aa44f55462d80d70e1911ade6408d514026a8e816704cd942dcfc233;
integration 05eeee55011d279c17cdcfcce9d1eab47dd4cc60987360d22fe491ee66e02548.
The immutable primitive proposal is written in
[IMMUTABLE_SLICE_CONTRACT_REVIEW.md](IMMUTABLE_SLICE_CONTRACT_REVIEW.md);
it is unimplemented and would require the plan's boundary discussion.

The next independent M1 check isolates the exact original consume_fuel body
in a full WASI snapshot and tests its subtraction guard. It adds no production
annotation or trusted specification. A missing-guard mutation runs only after
the positive passes and must be Rust-compilable and rejected for underflow.

## Next M1 diagnostic frontiers prepared

The continuation separates the exact immutable raw-constructor result from
same-memory VM extent forwarding. m1_frontier.py checks a borrowed-slice
identity/control pair, weak/exact immutable reconstruction, and four selected
original-text VM forwarding/caller bodies. No new trusted primitive, local
trust attribute, production edit or checker change. The original-binding test
adds 14 M1 metadata/fuel/result-ordering cases. All results are pending Actions;
see [M1_EXTENT.md](M1_EXTENT.md) for the exact scope and acceptance rules.

## Generic GuestPtr addition diagnostic: associated sort remains open

A file-isolated full Wiggle snapshot retains the exact `GuestPtr::add` body
and adds an untrusted, conditional success-value annotation. The diagnostic
checks the original arithmetic under the existing `GuestType` layout
relationship, without requiring `Ok` or modifying production code. Checked
count and excluded dependencies are recorded; wrong-base and wrong-stride
mutations run only after a positive.

Run 48519947627 compiled the snapshot as Rust, but Flux rejected the annotation
with E0999 `mismatched sorts`: `p.pointer` remained an abstract
`<T as Pointee>::Pointer::sort` rather than an integer. It did not check the
body; no mutations ran. A follow-up snapshot repeats the method's existing
`GuestType + Pointee<Pointer = u32>` bounds on its enclosing impl, leaving
the method text and body unchanged. This is a separate structural snapshot,
not a proof of the original impl arrangement.

[Run 48520697322](https://github.com/sji005/wasmtime/actions/runs/48520697322),
source `1f70873b35e8e62d07ac84139a547037215d8447`, compiled that follow-up
as Rust, but Flux reported the same mismatched-sort diagnostic at `p.pointer`.
Neither attempt produced a checked-body summary or ran mutations; the generic
success contract remains open. M0 and integration passed on both runs; the environment
jobs failed at the existing immutable extent witness. Both complete archives
and selected logs were independently digest-checked and retained in
[run-48519947627](evidence/run-48519947627/) and
[run-48520697322](evidence/run-48520697322/).

## Metadata arithmetic and Ciovec layout checks

[Run 48517863473](https://github.com/sji005/wasmtime/actions/runs/48517863473),
source `7206dd258b4e24e1c623d12b4478002325c41af9`, passed M0 and the
unchanged inherited specialized iovec arithmetic checks and controls. The
partial successful-offset contract checked three bodies and 15 constraints,
with zero trusted or ignored local bodies. Wrong-stride, wrong-field,
missing-bounds, wrong-base and partial wrong-stride mutations compiled as Rust
and were rejected by Flux. The stronger exact-success probe still failed E0999
at `and_then`; a successful value contract does not establish success.

Independent P1 integration passed, including three runtime tests and fresh
expansion. The generated Ciovec stride 8, alignment 4 and read offsets 0 and 4
matched the newly checked syntax anchors. This matches the specialized model's
layout but does not check the generic iterator, generated reader, typed loads,
or their composition. The environment job still failed at the same M1 extent
witness. No new specification or production body was changed.

Both artifact archives were independently digest-checked and retained in
[evidence/run-48517863473](evidence/run-48517863473/). M1 remains open.

## Immutable constructor diagnostic: exact length remains open

[Run 48515830430](https://github.com/sji005/wasmtime/actions/runs/48515830430),
source `b3ecca6b1de58075490233ce0fd20be270322c56`, passed source preservation
and M0. The isolated immutable constructor compiled as ordinary Rust, but
stock Flux reported E0999 at `std::slice::from_raw_parts(start, width)`:
`a postcondition cannot be proved`. The diagnostic supplied a bounded-pointer
premise and asks for a returned slice of exactly `width`; it did not derive
allocation validity, provenance or lifetime from Wasmtime. The wrong-width
mutation was not attempted because the positive failed. This is a separate
open primitive obligation, not a production-body proof or a runtime bug.

The file-isolated M1 witness again failed, so M1 remains open. The diagnostic
added no trusted specification. Independent integration passed all three
runtime tests, package checks and fresh ABI capture. The environment artifact
has SHA-256
`f5d8538797cd9dfb4b4be47f846b0c6ba77dced7cf483d2888303dfc1b1e35e8`;
the integration artifact has SHA-256
`e1881fd88458cabe088c63e1140b80c1c1db5da25d5238e8fdac8eb262c561bf`.
Both downloaded archives were independently digest-checked and retained in
[evidence/run-48515830430](evidence/run-48515830430/).

## Immutable isolation complete; exact extent comparison remains open

[Run 48513013948](https://github.com/sji005/wasmtime/actions/runs/48513013948),
source f87d6dc8468a04eaf1161fd3b955f8c1df56d5da, completed the corrected
verification-only bool[true] witness. Source preservation and M0 passed with
the unchanged pinned checker. The independent integration job passed all
package checks, three tests (19 scenarios) and fresh ABI capture; formatting
was empty. All four snapshot ordinary Rust compilations passed.

| Isolated check | Stock Flux result |
| --- | --- |
| len | 1 checked, 4325 excluded/trusted, 0 ignored, 0 constraints; default contract only |
| data | 1 checked, 4325 excluded/trusted, 0 ignored, 1 constraint; existing <= isize::MAX contract only |
| True-result witness | E0999: comparison postcondition cannot be proved |
| Combined len/data/witness | Same E0999 at the witness; no passing group summary |

The precise failure is fd_write_m1_witness.rs:10, `bytes.len() == expected`,
against its bool[true] postcondition at line 6. This establishes a normal
open refinement obligation, not a checker crash or demonstrated runtime bug.
The previous assert!-based witness did not enforce this obligation. No new
mutation was attempted because the corrected combined positive failed.

The accessor checks are limited snapshot results under existing dependency
contracts. len has no exact-extent contract, and data's isize bound does not
relate its returned length to len, selected VM identity or raw-constructor
capacity/provenance. Mutable methods remain present in the full snapshot and
excluded from these checks; their prior failures remain open. The failing
groups have no successful checked/trusted summary, so no count is inferred
from the absence of other errors.

The isolation request is complete using stock file globs, with no production
body edit, checker patch, new trusted specification or verifier relaxation.
M1 remains open. The next annotation-first step is to represent the same
selected memory extent through len's lookup and data's VM definition lookup,
then check both original accessor contracts and this explicit caller result.
Do not assume their equality or add an unchecked local bridge. Allocation
identity, the immutable raw constructor, metadata and result store retain
their separate obligations; any new primitive/trust remedy needs review.

Both full archives and selected logs are retained in
[evidence/run-48513013948](evidence/run-48513013948/). SHA-256 matches GitHub:
environment 44e0d758a8c12b186a2652558b04a63ab53dd2dba820383d63f5b6a22fb00b31;
integration 3af0d2313de77b5499b8e366b0b91d66620954c38a8f0ca4d5350ab8b141a5cf.

## File isolation worked; ordinary assert did not enforce the witness

[Run 48510681480](https://github.com/sji005/wasmtime/actions/runs/48510681480),
source 3fcc4c541549326545ed9ec864208e2bea29edcb, passed source preservation,
M0 and independent integration (three tests, 19 scenarios). All four positive
snapshot groups compiled as Rust and completed Flux. Exact counts were
1 checked/4325 excluded-trusted/0 ignored for each individual, and
3 checked/4323 excluded-trusted/0 ignored for the combined group. len and
witness solved zero constraints individually; data and combined solved one.
Mutable siblings remained present and were excluded by file selection.

The combined group also accepted the Rust-compilable assert!(false) control.
Therefore no equality or M1 proof is claimed: ordinary Rust assertions permit
panic, and the witness has no no-panic contract. The +1 raw-constructor length
control was rejected at the addition for potential usize overflow, not exact
extent, allocation provenance or slice capacity. No checker crash occurred.
The environment job correctly failed its control gate. Formatting was empty.

Both full archives and selected logs are retained in
[evidence/run-48510681480](evidence/run-48510681480/). Their SHA-256 values
match GitHub metadata: environment
579a4f250272af0a75cddb673f223110d346e457020384a0c2c993e8ef25db8e;
integration 771493fda34b14d49b78d1ce2c465992f6ee28de3f8c0b19c055e2f21d1d2e97.

The next run changes only the verification-only witness to return the
comparison under an explicit bool[true] contract. This creates a checked
postcondition using existing capabilities, without a trusted helper, checker
change, new primitive specification or production edit. Remote result pending.

## Immutable-only selection probe prepared

The user authorized isolating immutable MemoryRanges checks using existing
capabilities. The next Actions run uses stock file-glob selection on a labeled
full-crate structural snapshot: exact len/data method text is relocated into
included files, while all mutable methods remain present. Separate accessor,
caller and combined invocations require exact checked counts. No production
body, checker or trusted specification changes. See
[M1_IMMUTABLE.md](M1_IMMUTABLE.md) for selection rationale and acceptance gates.
The known Wiggle crash is not retried. Remote results are pending; no new
passing contract or milestone is claimed.

## Earlier December 10, 2026: isolated M1 runner staged

The M1 runner is updated to create runner-only immutable snapshots:
MemoryRanges removes mutable range siblings, while Wiggle removes
`as_slice_mut` and adds a diagnostic `slice_parts` accessor for testing.
No production body, Flux machinery, primitive specification or trust boundary
has changed. The next Actions run will determine whether these isolated
snapshots establish a positive gate. No M1 or fd_write proof is claimed.

The first staged run found an isolated-snapshot compile defect in
`Memory::data_range_mut`/`into_range_mut` removal. The snapshot boundary was
corrected so ordinary compilation can reach the intended immutable methods;
this infrastructure result is not an M1 proof.

The rerun then found an orphaned pair of snapshot doc comments after mutable
methods were removed. The runner now removes those comments in the diagnostic
snapshot; no original or production source changed.

The Wiggle snapshot then overremoved methods between `as_slice_mut` and
`validate_range`, causing ordinary compilation to lose alignment and `to_vec`
helpers. The isolation is now narrowed to remove only `as_slice_mut` and its
associated docs/attribute, while retaining the rest of the implementation.

The continuation run also exposed HIR owner-accounting ambiguity in the
MemoryRanges snapshot. The next runner build requires exactly one isolated
`len` and `data` owner plus the witness before it can count them as selected.

## December 10, 2026: isolated M1 run reached a normal refinement gate

[Run 48505669317](https://github.com/sji005/wasmtime/actions/runs/48505669317)
completed the MemoryRanges isolated snapshot and reached a Wiggle isolated
snapshot. Integration passed. M0 passed. The environment job did not pass
because M1 remains open.

| Check | Result |
| --- | --- |
| MemoryRanges snapshot ordinary Rust | Passed |
| MemoryRanges snapshot HIR discovery | Passed |
| MemoryRanges isolated snapshot stock Flux | Checked the witness locally; 1 checked, 4321 trusted, 0 ignored |
| MemoryRanges width mutation ordinary Rust | Passed |
| MemoryRanges width mutation stock Flux | Not rejected; mutation is not accepted as evidence |
| Wiggle snapshot ordinary Rust | Passed |
| Wiggle snapshot HIR discovery | Passed |
| Wiggle isolated snapshot stock Flux | Open E0999 at `memory.data()[range]` in `as_slice` |
| Associated-pointer crash | Resolved by the runner-only `slice_parts` snapshot |

The Wiggle diagnostic is now a normal refinement obligation, not a checker
crash: Flux cannot prove the slice indexing precondition for
`memory.data()[range]`. The snapshot does not establish exact payload length,
selected VM allocation identity or immutable constructor provenance.

No original production body, mutation, external specification or trust
assumption passed this run as a complete contract. M1 remains open.

## December 10: exact-owner selector run remained undercounted

[Run 48509738518](https://github.com/sji005/wasmtime/actions/runs/48509738518)
isolated and named the HIR owners `runtime::memory::{impl#13}::len` and
`runtime::memory::{impl#13}::data`, plus the witness. Ordinary Rust and HIR
discovery passed. The Wiggle snapshot passed ordinary Rust and HIR, then
reproduced E0999 at `memory.data()[range]`.

Stock Flux reported `1 checked; 4321 trusted; 0 ignored`, so only the witness
owner was counted despite exact HIR discovery finding three owners. This run
is not a passing MemoryRanges contract. It establishes no exact
data/len relationship and no payload/index proof.

Further owner-name iteration is no longer justified. The next valid M1 step
requires a checker-selection remedy or a separately approved snapshot/spec
boundary, not repeated name guessing.

## M1 reached original bodies; stopped at the associated-pointer checker crash

[Run 48493403221](https://github.com/sji005/wasmtime/actions/runs/48493403221),
source a2a08be3b15906703e882429abd73243d944dd14, completed the corrected
probe. The environment job failed at M1; the independent integration job
passed. Both M1 snapshots compiled as ordinary Rust and HIR discovery worked.
No positive M1 contract group passed and no mutation was attempted.

| Check | Result |
| --- | --- |
| Source preservation | Passed: 29 production inputs, 200 inherited verification files, 14 ledger edges, exactly two new Flux attributes |
| M0 controls and baseline identity | Passed with unchanged driver hash and the same solver binary accepted in M0 |
| Original Wasmtime group | Ordinary compilation passed; stock Flux reported open refinements in the selected mutable sibling into_range_mut |
| Original Wiggle group | Ordinary compilation passed; stock Flux crashed on the original immutable as_slice body |
| Binding integration | Successful job: package checks, existing fd_write regressions and fresh expansion completed |

All three binding tests passed again (19 scenarios). The runner's formatting
patch was empty and fresh ABI capture reported a clean working tree.

### Exact diagnostics and interpretation

The Wasmtime name selector explicitly included all six methods of the
MemoryRanges impl plus the untrusted extent witness. Flux emitted E0999 at
memory.rs:1783 for the pointer-add capacity precondition and at 1782 for the
mutable slice's exact returned length in into_range_mut. These are the
inherited mutable-helper obligations. No separate accepted result for
immutable data(), its isize::MAX bound or the same-receiver extent assertion
can be claimed from this failing group. In particular, absence of an emitted
diagnostic at a particular method is not a passing contract result.

The Wiggle selectors included as_slice, as_slice_mut (a prefix sibling) and
validate_range. The crash is located at the original immutable as_slice,
lib.rs:141-149, in Flux ghost_statements/fold_unfold.rs:567:26:

```text
implicit downcast of non-struct:
Alias (Projection, Pointee::Pointer, <[u8]>)
```

This reproduces the associated tuple-pointer representation limitation
observed in the frozen fd_read experiment. It is a checker failure, not a
refinement rejection or a demonstrated runtime defect. The attempt stopped
on that crash, preserving exact source snapshots, commands and logs. No
compiler patch, raw-dereference relaxation, new external specification,
trusted local body or production refactor was adopted.

The final environment archive matches GitHub's published SHA-256
2d55b7504394361368a57b6cb48ea9df2bd24b5e5f2994fb7d56d2da1da608b5.
Artifacts and selected logs are retained under
[evidence/run-48493403221](evidence/run-48493403221/).
The integration archive also matches published SHA-256
9a1fbe745639620b2100422ad18ca1ae54d146b447de88a851a34a9626a117cc.

M1 remains open, including metadata reads and the generated result store.
Before another production/body/machinery workaround, review the concrete
choices in [M1_REVIEW.md](M1_REVIEW.md). The two earlier launches below were
pre-Flux harness failures; they establish no production verification result.

## Second M1 launch: HIR-reference deduplication before Flux

[Run 48492436132](https://github.com/sji005/wasmtime/actions/runs/48492436132),
source 3c984ccf3c, passed the first snapshot's ordinary compilation. HIR
collection succeeded, but discovery counted repeated references to the same
caller definition as distinct owners and stopped with Missing unique
extent-witness HIR owner. Again no M1 Flux invocation occurred. The parser
now deduplicates DefPaths. HIR debug paths use impl numbers; stock Flux uses
user-facing def_path_str names, so selection now names MemoryRanges and the
unique caller explicitly, recording the complete small impl's method owners.
Wiggle uses the existing bare method-name selector form and records prefix
siblings. These are harness/coverage corrections, not checker modifications.

The second environment archive matches published SHA-256
561054530b7d99259fc7d767d2931f5936e431f3b2c7b3515d9cdaab06b361f1.
Both pre-Flux attempts remain infrastructure failures, not proof results.

## First M1 launch: caller documentation failure before Flux

[Run 48491924856](https://github.com/sji005/wasmtime/actions/runs/48491924856),
source e75e8257c6, passed preservation, M0 controls and unchanged primitive
specification compilation. The first M1 ordinary compilation then failed:
`error: missing documentation for a function` at the appended verification
caller, memory.rs:1794, due to the crate's existing deny(missing_docs) lint.
No M1 Flux invocation or mutation occurred. This is a harness error, not a
production proof failure. The snapshot caller's comments are changed to doc
comments; the lint, production bodies, contracts and verifier settings stay
unchanged. Infrastructure failures now also set the top-level report status.
The environment archive digest was verified against GitHub's published
SHA-256, 7c8dacecb7ce034607c6156a9a885af791cad6dc5f0cd62b9cf8d9fa3bd5e2a3.

## First M1 immutable-access experiment prepared

Two registered Flux attributes are added to unchanged production bodies:
MemoryRanges::data must return at most isize::MAX bytes, and as_slice must
preserve its slice-backed memory bound and variant-dependent Some behavior.
These are necessary preliminary contracts, not selected-Ranges extent or
exact payload-length contracts. No new primitive specifications are added.

The runner-only m1_probe.py compiles real full-crate snapshots, discovers
inherent-method DefPaths from rustc HIR, and checks the original bodies with
stock Flux. Stock name selection uses substring matching; selected prefix
siblings (data_range/data_range_mut and as_slice_mut) are explicitly recorded
in matched_hir_owners rather than silently omitted from coverage accounting.
No source-position selection or patched checker is used.

The Wasmtime snapshot appends one untrusted caller asserting that data().len()
equals len() on the same borrowed MemoryRanges. This is not an assumed
postcondition or a reimplementation of either method. It exposes the exact
extent-composition obligation without adding a trusted VM/provenance bridge.
The data probe disables std to avoid the inherited unrelated pagemap checker
crash; this is a diagnostic feature subset, not proof of the full P1 target.
The separate Wiggle check enables Wasmtime/std and includes validate_range.

Both cases require ordinary compilation first. A passing positive requires
a subsequent Rust-compilable width mutation to be rejected by refinement.
Open positive obligations skip mutations; crashes stop the attempt. Nonzero
workflow status remains visible and full diagnostics/snapshots are uploaded.
M0 controls repeat before M1, while the independent integration job repeats
the existing binding regressions. No M1 result is claimed until observed.

## First Actions run: M0 passed; production theorem remains open

[Run 48479901236](https://github.com/sji005/wasmtime/actions/runs/48479901236)
checked source `740b5631cbf28fa2e9fb0b1c13a7a72a29dbe4cd`. It started
December 9 at 9:29 PM Pacific and finished at 9:41 PM Pacific. Both jobs
succeeded: environment in 11m 53s, integration in 4m 17s (11m 57s total).
All compilation, tests, Flux checks and expansion occurred on Actions runners.

| Gate | Observed result | Meaning |
| --- | --- | --- |
| Source preservation | 29 production inputs, 200 inherited verification files, 14 coverage edges; zero new production attributes | Parent production and inherited verification files match frozen inputs |
| Unmodified checker | Three positive bodies checked, six constraints, zero trusted/ignored local bodies | Arithmetic, slice and pointer smoke controls work; no production fd_write body checked |
| Negative controls | All three ordinary Rust compilations succeeded; Flux rejected overflow/wrong result, out-of-bounds indexing and oversized pointer copy with E0999 diagnostics | Real refinement/bounds rejections, not unsupported syntax or infrastructure failures |
| Package compilation | Wiggle all-features and WASI no-default-features+p1 passed on Linux x86-64 | Original production bodies compile in the intended configuration |
| Binding regressions | Three Rust tests passed; 19 scenarios in total | Concrete metadata/payload/result, stdout/stderr, chunking, direct/worker and append behaviors match expectations |
| Fresh ABI expansion | P1 wrapper, Ciovec GuestType reader and both sync/async linker closures captured | Actual layout, selected-memory setup and result/error ordering inspected |

### Runtime and ABI observations

The stdio test covers seven scenarios for each of stdout/stderr: exact fit,
truncated metadata, invalid payload, invalid output pointer, result/payload
alias, result/metadata alias and all-empty ciovecs. Invalid metadata/payload
produces no stream output in these cases. An invalid final result pointer
traps after output has already been emitted. Successful alias cases emit the
original payload and then overwrite the result's four guest bytes. All-empty
input skips an invalid unused payload pointer and stores zero.

The chunk test writes 8193 bytes through stdout (4096 + 4096 + 1 according to
the inspected implementation) and preserves guest bytes except the result.
The file test covers direct and worker configurations, each with positioned
and append writes, checking both whole guest memory and file contents.
This does not force the append adapter's fallback syscall/error branches.

Fresh expansion confirms Ciovec stride 8, alignment 4 and two u32 field
reads at offsets 0/4. Both linker closures select the caller's export named
memory and construct GuestMemory::Ranges for unshared memory. The ABI awaits
fd_write, writes Size=u32 through arg3 only for Ok(e), and handles Err(e)
without that result store. These are source observations, supported by
concrete runtime cases, not universal contracts for the generated code.

### Toolchain and evidence

Flux driver SHA-256 remains the historical unmodified baseline:
`62b01678134af6140f98c3ee24ac407d42b3988cfc36e001936c64e4f3ec25f9`.
Rust is nightly-2026-10-22, commit `1a2c4797e`; Z3 is 5.3.3. The toolchain
cache missed and bootstrap took 11m 13s. The same locked Fixpoint source
revision was rebuilt with GHC 9.10.1; its new executable SHA-256 is
`bd4074c53e31972513a9fd6eb1caabf9d692e761a73a50c8f8c37b0ab610cd49`.
It differs from the prior run's executable; the receipt identifies this build
separately, and the controls passed. No historical binary-equivalence or
fully reproducible build claim follows from the same source/lock.

Both downloaded archives match GitHub's published SHA-256 digests:

- Environment: `ca703192da092b31065684133da57fed69eb66ff2382a16bac8728e80b2c0bef`.
- Integration: `442fe38403ceefd978340ff95eff647bf4ecd5829322fd81e95bae8bc4ccdede`.

Full archives, API job/artifact metadata, selected exact logs and generated
snippets are retained in [evidence/run-48479901236](evidence/run-48479901236/).

### Limits and next work

M0 is complete for this run. M1-M4 remain open; M5 remains excluded. The
Flux report explicitly records an empty checked_production_bodies list. No
new proof of fd_write, range validation, immutable slices, typed accesses,
OS adapter forwarding or async composition was attempted by this workflow.
No memory-isolation bug or proof failure was found in the tested inputs.

Runtime cases use the synchronous linker; async linker code was captured but
not independently executed. Fuel failures, invalid descriptors, misalignment,
arithmetic overflow, partial/erroring OS/stream writes, cancellation, append
fallbacks and other configurations need their own tests/proof coverage.

Ordinary builds emit inherited unexpected-cfg(flux) warnings. The runner
formatted the regression source before compiling and retained a nonempty
rustfmt.patch. The generated capture correctly reports that test-only dirty
file; production remains unchanged. The formatting patch is archived for
later application, not silently applied during this analysis.

Next, annotate/check the unchanged selected-memory forwarding and immutable
payload access path with stock Flux, while tracking metadata and the generated
four-byte result store. Carry forward actual base/extent identity rather than
assuming bounds at a local wrapper. Apply the existing discussion rule before
new primitive specs, trust bridges, checker changes or production refactors.

## December 9, 2026: initial runner checkpoint prepared

Branch `flux/fd-write-memory-isolation` starts at fd_read checkpoint
`25eeac815c`. The fd_read experiment and its evidence are retained unchanged.
No new production body, attribute, primitive specification, checker patch,
proof flag or trust-boundary expansion is introduced by this checkpoint.

Prepared: source/coverage manifests, annotation registry, preservation guard,
fresh fd_write ABI capture, original-binding boundary regressions, and a
dedicated two-job Actions workflow. See [PLAN.md](PLAN.md) for milestones.

| Milestone | Status |
| --- | --- |
| M0: source freeze and runner controls | Prepared; remote result pending |
| M1: selected memory, metadata and output store | Open |
| M2: direct immutable file input and append | Open |
| M3: owned worker and stdout/stderr chunking | Open |
| M4: full ABI/error/alias composition | Open |
| M5: shared memory, Windows, 32-bit hosts | Excluded initially |

Local compilation, tests and solvers have not been run. The first remote
checkpoint must report each environment, compilation, runtime and expansion
result separately. Inherited fd_read results do not establish fd_write safety.

The known fd_read gaps include selected VM base/extent forwarding, pointer
reconstruction, raw-slice length, generic GuestPtr representation, exact Option
success and async composition. These remain visible; no workaround is adopted.
