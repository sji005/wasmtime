# M1 review: expose the concrete pointer representation

Status: proposal only. Not approved, applied, compiled or verified. The first
approved accessor remains in production with its full identity annotation;
its failed Flux gate is retained. Do not retry it or change its contract while
this review is pending. The continuation rule requires this stop and review.

## Exact new failure

[Run 48636919385](https://github.com/sji005/wasmtime/actions/runs/48636919385),
source `464f13059fc1d5e99a5d03d388d2a8c9d1da4124`, compiled the actual production
accessor ordinarily. Stock pinned Flux rejected the identity annotation before
checking the body:

```text
error[E0999]: no field `0` on sort `<{b0. T } as Pointee>::Pointer::sort`
   --> crates/wiggle/src/lib.rs:571:73

error[E0999]: no field `1` on sort `<{b0. T } as Pointee>::Pointer::sort`
   --> crates/wiggle/src/lib.rs:571:91
```

The annotation is:

```rust
#[cfg_attr(flux, flux::sig(fn(GuestPtr<[u8]>[@p]) -> (u32[p.pointer.0], u32[p.pointer.1])))]
```

The complete [original log](evidence/run-48636919385/environment/fd-write/m1-accessor/production-identity/flux.log)
retains the full runner paths and excerpts. Rust resolves the pointer to a
tuple, but Flux's refinement sort still refers to the abstract associated type
used by GuestPtr's declaration. A concrete Rust return type alone did not make
the input refinement's two components visible. This is not a postcondition
counterexample, checker crash, or production safety finding. There is no passing
body summary. Mutations and the caller snapshot were correctly not attempted.

## Concrete production candidate

The [unapplied patch](M1_REPRESENTATION_WORKAROUND.patch) and
[hash receipt](M1_REPRESENTATION_WORKAROUND.json) propose exposing the stored
representation as a direct type parameter with the current type as its default:

```rust
#[repr(transparent)]
#[cfg_attr(flux, flux::refined_by(pointer: P))]
pub struct GuestPtr<T: ?Sized + Pointee, P = <T as Pointee>::Pointer> {
    #[cfg_attr(flux, flux::field(P[pointer]))]
    pointer: P,
    _marker: std::marker::PhantomData<fn(*const T) -> *const T>,
}
```

The constructor initializes the marker with PhantomData. Existing code keeps
the spelling GuestPtr<T> and its existing associated pointer representation by
default. The helper annotation explicitly names `GuestPtr<[u8], (u32, u32)>`;
its required exact output identity is unchanged:

```rust
#[cfg_attr(flux, flux::sig(fn(GuestPtr<[u8], (u32, u32)>[@p]) -> (u32[p.pointer.0], u32[p.pointer.1])))]
```

The intended benefit is structural: the refinement sort is indexed by direct
P, which is explicitly a tuple for this helper, instead of requiring Flux to
normalize Pointee::Pointer to discover fields. This remains a hypothesis to
test with stock Flux after review, not a promised checker fix.

## Behavior preservation and review limits

For every existing GuestPtr<T> use, default P remains exactly T::Pointer. The
stored offset/count values, all range/alignment checks, call ordering, error
branches and public methods remain unchanged. No allocation, arithmetic,
validation, pointer conversion or runtime condition is added. repr(transparent)
and the zero-sized, alignment-one marker are intended to preserve the existing
pointer-sized representation for sized T and pair representation for slices.

The non-owning function-pointer marker is intended to preserve invariance in T
without making auto traits depend on T. These properties need explicit review
and compiler checks, not an assumption. This candidate adds a public defaulted
type parameter and a private marker field, so it has a broader API footprint
than the first accessor. Review generic inference, type/trait compatibility,
size/alignment, auto traits, variance and drop checking before accepting it as
a production-compatible workaround. Code using non-default P is outside the
existing API theorem; no bounds or memory permission are granted to it.

The candidate changes the representation of the refinement, not the required
pointer identity. All existing contracts must still be type-correct and carry
the same facts for their original GuestPtr<T> instantiations. If the new sort
loses those facts, the candidate is unacceptable. Do not weaken a signature,
trust a helper, disable strict overflow/raw-deref restrictions or change Flux
to accommodate it. The generic GuestPtr::add and VM extent proofs stay open.

## Acceptance only after a separate approval

1. Audit the API/type/layout/trait effects above and register only the exact
   approved patch plus annotation changes, preserving both earlier baselines.
2. On Actions, compile unchanged call sites and generated bindings, verify the
   existing size/alignment and relevant auto-trait/variance relationships, and
   rerun all 33 runtime scenarios. Compare the frozen pre-workaround behavior.
3. Repeat stock pinned driver/M0 checks and the exact production identity gate.
   Only after it passes, require ordinary-compilable wrong-offset/length bodies
   to fail refinement checks. Never execute those bodies.
4. Check the exact caller/range composition with explicit coverage. Keep any
   relocated snapshot label. Stop any unexpected diagnostic and submit another
   concrete production remedy for review. Do not reuse modified-compiler results.

No code from this candidate has been applied or tested. No new primitive,
trusted boundary or proof restriction change is proposed. M1 remains open.
