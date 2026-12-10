# Trust boundaries and open obligations

Only the unmodified pinned Flux is allowed. Every modified-compiler result is
invalid, including the historical full-crate adapter, async and tuple candidate
claims. See invalidated_compiler_results.json. Only independent baseline checks
can establish retained contracts. The external trust boundaries below remain
unchanged; this invalidation grants no new assumptions.

The user separately approved the private concrete tuple-accessor refactor.
That was the first registered runtime change; the current cumulative changes
are recorded in runtime_changes.json. Historical evidence below used slice_parts
is checked with its default tuple contract, not trusted. Production bounds
checks and two mutation controls passed in run 48452374872: three Wiggle bodies,
12 constraints, 100 excluded/trusted and zero ignored. An attempted exact input
tuple/count contract hit the pinned tuple-sort limitation and remains unproved
in explicit capability probes; no identity assumption was added. The earlier
snapshot proof alone is not treated as a production proof.

The latest autonomous continuation permits behavior-preserving production
refactors while retaining these boundaries. Named GuestPtr slice storage now
checks concrete tuple conversions, named construction and scalar/array methods
with stock Flux: exact 18-body component coverage and seven Rust-valid semantic
mutation rejections. Generic whole-tuple logical identity is not inferred from
the conversion abstraction. Existing tuple API, layouts, values and auto traits
are checked separately for compatibility. The selector, typed reads/copy and
caller composition remain open until their actual contracts/controls pass.
No scheduling implementation, local worker or guest-memory access acquired a
new trusted annotation. See POINTER_STORAGE_REVIEW.md.

The user approved the selected VM allocation contract proposed in
VM_ALLOCATION_CONTRACT_REVIEW.md. Its original forwarding and mutation checks
passed in run 48447833151, in the no-std diagnostic configuration. The exact
machine boundary is recorded in
[vm_allocation_contract.json](vm_allocation_contract.json). Four production
observations are explicitly trusted: StoreOpaque's Index<StoreInstanceId>,
Instance::memory, VMMemoryDefinition::current_length and VmPtr::as_ptr.
The last requires a valid selected-allocation witness. No arbitrary integer
address or VmPtr receives an allocation capacity.

The store borrow carries a first-order generation token. The symbolic
fd_read_vm_allocation lookup is indexed by that token, store-instance identity
and defined memory index. It has no lookup axioms. Each result carries a base,
logical extent and validity
bit. A valid witness requires a non-null base, nonnegative isize-sized extent
and no address wrap. MemoryRanges retains that same selected map entry across
its length lookup and pointer lookup. Correct initialization, exclusivity,
allocation generation and stability during the store borrow are T-LINMEM/T-RUST
assumptions. Memory::data_ranges_and_store_data_mut supplying this witness is
an explicit producer assumption, not a checked producer-body theorem.

Memory::internal_data_size, MemoryRanges::len, into_range_mut and data_range_mut
checked (four bodies, 14 constraints), as did the original Wasmtime-enabled
GuestMemory::validate_range (one body, seven constraints). Five original-body
mutations were rejected. These bodies are not explicitly trusted. Standard
Flux flags and runtime bodies remain unchanged. The original
loader's earlier zero-constraint probe is historical feasibility evidence;
its body is not added to the checked range-forwarding claim.

The historical full WASI crate Unix-adapter check used a modified compiler and
is invalid evidence. Its count contract requires unmodified-Flux verification.
Heap effects and caller composition remain open. The original Wiggle range arithmetic contract
also checked, including the selected slice length for slice-backed variants.
The generated linker's `MemoryRanges` bound remains open. The checked bodies
depend on the external primitive and standard-library assumptions below.

On December 9 the user approved a distribution change for T-MACHINERY: rebuild
the same recorded Fixpoint source revision with its unchanged Stack lock after
the historical prebuilt artifact became unavailable. Flux, Rust, Z3 and proof
flags stay pinned. The new executable is identified by a source-build receipt
and still requires all existing controls; it is not claimed byte-identical to
the historical binary. See [TOOLCHAIN_RECOVERY.md](TOOLCHAIN_RECOVERY.md).

The user subsequently approved a narrow T-CORE external specification for
`core::slice::from_raw_parts_mut`: exact element count with explicit spatial,
alignment, non-null, isize-size and nonwrapping requirements. Its Rust unsafe
premises still include initialized elements in one live allocation and
exclusive access for the returned lifetime (T-RUST). The contract does not
manufacture provenance, prove VM lookup consistency, or trust a local wrapper.
The prepared byte/u32/ZST and borrowed-slice probes require positive checks
and wrong-length/capacity/alignment/nullability/isize controls. See
[SLICE_CONTRACT_REVIEW.md](SLICE_CONTRACT_REVIEW.md). The four positive bodies
and six negative controls passed in runs 48440003420/48441399449. No new
VM-origin contract was included in that constructor approval or those results.
The subsequent separately approved VM boundary is described above.

| ID | External assumption / machinery | Exact boundary and limitation |
| --- | --- | --- |
| T-LINMEM | Correct live selected linear-memory allocation, base/length, permissions and lifetime | The binding selects a Wasmtime Memory belonging to the caller's store. `MemoryRanges` retains Memory instance/index plus the StoreOpaque borrow; `.data()` and `.into_range_mut()` obtain base/current_length from that definition. Allocation origin correctness is assumed. Accessor forwarding, the consistency of `.len()` with that definition and guest offset validation still require checked contracts. The assumption never supplies guest-pointer validity. |
| T-FILE | Rust std / OS read primitive | The trusted external signature bounds the successful count by the supplied mutable slice length. Confinement to that slice on success and error and lack of effects on unrelated allocations are explicit external assumptions. The original Unix adapter forwards the same slice directly. Its local count postcondition requires rechecking with unmodified Flux. |
| T-RUST | Rust model, valid references and borrow/lifetime guarantees | Supplied slices describe valid initialized bytes for their stated lifetime. Rust references contribute provenance and exclusive/shared access guarantees. Numerical base/extent refinements are not a proof of those facts for an unsafe slice constructor. |
| T-CORE | Pinned Flux standard-library specifications | Reviewed slice len/as_ptr/as_mut_ptr/get/index and pointer add/copy semantics are pinned by Git blob IDs in `pins.json`; arithmetic Option/refinement specs are pinned with the same source revision. Slice indexing uses `start <= end <= len`; pointer specs retain base, address and remaining capacity. These specifications do not prove temporal safety or general heap framing. `from_raw_parts`, align_to, atomics, generic transparent types, conversions and async dependencies need further narrow specs/review in M1 onward. |
| T-RANGE | Standard `Range<usize>` endpoint cloning and length | `Range<Idx>` clones its two fields according to `Idx::cloned`. `usize::clone` returns its input. Exact size iteration uses `end - start` with zero for an empty or reversed range. The external specifications are pinned to the reviewed Rust source and have positive and incorrect-result controls. |
| T-VEC | Standard owned Vec behavior | Allocation, initialized elements, length/capacity and truncate semantics. Caller use of the read count, closure ownership, selected guest destination, and copy length remain obligations; no whole-worker wrapper is assumed safe. |
| T-STREAM | Owned host stream result | Stream/Bytes/Vec ownership and valid contents; no guest buffer is supplied to the primitive. P1's explicit returned-length check remains to be verified. A dynamic embedder stream's other effects must be declared at that external boundary; debug assertions do not prove its contract. |
| T-TASK | Trusted scheduling and result forwarding, authorized November 18, 2026 | Inline/worker dispatch, Tokio scheduling and join/poll/drop plumbing are assumed to preserve captured inputs and forward the exact callback result and its established contracts on normal completion. Ownership/lifetimes are respected; task machinery adds no guest effects beyond the callback. Cancellation need not stop a running blocking read. Callback preconditions, its body and owned capture discipline remain obligations. See SCHEDULING.md; this is an assumption, not a scheduler proof or an implemented Flux forwarding contract. |
| T-MACHINERY | Unmodified pinned Flux, Rust compiler model, solver and external specs | `pins.json` records revisions and proof flags. baseline_checker.json pins the accepted driver and standard metadata; overrides/mismatches fail closed. All patched-compiler results are invalid. Strict M0 controls are mandatory. Async/result/effect composition remains open. The upstream Cargo bootstrap remains non-hermetic. |

Local M0 probe functions: `addition`, `slice_read`, `pointer_copy`. No trusted or
ignored annotations exist in that harness. They are checker tests, not extracted
or reimplemented models of production functions. The successful case's three
contracts, the ordinary Rust compilation of all variants, and the specific
negative Flux diagnostics must all pass with the unmodified pinned checker.

The four explicitly trusted production observations are listed above and in
the contract inventory. There are no explicit ignore annotations. Flux counts
functions excluded by an include selector as trusted; all such bodies remain
unverified here. The M0 harness's empty explicit-annotation inventory never means all
dependencies have been verified. In
particular, `first_non_empty_iovec`, typed spatial validation, general raw slice formation,
atomics, the direct caller, Vec worker, streams, cancellation, selected memory
identity across await and generated ABI stores are all open. Host-only descriptor
initialization/lookup/fuel/error code needs narrow no-guest-effect accounting.
Scheduler internals and result forwarding are now assumed under T-TASK, as
authorized in [the scheduling scope decision](SCHEDULING.md). Callback capture
discipline, guest-memory validity across suspension and all guest accesses remain
open. No broad ignore/trust annotation discharges those obligations. The new
policy adds no scheduler-body proof. The four VM observations above belong to
the separately approved allocation boundary.

A future successful helper proof requires well-typed temporary mutations of its
original body, including removal of its bounds check and inflated access width or
offset. Its callers must establish that helper's preconditions. Runtime boundary
tests supplement that check and cannot close a universal proof obligation.

Excluded surfaces remain those in `PLAN.md`: other hostcalls, general Memory
read/write, compiler correctness, component ABI, descriptor rights, filesystem
confinement, file-content correctness and allocator verification. Shared memory
is a reachable fd_read variant explicitly excluded while its concurrency and
raw-copy/atomic obligations remain unresolved. These exclusions are not bugs.
