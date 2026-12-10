# Plan: verify original fd_write memory isolation with Flux

Prepared December 9, 2026, from fd_read checkpoint `25eeac815c`.
Execution host: GitHub Actions Ubuntu 24.04, x86-64 Linux. Read the exact pins
in [../flux/pins.json](../flux/pins.json); do not adopt a newer moving nightly.

## Objective and preservation rule

Verify every guest-memory read/write reached from the generated Preview 1
`fd_write` entry. For selected memory length L, guest offset o and byte width n:

```text
0 <= o <= L
0 <= n <= L - o
```

Use mathematical values with strict machine-overflow checking. Preserve the
actual half-open policy, exact fits, empty cases, conversion widths and
alignment. Numerical bounds do not prove provenance, lifetime or exclusivity.
Keep memory identity tied to the caller's selected export and store.

## Continuation rule

Never modify Flux. All historical modified-compiler results are invalid as
verification evidence, including inherited fd_read results. Preserve the
archives for diagnostic history only; do not reuse their passing summaries,
contracts or coverage as proofs. Use the stock pinned verifier for accepted
results and keep annotations as the first approach.

On unexpected Flux failure, stop, show the exact diagnostic and propose a
behavior-preserving production-code workaround for user review. Do not apply
the workaround until reviewed and approved. Do not relax proof restrictions,
weaken contracts or broaden trust. Discussion is not permission to make those
forbidden changes. This rule supersedes any older paragraph suggesting a
checker patch, restriction change or trust expansion could be a continuation.

Preserve production bodies until a specific workaround is approved. Then
preserve the baseline, exact reviewed patch and before/after hashes. Check the
actual revised production bodies and callers on Actions, with unchanged proof
obligations and restrictions. A transformed diagnostic snapshot remains only
snapshot evidence until connected to those production bodies. Never assume an
unchecked helper safe. Register an approved production patch precisely in the
source guard; do not replace preservation checks with a blanket exception.

The immutable-only primitive approved before this rule is part of the current
fixed trust boundary, with its source hash and full premises recorded in
IMMUTABLE_SLICE_CONTRACT_REVIEW.md. This rule authorizes no further primitive
contract, VM bridge or other assumption. The inherited mutable proposal remains
unimplemented and is not an available trust-expanding continuation.

## Continuation checkpoint: December 10, 2026

Application to M1: the user approved the concrete production tuple accessor in
M1_REVIEW.md and M1_PRODUCTION_WORKAROUND.patch. It is applied with a checked
exact-pair identity annotation and precise source-guard registration. The
Actions run 48636919385 compiled the production helper ordinarily, then Flux
rejected its exact identity annotation because the associated pointer sort has
no visible tuple fields. The attempt stopped before mutations/caller checks.
M1_REPRESENTATION_REVIEW.md records the exact diagnostic and a separate unapplied
production candidate requiring user review. Do not retry or weaken the identity
contract while this review is pending. The known
generic add sort failure is not retried. Ordinary VM constructor-precondition
failures remain open obligations; the accessor does not discharge them.

Current continuation: the reviewed immutable `from_raw_parts` primitive passed
all 22 isolated acceptance controls in run 48626134548. Exact borrowed length
and its wrong-length rejection passed without changing as_ptr; stock pointer
invariants supply the nonwrapping implication. Run 48627875894 validated that
report and the source/artifact hashes, then applied the primitive to exact
original data() text. Its VM pointer/extent call premises failed normally.
The next annotation-first path and restrictions are recorded in M1_EXTENT.md.
This does not close
the independent VM forwarding or generated-access obligations. The older
checkpoint paragraphs below are retained as history; STATUS.md is authoritative.

The next experiment separates the two extent frontiers described in
[M1_EXTENT.md](M1_EXTENT.md), using existing specifications and exact-text
snapshot relocation only. It also exercises 14 additional original-binding
metadata/fuel/result boundary cases. No new primitive/trust specification is
authorized or added by this continuation. Runner outcomes are pending.

Latest checkpoint: run 48513013948 completed the immutable isolation request
using stock file globs on exact-text full-crate snapshots. M0 and independent
P1 integration passed. len/data each completed their limited checks, while
the explicit bool[true] comparison caller failed its postcondition normally.
No crash occurred; no mutation ran after the failed combined positive.
M1 remains open. Next, investigate checked extent-forwarding annotations;
do not assume getter equality or silently specify the raw constructor.
See STATUS.md and M1_IMMUTABLE.md. The earlier steps below are retained as
the diagnostic history and acceptance criteria.

Current state: M0 and the independent binding integration gate pass. Run
`48493403221` reached original M1 bodies: the MemoryRanges probe found open
mutable-sibling obligations, and the Wiggle probe crashed on the associated
pointer representation in the unchanged `as_slice` body. No M1 positive or
mutation gate passed. M1-M4 remain open, and W01-W13 in `coverage.json`
remain open or excluded. The worktree is clean.

The older diagnostic-only steps below remain historical. Never patch the
checker or relax restrictions, even after a positive gate. Further production
changes follow the review rule above; contracts and trust cannot be weakened
or broadened to obtain a positive gate.

1. **Isolate exact M1 original bodies.**
   - Establish the pinned checker's exact-owner/include behavior and isolate
     `MemoryRanges::len`, `MemoryRanges::data` and the verification-only
     extent witness from `data_range`, `data_range_mut` and `into_range_mut`.
   - Treat no diagnostic from an unselected sibling as neither pass nor fail;
     record the exact HIR and Flux-selected owner set.
   - If exact selection cannot isolate the original bodies, stop and record
     that limitation without broadening trust or changing production source.
   - Separate an immutable `data`/`len` result from exact VM allocation,
     selected export/store identity and exact payload length.

2. **Diagnose associated-pointer handling in an isolated snapshot.**
   - In a runner-only snapshot, try the concrete `slice_parts` accessor shape
     proposed in `M1_REVIEW.md`; keep the snapshot's accessor observable,
     checked and separate from the original body.
   - First require ordinary Rust compilation and a positive Flux check.
   - Only after a positive snapshot pass, add Rust-compilable mutations that
     remove identity guards or alter offset/length input. Rejecting a snapshot
     mutation may validate that snapshot shape only, never the unchanged
     original body.
   - Do not apply an accessor refactor to production in this step.

3. **Gate M1 only after positive original/snapshot composition.**
   - Prove or explicitly leave open selected-memory export/store/extent
     forwarding, complete Ciovec field reads and iteration, first-nonempty
     selection, metadata-pointer arithmetic/alignment and the generated
     four-byte `nwritten` store.
   - For each body, record expected and selected HIR owners, positive result,
     mutation result, checked/trusted/ignored counts and exact diagnostics.
   - If M1 cannot pass under stock Flux, stop and classify this as an
     infrastructure/checker limitation or a new open refinement obligation,
     not an unsafe finding.

4. **Resume the remaining milestones incrementally.**
   - M2: immutable `as_slice`/raw constructor, direct file and append
     adapter; establish narrow OS slice/count contracts before composition.
   - M3: worker-owned capture and stdout/stderr owned 4096-byte loop.
   - M4: compose metadata, payload, result-store, aliases and error/control
     exits only after M1-M3 have separate evidence.
   - M5 remains excluded until the Linux x86-64 unshared theorem is complete.

Acceptance for the current phase is a green M0 plus an isolated M1 result:
one exact positive owner set, mutation gates for any claimed helper, and no
silent addition of VM, pointer, primitive or Option success assumptions.

## Staged runner implementation

The current workflow runs the file-glob immutable-only probe documented in
[M1_IMMUTABLE.md](M1_IMMUTABLE.md). It retains every method in the copied
crate and relocates exact len/data text to included files for stock selection.
It separates each accessor, the caller and their combined group, requiring
exact checked counts. The earlier removal/accessor diagnostic harness below
is retained for reproducibility, but is not run by this continuation.

The earlier M1 runner created two explicit runner-only diagnostic snapshots:

- MemoryRanges snapshots retain immutable `len`/`data` and the extent witness
  while removing mutable range methods from the snapshot.
- Wiggle snapshots retain `as_slice` and `validate_range`, remove
  `as_slice_mut`, and add only a runner-only tuple accessor before testing.

These snapshots are not production bodies or trust specifications. Their
source hashes, exact selectors and ordinary/Flux outcomes remain separate
from the original-body report. The current run still needs to pass ordinary
compilation and Flux before mutations are attempted.

Run `48505669317` resolved the snapshot infrastructure issues. The
MemoryRanges snapshot compiled ordinarily, and stock Flux checked a witness
case. Its Rust-compilable width mutation was not rejected, so no contract
pass is claimed. The Wiggle snapshot compiled ordinarily and through HIR,
then reached a normal open E0999 at `memory.data()[range]`; it no longer
crashes on the associated-pointer representation. This leaves M1 open and
does not establish the exact payload, selected-allocation or immutable
constructor obligations.

Run `48509738518` confirmed exact HIR owner discovery but stock Flux still
counted only the witness. Do not iterate owner strings or broad-select the
whole impl. The next M1 work needs a concrete selection remedy or an approved
snapshot/specification boundary.

Run `48513013948` closed the checked-witness experiment: the file-isolated
`len` and `data` bodies passed separately, but the witness that required
`bytes.len() == expected` to return true failed E0999, and the combined
invocation failed for the same obligation. Mutations are not attempted after
the combined positive. M1 remains open; further work requires a new approved
specification or different evidence boundary.

## Actual path and effects

```text
generated P1 entry and selected memory
  -> first_non_empty_ciovec: fuel, iteration, generated Ciovec::read
  -> descriptor lookup
     -> file / direct: as_cow -> as_slice -> bounded immutable guest bytes
        -> positioned write OR append adapter
     -> file / worker: to_vec -> owned capture -> host write -> result
     -> stdout/stderr: as_cow -> split_at(min(remaining, 4096))
        -> owned Vec chunk -> blocking_write_and_flush -> repeat
  -> position bookkeeping / conversion / errors
  -> generated success branch writes Size=u32 through nwritten pointer
```

`fd_write` delegates to shared `fd_write_impl` with `FdWrite::AtCur`.
Only that reachable mode belongs to this theorem. `fd_pwrite` and its `At`
mode remain excluded even though they share implementation code. Append is
reachable from fd_write and must not be omitted. The selector processes the
first nonempty ciovec, not all payload buffers; all-empty input yields (0,0).

Metadata may be read before descriptor rejection. Host output may already
exist when position/stat/conversion fails or the final result pointer traps.
No rollback or absence of earlier effects follows from an error. Result,
metadata and payload pointers may alias. Derive result-store ordering from
fresh expansion rather than copying fd_read's observations as facts.

## Milestones and acceptance gates

### M0: source freeze, runner and actual ABI

Freeze current parent inputs and inherited verification machinery. Run the
new scope guard, unchanged checker smoke controls, ordinary package checks,
fd_write boundary regressions and fresh P1 expansion on Actions. Record
source SHA, target/features, commands, versions, binary hashes and full logs.
Preserve failure artifacts. A missing tool, checksum failure or checker crash
does not count as a rejected unsafe program or a memory-isolation finding.

Gate: each result is recorded separately; green infrastructure is not a
production safety theorem. Inspect generated Ciovec layout and result/error
branches before adding contracts.

### M1: selected memory, metadata and generated output store

Trace the export named memory through the store borrow, Memory handle, VM
definition and MemoryRanges. Relate full logical length and base to the same
allocation. Prove iteration stride, checked arithmetic, two complete u32
Ciovec field reads, alignment, first-nonempty selection and fuel/error exits.
Prove the four-byte nwritten store, not just the returned host integer.

Metadata bounds apply to each entry actually visited, not an assumed up-front
validation of the whole declared array. Run 48520900450 confirms that a valid
first nonempty entry at the last eight memory bytes succeeds even when count
includes a subsequent out-of-bounds entry. An empty first entry reaches that
next entry and traps. Fuel charges the declared array count before iteration,
then the selected payload length. Keep fuel limits separate from guest-range
validation. Errno exits skip the final result store even if its pointer would
be invalid; successful writes can emit output before a result-store trap.
These are original-binding observations to preserve in the eventual proof,
not universal contracts established by the tests.

Reuse fd_read's checked integer layout/range facts only with matching source,
features, checker provenance and demonstrated contract loading. Keep its
generic GuestPtr and associated-type limitations open. A conditional Some
value contract does not establish guaranteed Some needed by unwrap/expect.

Gate: original body contracts, Rust-compilable negative mutations, caller
preconditions and generated access footprints compose for this subpath.

### M2: direct unshared file payload reads

Check as_cow/as_slice and MemoryRanges::data, including the immutable raw
slice constructor, selected VM extent, valid references and slicing. The
mutable constructor gap from fd_read is relevant to typed result stores;
immutable payload reads need their own contracts. Distinguish full memory
length from payload length.

Review narrow OS primitive contracts for FileExt::write_at and the Linux
append adapter's pwritev2/fallback paths. Bound successful count by supplied
slice length and state input-read confinement and absence of guest writes at
the external boundary. Do not trust the whole append adapter: it wraps an
IoSlice, branches on errors, and may use fcntl/write fallback operations.

Gate: direct payload reads and result counts compose under listed primitive
assumptions. Content correctness and filesystem authority remain excluded.

### M3: worker and stdout/stderr

Check to_vec's complete source range, typed casts, copy capacities and set_len.
Prove the worker captures owned host bytes and no borrowed guest pointer.
Apply T-TASK only to scheduling and faithful result forwarding. Preserve
count relationships across await and account for cancellation/lifetimes.

For stdio, prove each split is within remaining bytes, chunks are at most
4096, Vec::from reads only that chunk, and the loop preserves the original
total and input lifetime across suspension. Host stream receives owned bytes;
it does not inherit permission to access arbitrary guest memory.

Gate: original callbacks, chunk loop, host-buffer ownership and guest reads
compose; standalone worker models remain exploratory until connected.

### M4: entry-to-exit composition

Close generated dispatch/result-store, aliases, all-empty input, malformed
metadata, invalid payload/output, bad descriptors, fuel failures, partial
output, OS/stream errors, position/stat/conversion errors and relevant
cancellation/unwind paths. Account for host-only bookkeeping with narrow
no-guest-effect contracts. Every access must fit when it occurs.

Gate: only now claim conditional fd_write spatial isolation for the exact
unshared Linux x86-64 configuration. Flux return-count proofs alone are not
general heap framing or noninterference proofs.

### M5: separately scoped extensions

Shared memory requires separate atomic/raw-copy and concurrency reasoning.
Windows and 32-bit hosts require actual adapters and target arithmetic.
Keep them explicitly excluded until verified. General Memory APIs, compiler
correctness, fd_pwrite, other hostcalls, file contents, descriptor rights,
filesystem confinement and allocator correctness are outside this project.

## Evidence discipline and lessons

For every helper require a checked original body or an explicit open/trusted
classification, checked caller preconditions, and mutations that remove a
guard, shift an offset or inflate a width. Compile mutations as Rust before
requiring a refinement rejection. Never execute unsafe negative copies.
Track checked, excluded/trusted and ignored body counts separately.

Use stock pinned Flux. Historical fd_read checker patches progressed past
async/associated-type issues but do not transfer as accepted new machinery.
Check primitive contracts and selected-memory forwarding early; these were
the largest fd_read composition gaps. Archive exact failures without
classifying every E0999 as either a bug or a compiler defect.
