# M1 limitations and proposed next decisions

Production accessor/refactor proposals remain unimplemented. Newer remote
commits tried the accessor in a diagnostic snapshot (see STATUS.md); those
results do not prove the original body. The current continuation isolates
immutable MemoryRanges checks using existing file-glob capabilities, as
described in [M1_IMMUTABLE.md](M1_IMMUTABLE.md).

That isolation is now complete (run 48513013948): each accessor completed its
limited snapshot check, and an explicit bool[true] extent-comparison caller
failed with a normal E0999. No checker crash occurred. The remaining issue is
the missing checked relationship between returned slice length and len(),
plus allocation/constructor obligations. The selection discussion below
describes the earlier blocker; it is no longer the immediate obstacle.

## Associated pointer representation in original as_slice

Stock Flux crashes in fold_unfold.rs:567:26 on Pointee::Pointer for [u8],
at the immutable as_slice body. The method's range expression reads the
associated tuple's fields directly:

```rust
let range = self.validate_range::<u8>(ptr.pointer.0, ptr.pointer.1)?;
```

The smallest diagnostic refactor to discuss is the same concrete accessor
shape used in the historical fd_read snapshot experiment:

```rust
impl GuestPtr<[u8]> {
    fn slice_parts(self) -> (u32, u32) {
        self.pointer
    }
}

// In a diagnostic snapshot's as_slice:
let (offset, len) = ptr.slice_parts();
let range = self.validate_range::<u8>(offset, len)?;
```

Keep the accessor and caller checked; do not assume the helper's identity
contract. Require positive identity checks and Rust-compilable wrong-base and
wrong-length controls to fail Flux. First try it in an explicitly labeled
snapshot. A snapshot result is not a proof of the frozen original body.
Applying this refactor to production would be a separate user decision.
No guest bound, provenance or slice safety is supplied by this accessor.

This changes source structure to avoid a compiler representation limitation,
so the plan's discussion rule applies before trying it. Patching Flux or
erasing the associated-pointer refinements would be different proposals,
not interchangeable remedies or implied approvals.

## Immutable MemoryRanges result must be isolated from mutable siblings

Stock Flux's name selector uses substring matching. HIR debug paths contain
numbered impl owners, while the selector uses user-facing def_path_str paths.
The successful selector-discovery run deliberately selected the complete
MemoryRanges impl and its untrusted extent witness. It therefore included
into_range_mut, whose old capacity/constructor obligations failed before a
passing group could be established.

The next selection experiment should isolate immutable data/len and the
witness without assuming the mutable helper safe or counting an absent
diagnostic as a success. Establish the pinned checker's supported selection
options first. If an isolated source snapshot is required, retain exact
original-body provenance and clearly separate its result from the full crate.
Do not broadly trust, ignore or remove preconditions from a local helper to
obtain a green report.

Even an isolated data length bound <=isize::MAX would not prove matching VM
base/extent, allocation identity or exact payload length. The untrusted
data().len() == len() caller and selected-allocation obligations stay visible.
The immutable raw constructor, VM lookup/provenance and generated typed output
store must each be addressed. The fd_read raw mutable-constructor proposal
has not been adopted by this branch and does not automatically specify the
immutable constructor.

## Next acceptance conditions

Keep stock pinned Flux, strict overflow and raw-dereference restrictions.
Record checked/excluded/ignored bodies, target/features, source hashes and
exact diagnostics. Run matching ordinary compilation first. Never count a
crash or an unsupported construct as a rejected mutation. Do not run mutation
gates until the relevant original/snapshot positive group actually passes.
Keep shared memory, Windows and 32-bit hosts excluded. No complete M1 or
fd_write theorem is claimed by these proposals.
