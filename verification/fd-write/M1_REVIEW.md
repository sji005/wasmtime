# M1 accessor workaround and remaining limitations

The user approved and the continuation branch now applies the narrowly scoped
`slice_parts` workaround to production `GuestMemory::as_slice`. The exact
source transformation is registered in `check_sources.py`. A checked
concrete identity contract on `slice_parts` was subsequently approved after
the first probe reached a generic `offset_base` sort error. It is not trusted;
the production body must prove it under stock Flux. This still does not prove
M1. The `m1_accessor_probe.py` runner checks the actual accessor/helper text,
gates wrong-offset and wrong-length controls on a positive identity witness,
and then checks the caller.

The immutable MemoryRanges frontier remains separate, using existing file-glob
capabilities as described in [M1_IMMUTABLE.md](M1_IMMUTABLE.md).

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

The approved behavior-preserving refactor uses a concrete accessor:

```rust
impl GuestPtr<[u8]> {
    fn slice_parts(self) -> (u32, u32) {
        self.pointer
    }
}

// In as_slice:
let (offset, len) = ptr.slice_parts();
let range = self.validate_range::<u8>(offset, len)?;
```

Keep the accessor and caller checked; do not assume the helper's identity
contract. Require a positive identity check and Rust-compilable wrong-offset
and wrong-length controls to fail Flux before accepting the caller check.
Snapshot evidence is limited to the exact method text and does not establish
guest bounds, provenance or allocation identity.

This changes source structure to avoid a compiler representation limitation.
The change was approved narrowly; patching Flux or erasing the
associated-pointer refinements are different proposals and are not authorized.

## Immutable MemoryRanges result must be isolated from mutable siblings

Stock Flux's name selector uses substring matching. HIR debug paths contain
numbered impl owners, while the selector uses user-facing def_path_str paths.
The successful selector-discovery run deliberately selected the complete
MemoryRanges impl and its untrusted extent witness. It therefore included
into_range_mut, whose old capacity/constructor obligations failed before a
passing group could be established.

The separate immutable data/len and VM-extent probes remain open. They must not
assume the mutable helper safe or count an absent diagnostic as success. Do
not broadly trust, ignore or remove preconditions from a local helper to obtain
a passing group.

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
