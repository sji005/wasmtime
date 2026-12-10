# fd_write trusted boundaries and open obligations

The current stock-only continuation rule forbids broadening trust; the
previously approved diagnostic bridge experiments described below are
historical and must not be rerun under this rule. Modified-compiler results
are diagnostic history only and invalid as verification evidence.

These are the declared proof boundaries, not newly implemented external
Flux specifications. No fd_write production body is trusted wholesale.
The initial theorem is unshared memory on Linux x86-64, WASI P1 with P2.

| ID | Boundary | Assumption and remaining local obligation |
| --- | --- | --- |
| T-LINMEM | Wasmtime allocation origin | Selected memory is a live allocation with correct logical base/extent and permissions. Prove local selection, VM lookup forwarding and checked guest ranges; arbitrary guest offsets are never assumed valid. |
| T-RUST | Rust references and ownership | Valid slices carry initialized contents, lifetime and access guarantees. Raw slice constructors still require allocation, alignment, size, provenance and aliasing premises; address inequalities alone are insufficient. |
| T-CORE | Pinned Flux primitive specifications | Reuse reviewed arithmetic/slice/pointer specifications recorded in the inherited pins. Missing raw-constructor or Option success contracts remain open; no new spec is silently supplied. |
| T-WRITE | std/OS positioned write primitives | Once reviewed and encoded, primitives may read only the supplied input region, successful count is bounded by its length, and they do not mutate guest memory or access unrelated allocations through that buffer. This external behavior is assumed, not established by a count refinement. Local positioned/append adapters remain proof targets. |
| T-VEC | Host owned buffers | Standard allocation, length/capacity, initialized bytes and owned copying semantics. Actual source bounds, raw-copy capacities, set_len and capture discipline remain local proof obligations. |
| T-STREAM | External output stream | Owned chunks are valid host bytes. State any embedder effects at this boundary. No implicit guest pointer access or whole-loop safety assumption. The local chunking loop remains a proof target. |
| T-TASK | Scheduling and exact result forwarding | Carry forward fd_read's documented scheduling boundary: dispatch/poll/join/drop preserve captured inputs and forward callback results/contracts on normal completion. Task plumbing adds no guest effects. Callback body, owned captures, await composition and guest lifetime remain open. Cancellation can leave a host operation running. |
| T-MACHINERY | Compiler, Flux and solvers | Stock Flux revision, Rust, Z3 and same-source Fixpoint build pinned by inherited tooling. Record identities and repeat positive/negative controls. Source rebuild is not historical binary equivalence; upstream bootstrap is not fully hermetic. |

Flux may count unselected bodies as trusted. Zero explicit trusted annotations
does not mean all reached code is verified. Inventory selected/excluded bodies
for each result. Return counts alone do not establish input-read confinement,
memory framing, cross-instance noninterference or temporal safety.

The [fd_read constructor proposal](../flux/SLICE_CONTRACT_REVIEW.md) remains
unimplemented. The user authorized testing the separate immutable constructor
proposal in [IMMUTABLE_SLICE_CONTRACT_REVIEW.md](IMMUTABLE_SLICE_CONTRACT_REVIEW.md).
[immutable_slice_specs.rs](immutable_slice_specs.rs) is a trusted external
contract. It is loaded into the isolated original-text accessor diagnostic
only after its positive, negative and borrowed-slice controls pass. Its numeric
premises do not establish provenance, initialization, lifetime or immutability;
these remain explicit Rust/VM obligations. It is not a proof of the production
accessor. No allocation-provenance bridge, checker patch or verification restriction
relaxation is introduced.

The user also approved testing two diagnostic-only primitive contracts: a
valid `NonZeroUsize::get` returns a positive value, and
`with_exposed_provenance_mut` preserves its numeric address. The latter is in
[nonnull_primitive_specs.rs](nonnull_primitive_specs.rs); the former is not
implemented because Flux rejected its specialized generic impl. The address
contract makes no allocation, capacity, provenance, lifetime or identity
claim. Its control gate and specification hash must pass before it is loaded
into the separate original-text diagnostic cases.

The user approved testing a separate diagnostic-only VM allocation bridge.
The planned snapshot bridge assumes its store/instance/index lookup supplies
the live, initialized, stable unshared allocation and extent for the borrowed
receiver. It also assumes the associated numeric pointer and size conditions.
The bridge is trusted rather than verified, is not used in production, and
does not establish that the original accessor or allocator satisfies these
obligations. Its numeric-carrier and immutable-constructor controls must
pass before the transformed accessor is checked.

The user also approved a separate diagnostic-only assumption that this
bridge length equals `len()` on the same borrowed receiver. The experimental
trusted signature cannot encode that its length argument is the result of
that receiver's `len()`. It is only valid for the one guarded diagnostic call
that supplies that result and must not be reused as a general contract.
Neither the equality nor the getter or allocator is verified by assuming it.

The user approved a diagnostic-only `Vec<u8>` allocation bridge. On normal
return it assumes that the zero-length vector and returned pointer identify
the same live owned allocation with at least the requested capacity, proper
alignment and numeric bounds; zero capacity permits no nonzero byte access.
The trusted bridge is not a proof of allocation identity, provenance,
initialization, `set_len` safety, the original copy body or M2.

Shared-memory effects/concurrency, Windows, 32-bit arithmetic, fd_pwrite,
general Memory APIs, compiler correctness, contents, rights and filesystem
confinement are excluded. This is a scoped memory-isolation investigation.
