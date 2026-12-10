# Approved raw slice constructor contract

Status: the user approved the annotation-and-contract path on December 9,
2026. The narrow constructor specification and controls passed in runs
48440003420 and 48441399449; no production body has changed. The source
allocation, returned length and range-success obligations remain distinct.

Four local constructor bodies checked with 18 constraints, and all six negative
controls were rejected. The bounded-pointer constructor now checks. A
supplied-allocation model also checks a real slice and expect (five bodies,
23 constraints), with three mutation controls rejected. See [STATUS.md](STATUS.md).
The separately approved [VM boundary](VM_ALLOCATION_CONTRACT_REVIEW.md) now
checks the original mutable-range forwarding (four bodies, 14 constraints,
five mutations rejected) and expect in the existing tuple-accessor experiment.
Full std and the unchanged original associated-tuple accessor remain open.

## Earlier compiler evidence motivating the constructor contract

With the rebuilt historical solver and the unmodified Flux driver,
[run 48263914611](https://github.com/sji005/wasmtime/actions/runs/48263914611)
retains these open obligations:

| Location | Diagnostic | Meaning |
| --- | --- | --- |
| Original `memory.rs:1782`, `definition.base.as_ptr().add(range.start)` | E0999: a precondition cannot be proved | The actual VM lookup/pointer path does not yet supply capacity for the selected allocation. |
| Original `memory.rs:1781`, `slice::from_raw_parts_mut(...)` | Formerly E0999 on the postcondition; now input-precondition failures | The approved contract supplies exact length; the production VM pointer still must establish its validity/capacity/size premises. |
| Isolated constructor, with a bounded pointer already supplied | Now checks with the approved primitive contract | The standalone length gap is closed under the documented premises. |
| Wasmtime-enabled Wiggle accessor snapshot, `lib.rs:172` | E0999: a precondition cannot be proved at `data_range_mut(range).expect(...)` | The caller still needs a conditional guarantee that the validated range returns Ok. |

The exact [original diagnostics](evidence/run-48263914611/baseline-memory-ranges/memory-slice/flux.log),
[isolated constructor diagnostic](evidence/run-48263914611/memory-range-extent/constructor_probe-flux.log),
and [accessor diagnostic](evidence/run-48263914611/slice-accessor-wasmtime/flux.log)
are archived. These are refinement failures, not compiler crashes or bug findings.

## Concrete proposed contract and limits

Add a narrow external specification for Rust's
`core::slice::from_raw_parts_mut`, initially exercised by the existing u8
constructor probe. For a correctly aligned, non-null pointer valid for the
requested initialized elements in one live allocation, with exclusive access
for the returned lifetime, the returned mutable slice has exactly `len`
elements. The spatial signature must require that the complete byte count
fits the supplied pointer capacity, is at most isize::MAX, and does not wrap
the address space. For generic T it must account for T's size/alignment and
zero-sized types rather than confusing element count with byte count.

The justification is the pinned Rust source at
`1a2c4797ef2570bd76ca5dee34449169bc7dc457`,
`library/core/src/slice/raw.rs`, Git blob
`80b2176933dab215bef525076ceb9089c04389cb`. Its safety contract explicitly
requires allocation validity, initialization, exclusivity, alignment and
nonwrapping size; its implementation constructs the slice with the supplied
length. The standard-library body would remain trusted under this external
specification. Numerical address/length inequalities alone do not establish
those Rust validity/lifetime obligations.

Acceptance would require the positive isolated constructor to check and
Rust-compilable wrong-length and missing-capacity controls to be rejected.
The original MemoryRanges guard and pointer addition, matching VM allocation,
range-success forwarding, and all guest accesses stay proof targets. Do not
trust the local constructor wrapper, MemoryRanges or GuestMemory wholesale.

This proposed primitive contract would address the isolated slice-length gap.
It would not give an arbitrary numeric address a valid allocation or capacity,
close the VM lookup proof, or establish production expect success. Any separate
provenance bridge or production refactor would be reported independently.

The user requested discussion before changes to specification machinery or
trusted boundaries and approved this constructor/annotation step after the
scope and limitations above were explained. Runtime refactoring and any
separate trusted VM provenance bridge still require discussion.
