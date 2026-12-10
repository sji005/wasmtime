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

Keep original production bodies and control flow unchanged. Try annotations
first. Temporary mutations and transformed snapshots must stay in runner
artifacts and be labeled separately from original-body results. Never assume
an unchecked local bounds helper safe to make its caller pass.

Before changing production control flow, checker/specification machinery,
trusted assumptions or verification restrictions, record the exact diagnostic
and propose the smallest remedy for user discussion. This preserves the
fd_read continuation rule; the unimplemented raw-slice constructor proposal
is not an approved specification. No new primitive contracts are added here.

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
