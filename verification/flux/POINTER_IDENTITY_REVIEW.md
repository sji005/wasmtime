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

Production keeps the previously approved bounds/result contract. There is no
new trusted tuple helper, identity axiom, checker patch or proof-flag change.
The exact identity/count target has not been discharged or treated as assumed.
The runtime refactor itself is the single exact registered production change.
The two failed stronger candidates remain in checksum-verified artifacts.

## Required direction: production changes only

The user has explicitly prohibited changing Flux, including an isolated
candidate. The tuple compiler experiment was reverted, and its results are
not accepted evidence. Keep the pinned compiler, proof flags and accepted
trust unchanged. Address this limitation through production representation
or accessor changes that expose offset/count to stock Flux.

Acceptance would require the minimal whole-index identity targets, swapped-
component rejection, the actual production helper/accessor's exact count
contract, all original M0 controls and the existing VM/constructor mutations.
The unmodified pinned driver is required. Compiler changes are prohibited.

A scoped production proposal is now prepared in
[POINTER_IDENTITY_PRODUCTION_REVIEW.md](POINTER_IDENTITY_PRODUCTION_REVIEW.md)
with an unapplied patch. It carries fd_read's selected payload in a concrete
private offset/count struct and passes scalar arguments to memory helpers,
retaining GuestPtr/Pointee public representations. Its compilation, Flux
proofs and production application are pending user review. The generic
iovec-array metadata identity and other caller obligations remain open.
