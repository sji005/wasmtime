# Separate the two missing extent relationships

Run 48513013948 isolated the original-text accessors and found a real failure
of the verification caller's explicit true-result postcondition. The next
runner, `m1_frontier.py`, separates constructor length from VM forwarding.
No production body/annotation, primitive specification, checker, trusted
assumption or restriction changes in this experiment.

## Immutable constructor, without VM lookup

Use a standalone diagnostic function that rebuilds a borrowed immutable u8
slice with `core::slice::from_raw_parts(source.as_ptr(), source.len())`.
The input slice supplies a live, initialized allocation and the Rust signature
ties the output lifetime to the input. The borrow prevents mutation through
safe aliases for that lifetime (u8 has no interior mutability). This avoids
pretending that numeric pointer bounds alone establish Rust reference validity.

Check an exact-length borrowed identity function first and require its
Rust-compilable zero-length return mutation to fail Flux. Then compare the
constructor's weak isize bound with the exact source-length postcondition.
If the exact positive fails, do not run constructor mutations or call the
failure a rejected negative. If it passes, require its well-typed zero-length
constructor mutation to fail. These are primitive-boundary diagnostics, not
production accessor proofs, and none of the mutations is executed.

## Original VM lookup paths, without a slice constructor

Use a full Wasmtime snapshot and the established stock file-glob mechanism.
Relocate exact original method text for `Memory::internal_data_size` and
`VMMemoryDefinition::current_length` in addition to `MemoryRanges::len`.
All other methods remain present. An untrusted caller compares `memory.len()`
with `current_length()` reached through the matching memory handle/store
lookup. Select all four bodies together, including the caller. Record exact
source/relocation hashes, flags and feature subset; a passing group must
count exactly four checked bodies and zero ignored. An open group has no
passing coverage summary and yields no theorem.

This tests extent forwarding without involving `from_raw_parts`. Default
getter contracts and the AtomicUsize load model are unchanged. In particular,
do not annotate the general VM getter as an unconditionally pure stable
function: its documented relaxed atomic behavior includes shared memory.
Any future stable-extent relationship must be tied to the selected unshared
memory, its store/instance/index and the borrow interval. A raw constructor
contract alone could not supply that relationship.

## M1 binding regressions

Extend the original generated P1 binding tests with 14 cases: metadata
alignment/address boundaries, zero-count behavior, exact-fit/misaligned result
stores, first-nonempty stopping, error ordering for invalid descriptors and
metadata, metadata/payload fuel exhaustion and exact fuel. Compare whole guest
memory and output pipes, including sentinels on errno/trap exits. The cases
also distinguish output emitted before a bad result pointer from an errno
branch that never attempts its invalid result pointer. These are concrete
runtime results, separate from universal proof obligations.

All compilation, checks, formatting and execution occur on Actions. M0 and
the independent integration job repeat. The environment job remains failed
while M1 is open, even if diagnostic collection completes normally. Archive
the full artifacts with published digest verification and propose any new
primitive/trust remedy only after inspecting the actual diagnostics.

## Result

Run 48520900450 checked the borrowed identity and rejected its wrong-length
control. The weak constructor bound checked, but the exact constructor
postcondition failed E0999 at `from_raw_parts`; the exact mutation was skipped.
The VM lookup combined witness also failed E0999 at the equality, independently
of the slice constructor. Both snapshots compiled as ordinary Rust, and no
passing checked-body summary is available for the VM group. Four original
binding tests passed, including the 14 new cases. These observations leave
both extent relationships and M1 open.
