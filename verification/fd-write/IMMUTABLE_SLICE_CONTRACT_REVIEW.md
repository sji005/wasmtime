# Reviewed immutable constructor contract

Status: user authorized implementation with "go" after the concrete proposal
and M1 options discussion. The narrow external specification is implemented in
`immutable_slice_specs.rs`, with runner-only acceptance controls in
`check_immutable_slice_specs.py`. Run 48626134548 passed all 22 acceptance
controls, including exact borrowed reconstruction and its wrong-length rejection
(see STATUS.md). It is not exported globally. The subsequent
`m1_constructor_callers.py` may load the hash-matched accepted contract only
into its selected original-text Wasmtime snapshot invocation.
This is separate from the still-open selected-memory extent forwarding proof.

## Evidence and source

Run 48515830430 reached a normal postcondition failure for the immutable
constructor under a bounded-pointer premise. Run 48520900450 additionally
removed VM lookup and supplied an actual input slice borrow: ordinary Rust
passed, but the exact-length postcondition still failed E0999. Its exact
borrowed-identity control passed and a Rust-compilable zero-length return was
rejected by Flux. The separate VM-only length comparison also failed, showing
that this proposal cannot close the entire accessor relationship. Exact logs
and hashes are in STATUS.md.

The inherited pinned baseline has slice-length/access specifications but no reviewed
exact-length specification for `core::slice::from_raw_parts`. Do not infer an
exact constructor contract from the weak isize bound accepted for data().

The pinned Rust implementation is
[library/core/src/slice/raw.rs](https://github.com/rust-lang/rust/blob/1a2c4797ef2570bd76ca5dee34449169bc7dc457/library/core/src/slice/raw.rs#L123),
Git blob `80b2176933dab215bef525076ceb9089c04389cb`, independently read and
hashed during this continuation. It constructs the descriptor using the
supplied element count. The proposed contract follows that implementation's
safety requirements; it does not prove those requirements for Wasmtime.

## Scope and premises

Add a narrow external contract for this standard-library primitive, first
validated by the borrowed immutable u8 diagnostic. A specification of the
generic Rust function must account for generic element layout even though the
first Wasmtime target is bytes. For element count n and byte count
`B = n * size_of::<T>()`, require:

- A non-null pointer aligned to T, including empty slices and zero-sized T.
- One live allocation covering the complete range, with n initialized T values.
- B within the pointer's remaining byte capacity, B at most isize::MAX, and
  address addition without wraparound.
- A lifetime during which the allocation stays live and the referenced memory
  stays unchanged except through UnsafeCell as permitted by Rust.

Return an immutable slice with exactly n elements, retaining that lifetime.
The pinned pointer model measures remaining capacity in bytes. Do not compare
element count directly with capacity for generic T. Zero-sized T still needs
non-nullness/alignment and initialization/validity premises; byte count zero
does not discharge every Rust reference requirement.

Numeric refinement predicates can express byte bounds, address arithmetic
and alignment. Allocation provenance, initialized typed values, lifetime and
allowed mutation must remain explicit Rust/VM boundaries unless separately
encoded and checked. A numeric address alone cannot create these permissions.
No local accessor, bounds helper, VM lookup or entire hostcall would become
trusted under this proposal.

The pinned slice as_ptr specification preserves alignment, non-nullness and
byte capacity. The initial review missed a separate existing raw-pointer type
invariant: `addr + size <= usize::MAX`. Inspection after run 48623821936
confirmed it in pinned Flux `crates/flux-middle/src/rty/mod.rs:3155`, Git blob
`9fd0bb3d7f8e3895adfb7816247ccc5338f8aa33`, alongside its positive/negative
raw-pointer invariant tests. Thus byte capacity implies nonwrapping; as_ptr
does not need a new trusted extension for this fact. The constructor keeps
its explicit nonwrapping premise. Run 48626134548 checked this implication
without the new spec and rejected a strictly stronger false bound. Do not
weaken the constructor or silently strengthen any other primitive.

## Acceptance before composition

Require the exact borrowed-slice constructor to pass with the added primitive
contract, then reject well-typed zero/wrong-length controls. Independently
check capacity, alignment, non-null and size/nonwrapping preconditions with
isolated controls; empty and generic/ZST cases need deliberate coverage.
Never execute the diagnostic mutations. Repeat unchanged M0 and record the
external-spec source/hash and resulting trust boundary in every run.

After those gates, return to original accessor bodies and the explicit
comparison caller. This primitive contract cannot establish the matching
store/instance/index lookup, stable unshared extent or selected allocation.
The VM forwarding diagnostic and the generated metadata/result-store paths
remain separate M1 obligations. Do not silently annotate the shared atomic
length getter as a stable pure function to make the comparison pass.

The [plan](PLAN.md) requires discussion before changing specification machinery
or trusted assumptions. The user's authorization covers this reviewed narrow
primitive and its controls. It does not authorize a separate as_ptr extension,
VM bridge, trusted local accessor, checker patch or restriction relaxation.
M1 remains open.
