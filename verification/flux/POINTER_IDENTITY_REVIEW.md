# Open proof boundary: whole-tuple indices for GuestPtr

The approved runtime refactor returns self.pointer as a concrete (u32, u32)
tuple before the unchanged range validation. Its existing bounds/result
contract can be checked without a whole-value index for the original tuple.
That does not establish an exact GuestPtr-input-to-output tuple/count theorem.
The actual production bounds check passed in run 48452374872: three Wiggle
bodies, 12 constraints; skipped-validation and extra-byte mutations rejected.
It no longer depends on rewriting the positive source snapshot.

## Exact compiler evidence

Run 48450572442 rejects p.pointer.0 and .1 in the exact helper signature:
`no field 0/1` on the abstract Pointee::Pointer sort at lib.rs:684.
[Full diagnostic](evidence/run-48450572442/flux.log).

Run 48451318658 tries Pointee-associated offset/count refinements instead.
It rejects the helper and stronger accessor signatures with `mismatched sorts`:
expected unit, found the abstract Pointee::Pointer sort, at lib.rs:163/692.
[Full diagnostic](evidence/run-48451318658/flux.log).

In pinned Flux b68c177c5ace7cb3644fdeea140dc5d18669c6cc,
crates/flux-middle/src/sort_of.rs (blob 00d38672745df5c803727aad0c38123c714e2ea5)
maps Rust tuples to the unit refinement sort in both sort_of_rust_ty and
BaseTy::sort. A logical tuple of integers is not automatically a value index
for the Rust tuple hidden behind this associated type.

pointer_identity.rs preserves both failing specification attempts in minimal
capability probes. It also checks a concrete tuple's per-component identity and
rejects swapped concrete components. Those latter results must not be called
a GuestPtr identity proof. check_pointer_identity.py labels the whole-index
targets open even when collection of the expected diagnostics succeeds.

## Current scope

Production keeps the previously approved bounds/result contract and baseline
checker. There is no new trusted tuple helper, identity axiom or proof-flag change.
The exact identity/count target has not been discharged or treated as assumed.
The runtime refactor itself is the single exact registered production change.
The two failed stronger candidates remain in checksum-verified artifacts.

## Next change requiring separate review

An isolated Flux candidate could investigate carrying tuple component
refinements through Pointee::Pointer and GuestPtr's refinement index. This
requires more than changing one diagnostic: type-sort computation, associated
projection instantiation and tuple value/component correspondence must agree.
Changing unit to a tuple sort alone is not established as a sound solution.

Acceptance would require the minimal whole-index identity targets, swapped-
component rejection, the actual production helper/accessor's exact count
contract, all original M0 controls and the existing VM/constructor mutations.
The unmodified pinned driver remains the reference. The tuple-accessor runtime
approval did not authorize checker changes. The user subsequently authorized
a separate isolated experiment; see [TUPLE_CHECKER_REVIEW.md](TUPLE_CHECKER_REVIEW.md).
Production acceptance remains subject to these gates.

The isolated candidate passed whole-tuple and standalone GuestPtr identity
controls in run 48481615888, with eleven Rust-valid mutation rejections and
both strict M0 gates passed. That result is separate from the pinned baseline
and does not by itself establish exact identity/count in the production accessor.
Run 48482478668 additionally checked an annotation-only copy of the slice-backed
production accessor and rejected swapped-helper and zero-length-result mutants.
The tested annotations are saved, unapplied, in TUPLE_EXACT_COUNT_ANNOTATIONS.patch.
Wasmtime-enabled exact-count integration and candidate regression gates remain
open. Candidate
source edits, rejected intermediate builds and receipts are recorded in
TUPLE_CHECKER_REVIEW.md, STATUS.md and their evidence directories.

A refined concrete pointer representation is another possible design, but
changing Pointee::Pointer's tuple representation would affect generic APIs and
many callers. That broader runtime change has not been prepared or approved.
