# Proposed production workaround for payload pointer identity

**The user approved this exact production patch and it is now applied.
Verification stopped at the OpenMode macro failure recorded below. Flux, standard specifications, proof flags and trust
boundaries remain unchanged.**

The complete proposed change is
[POINTER_IDENTITY_PRODUCTION_REVIEW.patch](POINTER_IDENTITY_PRODUCTION_REVIEW.patch).
It targets two production files at branch checkpoint 9f7ea1c. Original/draft
source hashes and the patch digest are in POINTER_IDENTITY_PRODUCTION_REVIEW.json.

## Exact failure and its meaning

The pinned unmodified compiler reports:

```text
error[E0999]: no field `0` on sort `<{b0. T } as Pointee>::Pointer::sort`
error[E0999]: no field `1` on sort `<{b0. T } as Pointee>::Pointer::sort`
```

The errors occur in this desired helper annotation:

```rust
#[flux::sig(fn(GuestPtr<[u8]>[@p]) -> (u32[p.pointer.0], u32[p.pointer.1]))]
```

See the fresh baseline diagnostic in
[pointer-identity-direct.log](evidence/run-48485814980/pointer-identity-direct.log).
Flux rejects the annotation during sort checking, before establishing its
function-body proof. The Rust implementation returns the original tuple, but
the refinement for GuestPtr's pointer field retains the abstract associated
sort. Flux cannot project .0/.1 there. Additionally, the pinned checker gives
Rust tuples the unit value sort; its concrete per-component tuple support
does not establish a whole-tuple identity through this associated type.

The existing slice_parts refactor avoided a nested-field checker crash and
enabled a bounds proof. Its default tuple contract does not retain exact
offset/count identity from GuestPtr. Adding that same helper again cannot
close this gap. Replacing the tuple with a named type inside Pointee would
still require resolving the associated-sort boundary and would change the
public associated-type API.

## Production design

Carry the selected fd_read payload as an ordinary private struct with two
concrete u32 fields. Its logical offset and count bind directly to physical
fields, without a Pointee-associated value sort:

```rust
#[derive(Clone, Copy)]
#[cfg_attr(flux, flux::refined_by(offset: int, len: int))]
struct ReadBuffer {
    #[cfg_attr(flux, flux::field(u32[offset]))]
    offset: u32,
    #[cfg_attr(flux, flux::field(u32[len]))]
    len: u32,
}
```

The selector creates this value from iov.buf.offset() and iov.buf_len, after
the same fuel calls as before. fd_read keeps it across the file/worker/stdin
branches. Memory helpers receive its two scalar fields directly:

```rust
memory.as_slice_mut_at(iov.offset, iov.len)?;
memory.copy_from_slice_at(&buf, iov.offset, iov.len)?;
```

The proposed as_slice_mut_at contract states that on Ok(Some(slice)), the
slice length equals the supplied len and fits the selected memory extent.
Its body is the current validator and memory-variant match moved into the new
method. It validates shared and empty ranges in the same order as today.
That contract remains an obligation to check with stock Flux after approval.

## Every changed component

| Component | Proposed change | Behavior and proof boundary |
| --- | --- | --- |
| Wiggle as_slice_mut | Keep its public signature and existing bounds contract; delegate after extracting the existing tuple | No new exact whole-GuestPtr claim; legacy callers retain their API |
| Wiggle as_slice_mut_at | Add a public offset/byte-length entry; move the existing validation and Unshared/Shared/Ranges match here verbatim | Same validation, Some/None branches, selected memory and lifetime; exact count becomes expressible with scalar inputs |
| Wiggle copy_from_slice | Keep the existing generic public signature; extract the tuple once and delegate | Same offset and element count; pure host-value extraction precedes the existing checks |
| Wiggle copy_from_slice_at | Add a generic public offset/element-count entry; move the original copy body with those argument substitutions | Keep mismatch error, empty-copy return, typed range/alignment check, assertion and unsafe copy unchanged; typed-copy proof remains open |
| Private P1 ReadBuffer | Add concrete fields, constructor, len and prefix methods with proof annotations | prefix(n) preserves the base and selects count n exactly when n <= the original count |
| P1 iovec selection | Move the existing loop into first_non_empty_iovec_parts; retain the old result API as a wrapper for fd_pread | Same iteration, metadata reads, skipped zero-length entries, fuel calls and all-empty (0,0) result |
| P1 fd_read | Use the concrete result and scalar memory helpers in direct file, worker and stdin branches | Preserve descriptor order, host reads, scheduling, Vec allocation/truncation, stream length guard, position update and generated output handling |

The change adds **two public Wiggle methods** because the WASI crate calls
them across a crate boundary. Existing public signatures, GuestPtr's
repr(transparent) layout, Pointee::Pointer tuple types and WITX ABI are retained.
No new descriptor is written to guest memory; ReadBuffer is host-only.

## Why the prefix replacement preserves behavior

The changed calls are only get_range(0..n) on GuestPtr<[u8]>. With start zero,
the original condition reduces to n <= the original length. Its pointer
arithmetic adds zero bytes, and its new count is n. ReadBuffer::prefix(n)
performs the same condition and returns the same base/count. The existing
usize-to-u32 conversion and Option::unwrap remain at the same call sites.
No general nonzero-start get_range implementation is replaced.

The shared-copy path still uses the original typed validator and copy operation.
copy_from_slice_at checks length equality before returning early for an empty
slice, preserving the existing behavior for an unused invalid empty pointer.
as_slice_mut_at still validates even an empty range before choosing a memory
variant. The file-position overflow check remains after payload effects.

This is a source-level equivalence argument for review, not a completed formal
equivalence proof. Compilation and runtime regression checks are still required.

## What this does and does not discharge

This makes the selected payload's offset/count relationship explicit along
fd_read's memory-access path. It avoids asking Flux to index the opaque
GuestPtr slice tuple at those boundaries. The requested theorem still concerns
the selected guest descriptor and its exact byte range.

It does not prove exact identity for every GuestPtr API. The input iovec-array
pointer/iterator and generated scalar reader still use the existing machinery;
their contracts must establish that ReadBuffer contains the actual selected
descriptor values. Those metadata, typed-copy, async and final-store obligations
remain open. No constructor is trusted to manufacture that connection.

## Validation and approval history

Completed without applying to production:

- git apply --check succeeds against the current branch.
- Rustfmt parses both complete draft files with edition 2024, without rewriting
  production or compiler sources. This is syntax validation only.
- Production source hashes match the originals recorded in the JSON receipt;
  git diff -- crates is empty. The Flux source checkout remains clean/pinned.

At the time of approval, full Rust builds, behavioral regressions and Flux
checking had not been performed. The existing baseline result does not
establish the refactor. Follow STATUS.md for the new validation results.

After user approval, register the exact cumulative Wiggle runtime refactor and
new P1 refactor in runtime_changes.json, and register each new Flux attribute
in annotations.json. Keep frozen baseline hashes and source-scope enforcement.
Then run unmodified-compiler identity/M0 gates, ReadBuffer constructor/prefix
checks and swapped-field/wrong-prefix/removed-guard controls, actual accessor
exact-count checks, existing VM/constructor controls and original direct/worker/
stdin/error/alias regressions. Typed-copy and caller contracts need their own
checks; successful standalone ReadBuffer tests alone do not verify fd_read.

If any new positive Flux check fails, retain the diagnostic, stop dependent
work and return to the user before changing the proposed runtime approach.
Approval of this patch does not authorize changing Flux or proof restrictions.

## First applied-code validation result

Run 48491984916 passed compiler identity/M0/constructor controls, all four
Wiggle memory regressions and both generated P1 tests. The actual P1 crate
compiled as ordinary Rust. Flux then reported a macro-generated bounds
obligation and crashed while comparing InternalBitFlags with
<OpenMode as PublicFlags>::Internal at filesystem.rs:130.

The ReadBuffer proof and mutations have not passed, and the accessor checks
did not run. Implementation work stopped with the original approved patch
intact. No further production workaround has been applied. See STATUS.md and
evidence/run-48491984916 for the exact diagnostic and invocation.
