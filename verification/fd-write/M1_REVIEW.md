# M1 continuation review: production tuple accessor

Status: user approved the concrete proposal with "yes"; the runtime patch and
checked identity annotation are applied. Run 48636919385 passed ordinary Rust
and integration, but Flux rejected the identity annotation's abstract associated
sort. The attempt is stopped; see M1_REPRESENTATION_REVIEW.md for the exact new
diagnostic and separate unapplied candidate. The exact
runtime diff is [M1_PRODUCTION_WORKAROUND.patch](M1_PRODUCTION_WORKAROUND.patch),
with baseline/proposed hashes in its [receipt](M1_PRODUCTION_WORKAROUND.json).
The patch adds only the approved accessor and call; its new identity contract
must be checked. Existing contracts, proof restrictions and trust are unchanged.
The current rule supersedes older snapshot-only continuations.

## Rule applied to the actual failure

Never modify Flux. All historical modified-compiler results are invalid proof
evidence, including inherited fd_read results. Keep annotations first. On an
unexpected Flux failure, stop, show its exact diagnostic and propose a
behavior-preserving production-code workaround for user review. Do not relax
proof restrictions, weaken contracts or broaden trust.

M1 already tried annotations on the unchanged immutable as_slice body. Stock
pinned Flux then crashed in [run 48493403221](https://github.com/sji005/wasmtime/actions/runs/48493403221):

```text
error: internal compiler error: crates/flux-refineck/src/ghost_statements/fold_unfold.rs:567:26: implicit downcast of non-struct: `Alias (Projection, Pointee::Pointer, <[u8]>)`
```

The diagnostic points to as_slice and includes the original expression:

```rust
let range = self.validate_range::<u8>(ptr.pointer.0, ptr.pointer.1)?;
```

The [complete original log](evidence/run-48493403221/environment/fd-write/m1/guest-as-slice/flux.log)
is preserved. This is a checker failure, not a rejected unsafe mutation or a
memory-isolation finding. Stop this attempt; do not rerun the crash, patch Flux
or erase the associated-pointer contract to get through it.

## Proposed production workaround

Add a private accessor specialized to byte slices, returning the stored pair
as a concrete Rust tuple. Use it only in immutable as_slice:

```rust
impl GuestPtr<[u8]> {
    /// Returns the byte offset and element count stored in this guest pointer.
    fn slice_parts(self) -> (u32, u32) {
        self.pointer
    }
}

// In GuestMemory::as_slice:
let (offset, len) = ptr.slice_parts();
let range = self.validate_range::<u8>(offset, len)?;
```

The accessor returns exactly the existing u32 offset/count pair. GuestPtr is
Copy; this introduces no allocation, field, pointer conversion, validation or
fallible operation. validate_range still receives the same two values before
the same Unshared/Shared/Ranges match. The GuestPtr representation, public ABI,
range/alignment checks, branch/error ordering and all existing contracts stay
unchanged. The runtime diff is deliberately limited to this accessor and call.

This avoids projecting tuple fields directly through the associated type in
the caller: destructuring occurs on an explicitly concrete tuple. It is a
production-applicable proposal rather than a permanent proof-only replacement.
Run 48505669317 previously used this shape in a stock-Flux diagnostic snapshot:
ordinary Rust passed and Flux advanced to a normal E0999 at memory.data()[range].
That supports trying the source shape; it does not establish the accessor's
identity contract, validate the production patch or close M1.

## Acceptance after approval

1. Apply only the reviewed patch, then add checked annotations expressing exact
   output-pair identity. Preserve the as_slice, range and constructor contracts.
   Do not trust or ignore the accessor. Validate annotation syntax with stock
   Flux; an unsupported identity annotation triggers another stop/review.
2. Register the exact production patch and before/after hashes in the source
   guard. Retain the frozen baseline and all inherited verification files.
   The existing source guard currently rejects this unregistered production
   diff; the proposal does not bypass it.
3. On Actions, repeat unchanged M0 and driver identity checks, ordinary package
   compilation and all 33 original-binding scenarios. Check the actual revised
   accessor and caller bodies together, with exact selected/excluded/ignored
   inventories. A subset or relocated snapshot must retain that limited label.
4. After a positive identity gate, require Rust-compilable wrong-offset and
   wrong-length accessor mutations to fail refinement checks. Never execute
   the mutations. Check caller preconditions and the helper's exact result;
   passing a default contract alone is insufficient.
5. Preserve strict overflow, raw-deref=none, all contracts and the fixed trust
   boundary. Stop and report any further unexpected failure. A normal remaining
   slice-bound/VM obligation stays open; no new assumption may close it.

The user's subsequent approval authorizes this exact production workaround and
its checks. `m1_accessor_probe.py` checks the actual production helper first,
then temporary wrong-offset/length copies, then the exact-text caller snapshot.
The source guard reconstructs the original annotated baseline, checks the exact
approved unified diff/hash, and inserts the separately registered identity
annotation. No broad production-edit exception is added. Any new unexpected
Flux failure stops for another review under the continuation rule.

## Other M1 failures remain separate

The generic GuestPtr::add annotation in [run 48626134548](https://github.com/sji005/wasmtime/actions/runs/48626134548)
failed before body checking:

```text
error[E0999]: mismatched sorts
expected `?5s`, found `<{b0. T } as Pointee>::Pointer::sort`
```

See its [exact log](evidence/run-48626134548/environment/fd-write/m1-guest-add/positive/flux.log).
The byte-slice accessor does not fix this generic refinement-sort limitation.
Do not erase the generic contract or count the specialized arithmetic model as
its proof. It stays stopped/open and needs its own reviewed production remedy.

The latest [original data() diagnostic](evidence/run-48627875894/environment/fd-write/m1-constructor-callers/data-with-accepted-constructor/flux.log)
is a normal open proof obligation, not a checker crash:

```text
error[E0999]: refinement type error
unsafe { slice::from_raw_parts(definition.base.as_ptr(), definition.current_length()) }
a precondition cannot be proved
```

Its six predicates are non-nullness, allocation lower bound, nonnegative
remaining capacity, byte length within capacity, isize size bound and no-wrap;
their dependencies are recorded in [M1_EXTENT.md](M1_EXTENT.md). The accepted
immutable primitive controls and original-text fuel guard used unmodified Flux
and retain their exact limited claims. Neither this proposal nor the new rule
assumes VM equality, gives arbitrary VmPtr values allocation capacity, treats
all atomic loads as stable, or expands T-LINMEM/T-RUST. M1 remains open.
