# Proposed next boundary: selected VM allocation and pointer representation

Status: user approved. The annotation-only implementation is being checked.
The exact trusted observations are listed in vm_allocation_contract.json and
TRUST.md. No runtime refactor or proof-flag change is included. Positive and
mutation checks must pass before any new checked result is claimed.

## Machine representation under test

`StoreOpaque` carries an abstract allocation map for the current borrow.
`StoreInstanceId` carries the combined store/instance identity, and
`DefinedMemoryIndex` retains its actual u32 index. Indexing the store returns
an Instance carrying the same map and selected instance identity. Its memory
lookup returns exactly that map entry at the supplied memory index.

An entry records base, byte extent and a validity bit. `MemoryRanges` ties its
Memory handle and store borrow to that same entry and requires the entry to
be valid. Its local reborrow must retain the association. `VmPtr::as_ptr`
requires the valid witness before returning a pointer with that capacity;
arbitrary VmPtr values have no such precondition proof. The VM definition's
validity invariant supplies the numerical safety bounds.

The selected producer supplying the witness, correct identity representation,
the allocation map's stability/generation, initialization and exclusive live
access remain assumptions. There is no concrete runtime map or new storage:
these are Flux annotations. Four origin/representation observations are trusted;
length forwarding, range guards, slice width, conditional result and caller
premises must still be checked.

## What the approved constructor step established

[Run 48441399449](https://github.com/sji005/wasmtime/actions/runs/48441399449)
checked four constructor probes with 18 constraints and rejected six
Rust-compilable mutations. The earlier bounded-pointer constructor now checks.
A separate supplied-allocation model checked the real mutable slice and a
subsequent expect: five bodies, 23 constraints. Removing the caller's range
bound, returning the wrong length or weakening the guard was rejected.
These local counts exclude the trusted standard-library specification.

In the original MemoryRanges body the former exact-length postcondition error
has disappeared. The remaining E0999 errors at `memory.rs:1781–1782` require
the supplied pointer to have the selected allocation's base, non-null address,
remaining byte capacity and valid nonwrapping/isize-sized extent. The original
Wiggle expect still lacks its success guarantee. See the exact
[production diagnostics](evidence/run-48441399449/baseline-memory-ranges/memory-slice/flux.log)
and [caller diagnostics](evidence/run-48441399449/slice-accessor-wasmtime/flux.log).

## Why a VM contract is a separate decision

The VM stores its base in `VmPtr`, represented by a NonZeroUsize. It obtains a
pointer again using `with_exposed_provenance_mut`. The existing isolated
[pointer reconstruction probe](evidence/run-48441399449/memory-range-extent/provenance_probe-flux.log)
still cannot establish the supplied extent on that returned pointer. A numeric
address and an arbitrary extent are not a valid allocation witness.

The original VMMemoryDefinition probe did complete: three bodies checked,
4322 bodies excluded/trusted, zero constraints. It had no spatial postcondition
or base/length refinement. It therefore establishes feasibility only, not that
the selected base and observed length describe the same live allocation.
The probe did not report a raw-dereference restriction; changing that setting
would not be justified by this result. See its
[report](evidence/run-48441399449/baseline-vm-definition/original-body-probes.json).

## Recommended contract to review

Make the existing T-LINMEM assumption explicit at the boundary supplying the
selected unshared VM allocation. Its conceptual input/output contract is:

```text
input: the selected Memory handle and its exclusive StoreOpaque borrow
identity: store + instance + memory index + live allocation generation
output: base and logical byte length L of that same allocation
facts: non-null base; initialized readable/writable bytes [base, base + L);
       exclusive/live for the borrow; L <= isize::MAX; no address wrap
```

The machine representation must keep this witness tied to the actual selected
VM definition and the same store borrow through pointer reconstruction and
length observation. It must not give arbitrary VmPtr values or integer
addresses a guest-memory capacity. The exact producer/observations included
in the trusted boundary must be named in TRUST.md before claiming any result.

This would treat correctness of the VM allocation origin and its exposed-
pointer representation as an explicit assumption, rather than a Flux-checked
theorem. T-LINMEM already assumes the runtime supplies the right live
allocation; making that machine-readable still needs review because it would
cover more than the approved standard-library slice constructor contract.
It is not permission to mark MemoryRanges, GuestMemory or fd_read safe.

With that boundary specified, annotations would carry one identity/extent
through MemoryRanges.len, validate_range, into_range_mut and data_range_mut.
The original guards, byte widths, conditional Ok result, forwarding and expect
premises would still have to check, with removed-guard, wrong-memory/extent
and incorrect-success controls. Guest-supplied offsets/counts remain arbitrary.

The stricter alternative keeps VM pointer reconstruction itself a proof target
and develops an exposed-provenance/allocation model supported by the verifier.
That has not been implemented or demonstrated. Reading one VM definition once
could simplify forwarding, but a snapshot refactor alone would not establish
the pointer's provenance or capacity; any runtime refactor remains a separate
review item. No option is being applied automatically.
