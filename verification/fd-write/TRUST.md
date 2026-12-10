# fd_write trusted boundaries and open obligations

Continuation rule: never modify Flux. All historical modified-compiler results
are invalid verification evidence, including inherited fd_read results. Keep
archives as diagnostics only. Try annotations first; on unexpected Flux failure,
stop, show the exact diagnostic and submit a behavior-preserving production-code
workaround for user review before applying it. Never relax proof restrictions,
weaken contracts or broaden this trust boundary. Earlier discussion clauses
do not create an exception to these prohibitions.

The user-approved private byte-slice tuple accessor is a production proof
target with an exact identity annotation, not a trusted helper. Its runtime
patch and annotation are registered separately and must pass Actions checks.
The production refactor introduces no new assumption or primitive contract.

These are the declared proof boundaries. The reviewed immutable constructor
specification passed its isolated acceptance controls in run 48626134548.
The explicitly gated original-text data() snapshot loaded the same hash-matched
primitive in run 48627875894 and left its VM caller premises open. No fd_write
production body is trusted wholesale.
The initial theorem is unshared memory on Linux x86-64, WASI P1 with P2.

| ID | Boundary | Assumption and remaining local obligation |
| --- | --- | --- |
| T-LINMEM | Wasmtime allocation origin | Selected memory is a live allocation with correct logical base/extent and permissions. Prove local selection, VM lookup forwarding and checked guest ranges; arbitrary guest offsets are never assumed valid. |
| T-RUST | Rust references and ownership | Valid slices carry initialized contents, lifetime and access guarantees. Raw slice constructors still require allocation, alignment, size, provenance and aliasing premises; address inequalities alone are insufficient. |
| T-CORE | Pinned Flux primitive specifications and isolated constructor extension | Reuse reviewed arithmetic/slice/pointer specifications recorded in the inherited pins. The user-authorized `immutable_slice_specs.rs` supplies exact immutable constructor length with generic byte capacity, alignment, non-nullness, isize and nonwrapping premises. T-RUST/T-LINMEM validity obligations remain explicit. Its acceptance harness and explicitly gated original data() diagnostic load it with source/artifact hashes; older checks retain inherited specs. Option success and all composition remain open. |
| T-WRITE | std/OS positioned write primitives | Once reviewed and encoded, primitives may read only the supplied input region, successful count is bounded by its length, and they do not mutate guest memory or access unrelated allocations through that buffer. This external behavior is assumed, not established by a count refinement. Local positioned/append adapters remain proof targets. |
| T-VEC | Host owned buffers | Standard allocation, length/capacity, initialized bytes and owned copying semantics. Actual source bounds, raw-copy capacities, set_len and capture discipline remain local proof obligations. |
| T-STREAM | External output stream | Owned chunks are valid host bytes. State any embedder effects at this boundary. No implicit guest pointer access or whole-loop safety assumption. The local chunking loop remains a proof target. |
| T-TASK | Scheduling and exact result forwarding | Carry forward fd_read's documented scheduling boundary: dispatch/poll/join/drop preserve captured inputs and forward callback results/contracts on normal completion. Task plumbing adds no guest effects. Callback body, owned captures, await composition and guest lifetime remain open. Cancellation can leave a host operation running. |
| T-MACHINERY | Compiler, Flux and solvers | Stock Flux revision, Rust, Z3 and same-source Fixpoint build pinned by inherited tooling. Record identities and repeat positive/negative controls. Source rebuild is not historical binary equivalence; upstream bootstrap is not fully hermetic. |

Flux may count unselected bodies as trusted. Zero explicit trusted annotations
does not mean all reached code is verified. Inventory selected/excluded bodies
for each result. Return counts alone do not establish input-read confinement,
memory framing, cross-instance noninterference or temporal safety.

The [fd_read mutable constructor proposal](../flux/SLICE_CONTRACT_REVIEW.md)
remains unimplemented. The separate user-authorized immutable primitive is
described in [its review](IMMUTABLE_SLICE_CONTRACT_REVIEW.md). No trusted VM or
pointer bridge, checker patch or proof restriction relaxation is introduced.
No further trust expansion is authorized. A production workaround must preserve
these boundaries and all existing proof obligations.

Shared-memory effects/concurrency, Windows, 32-bit arithmetic, fd_pwrite,
general Memory APIs, compiler correctness, contents, rights and filesystem
confinement are excluded. This is a scoped memory-isolation investigation.
