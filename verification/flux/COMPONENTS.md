# The fd_read path, component by component

Autonomous continuation (December 10): latest user authorization permits minimal
behavior-preserving production refactors and trusts scheduling under existing
T-TASK. Flux and proof restrictions remain fixed. The current working scope is
40 frozen inputs, 37 edges, 89 attributes and ten cumulative runtime source
records. A full-std dependency check now checks the original selector and its
two fuel support methods plus ReadBuffer::new under their isolation-oriented
contracts. This is not a first-selection/fuel-accounting theorem. The applied
named-storage remedy is described in
[POINTER_STORAGE_REVIEW.md](POINTER_STORAGE_REVIEW.md). The production pointer
component checks 18 exact bodies with zero ignored bodies and eight Rust-valid refinement
rejections. The isolated positive/five mutations and ordinary old/new API
comparison remain separately labeled evidence.

The actual generated P1 Iovec reader and size/alignment methods now check with
exact three-method coverage; its 2522 tracing initializers are counted separately.
Actual unshared byte-copy/u32 helpers check and reject four spatial mutations.
The new VM base-pointer accessor and four prior forwarding methods check using
the existing allocation witness/observations. Eight Wiggle regressions pass,
including 78144 comparisons with the retained shared atomic path. See
[TYPED_READ_COMPONENTS.md](TYPED_READ_COMPONENTS.md) and
`evidence/local-typed-read-checkpoint/receipt.json`. Conditional pointer stride
and Iovec layout consistency also check. Caller composition and the full
hostcall remain open.

The actual owned-buffer worker and Unix read adapter check as two bodies.
The byte-write/copy-back component checks six bodies: write_unshared_bytes,
copy_from_bytes_at, GuestMemory::write, u32::write, as_slice_mut_at and
validate_range. Four spatial mistakes remain ordinary-Rust-valid but are
refinement-rejected. Shared memory and 32-bit hosts retain their original
write/copy paths. These are sink/component checks, not a proof of the entire
async caller or generated ABI result-store callsite. The evidence receipt is
`evidence/local-byte-write-checkpoint/receipt.json`.

Additional components encountered during integration are the unchanged VM ghost
declaration's container, Linux pagemap Categories flags, imported GuestMemory
variant metadata, and pointer constructors/converters/iterator metadata. The
first required moving the same logical declaration to a private unit constant;
Categories required concrete flags storage preserving supported API and ioctl
layout; the memory-kind predicate required an equivalent exhaustive match.
Actual full-std VM forwarding checked four methods (plus four tracing statics),
14 constraints; the memory-kind predicate checked one method, three constraints.
These extend component evidence; caller composition remains open. The previous
accepted CI checkpoint and historical restrictions follow below.

Earlier committed CI checkpoint: run 48567978456 is green after the approved
annotation-only strengthening. ReadBuffer's three contracts/five mutations,
VM forwarding/five mutations, range/worker controls and both four-body production
accessor configurations passed; the no-std Wasmtime accessor's three mutations
were rejected. L18 is closed within that scope. Whole-associated-tuple capability
probes retain L10/L11; original selector, typed-copy, caller/effect composition
and the whole fd_read theorem remain open. Runtime code, Flux and trust unchanged.

Current source scope is 37 frozen inputs, 34 recorded edges, 59 registered
annotations and four cumulative runtime source records. The approved scalar
payload, filesystem flags and Wiggle generator refactors are applied. Coverage
requires exactly three ReadBuffer methods and accounts for tracing statics
separately; all eight coverage regression tests pass. Historical run-by-run
checkpoints are retained in STATUS.md and the evidence directories.

This is the reading map for `flux/fd-read-memory-isolation`, based on Wasmtime
`7c83a428028b44e1a73b40aa6a912d6700983624`. The initial theorem targets Linux
x86-64, Preview 1 with Preview 2 dependencies, and unshared guest memory.
The complete hostcall theorem is open. This map groups all 34 inspected edges
in [coverage.json](coverage.json); it is an inspection inventory, not a proof
that the graph is complete. Source hashes are in [sources.json](sources.json).

ReadBuffer (E34) carries concrete payload offset/count through fd_read, and
Wiggle's scalar helpers hold the reviewed validation/copy operations. The
constructor, length, prefix and mutable byte-accessor results above apply to
these current production bodies, relative to the recorded contracts. Exact
selector-to-field identity, typed copy-back and whole-caller effects are open.
The compatibility histories in components 20–28 retain the earlier macro
blockers and reviewed remedies; the current accepted proof state is above.

All modified-compiler results are invalid, including older compatibility,
adapter and async experiments. See invalidated_compiler_results.json. Only
independent unmodified-Flux reruns can establish retained contracts. The local
compiler source and both workflows now use the pinned unmodified version;
baseline_checker.py guards compiler and standard-metadata identity. Record and
explain unexpected Flux failures; the latest user instruction authorizes minimal
behavior-preserving production workarounds without repeated approval.

The selected VM allocation boundary was subsequently approved. Its exact four
trusted observations and producer premise are inventoried in
[vm_allocation_contract.json](vm_allocation_contract.json). The implementation
passed original forwarding and five mutation checks in run 48447833151.
The original validator and the temporary Wasmtime-enabled accessor experiment
also checked. That approval changed no runtime body, shared-memory scope or
proof flag.
The user subsequently approved the concrete tuple-accessor refactor for
component 12. It is applied as the sole change in runtime_changes.json;
production bounds checks and two new mutations passed in run 48452374872.
Full std remains open. Attempts at
exact tuple identity/count hit the pinned tuple-sort limitation (L10–L11).
That stronger goal stays open in explicit capability probes; it is not replaced
by an identity assumption. No further trust or proof-flag changes are included.

## Reading the path

```text
guest fd, iovecs pointer/count, nread pointer
  -> generated linker selects caller memory and splits the store borrow
  -> generated ABI wrapper constructs the iovec-array GuestPtr
  -> first_non_empty_iovec
       -> consume fuel
       -> GuestPtr::iter / add
       -> generated Iovec::read
            -> two u32 reads -> range/alignment checks -> atomic loads
       -> select first nonempty payload, or (0, 0)
  -> descriptor lookup
       -> file: acquire validated mutable guest slice
            -> direct: Unix adapter -> FileExt::read_at
            -> worker: drop guest slice; owned Vec -> file read -> truncate
                 -> await returned Vec -> get_range -> copy_from_slice
            -> checked file-position update
       -> stdin: owned stream read -> explicit length check
            -> get_range -> copy_from_slice
       -> other descriptor: error
  -> generated Ok branch: u32 nread write -> validation -> atomic store
  -> generated Err branch: errno/trap handling without nread store
```

## Major components and their proof boundaries

| Component / edges | Where to read | Role and facts that must cross the boundary | Current evidence and gap |
| --- | --- | --- | --- |
| 1. Linker memory selection — E01 | [wasmtime.rs](../../crates/wiggle/generate/src/wasmtime.rs) | Resolve the caller export named `memory`; distinguish unshared and shared memories. Establish which memory is the principal for all later accesses. Missing/wrong export traps. | Generated expansion archived. Selected live allocation is the T-LINMEM assumption; forwarding through local setup remains open. |
| 2. Store borrow and Memory handle — E02, E30 | [memory.rs](../../crates/wasmtime/src/runtime/memory.rs), [store.rs](../../crates/wasmtime/src/runtime/store.rs) | `data_ranges_and_store_data_mut` checks the same store, splits host data from `StoreOpaque`, and retains the Memory handle in `MemoryRanges`. Preserve store, instance and memory index together. | Producer selection, live allocation and borrow/generation correctness remain T-LINMEM/T-RUST premises. The original MemoryRanges reborrow and forwarding now check relative to them. |
| 3. Selected VM definition — E29, E31, E32, E33 | [data.rs](../../crates/wasmtime/src/runtime/store/data.rs), [instance.rs](../../crates/wasmtime/src/runtime/vm/instance.rs), [vmcontext.rs](../../crates/wasmtime/src/runtime/vm/vmcontext.rs), [provenance.rs](../../crates/wasmtime/src/runtime/vm/provenance.rs) | Look up the instance and indexed `VMMemoryDefinition`. Its base and `current_length` must describe the same selected allocation. `VmPtr` reconstructs the pointer from an exposed numeric address. | The separately approved T-LINMEM contract is implemented at four named trusted observations. A first-order generation token plus symbolic lookup ties base/extent to the actual handle fields. Arbitrary VmPtr/address values receive no capacity. This is an explicit origin assumption, not a loader/provenance proof. See VM_ALLOCATION_CONTRACT_REVIEW.md. |
| 4. MemoryRanges byte access — E03, E04 | [memory.rs](../../crates/wasmtime/src/runtime/memory.rs), [provenance argument](MEMORY_RANGES.md) | `data` forms an immutable full-memory slice for reads. `data_range_mut` reborrows and delegates to `into_range_mut`, whose guard rejects reversed/out-of-bounds ranges before pointer addition and mutable slice formation. | Original internal_data_size, len, into_range_mut and data_range_mut checked: four bodies, 14 constraints, five Rust-valid mutations rejected, relative to T-LINMEM and the approved std constructor. Returned width and conditional Ok now propagate. No-std diagnostic configuration only; immutable data, full std and effects remain open. |
| 5. Generated ABI dispatch — E05 | [funcs.rs](../../crates/wiggle/generate/src/funcs.rs), [captured fd_read](evidence/run-44240968739/fd-read-glue.rs) | Decode raw ABI integers into fd/iovec pointer/count and dispatch to `p1::fd_read`; retain the separate output pointer. A GuestPtr is an unchecked guest offset, not a validity witness. | Expansion inspected and boundary execution tests passed. Universal dispatch/result-effect composition remains open. |
| 6. Fuel and first-nonempty selection — E06 | [p1.rs](../../crates/wasi/src/p1.rs), `first_non_empty_iovec` | Consume metadata fuel, visit descriptors in order, return the first nonempty payload and consume payload fuel. Return `(0, 0)` when all descriptors are empty. Stop on arithmetic, read or fuel errors. | Inspected and concrete all-empty/invalid-metadata cases tested. Original selector and loop contracts remain open. No readv/all-iovec payload model is used. |
| 7. Guest pointer representation and iteration — E07 | [lib.rs](../../crates/wiggle/src/lib.rs), `GuestPtr`, `add`, `iter` | Sized pointers use a u32 offset; slice pointers use an offset/count tuple through `Pointee::Pointer`. Iteration computes `base + index * guest_size` with checked multiplication/addition. Preserve successful offsets and overflow exits. | Specialized iovec arithmetic checked. Run 48263914611 also checked exact successful values through the unchanged specialized and_then expression, with wrong-base/stride controls rejected. Generic associated-type representation, iterator composition and guaranteed Some/Ok success remain open (L01). |
| 8. Generated Iovec reader — E08 | Archived `wasi-expanded.rs` in [generated-glue.zip](evidence/run-44240968739/generated-glue.zip) | Each descriptor has stride 8 and alignment 4. Read the four-byte buffer pointer at offset 0 and four-byte length at offset 4. The payload pointer loaded from metadata still requires independent validation. | Generated layout anchored by the harness; isolated field ranges checked. Actual generated typed reads and their connection to iteration remain open. |
| 9. Typed reads and alignment — E09, E13 | [guest_type.rs](../../crates/wiggle/src/guest_type.rs), [lib.rs](../../crates/wiggle/src/lib.rs), `validate_size_align` / `align_cells` | Validate the full byte range, split/cast cells with correct layout/alignment, prove a scalar exists before indexing, then use relaxed atomic loads and little-endian conversion. This path reads metadata. | Historical original integer layout proofs used modified Flux and must be re-established with stock Flux. Isolated layout/bounds controls do not prove the production macros. Typed conversions, atomic casts and access footprints remain open. Shared concurrency is excluded. |
| 10. Common byte-range validator — E10, E11 | [lib.rs](../../crates/wiggle/src/lib.rs), `validate_range` | Multiply guest count by guest element width with overflow protection; retain offset, ordering, exact byte count and endpoint within memory. Distinguish slice-backed length from MemoryRanges length. | Original Wasmtime-enabled validator now checks the endpoint against the selected extent: one body, seven constraints. Existing slice-backed shifted-offset, removed-guard and halved-width controls still pass. No-std configuration; full typed-access composition remains open. |
| 11. Host descriptor and bookkeeping — E28 | [p1.rs](../../crates/wasi/src/p1.rs), `transact`, descriptor access and `fd_read` | After metadata selection, initialize/look up host descriptors and dispatch File/Stdin/Badf. Host-only dependencies require no-guest-effect accounting. File-position overflow may occur after payload writes. | Source ordering inspected and concrete errors tested. No wholesale descriptor wrapper is trusted; error/effect composition remains open. Filesystem authority is outside this memory theorem. |
| 12. Mutable payload acquisition — E14, E15 | [lib.rs](../../crates/wiggle/src/lib.rs), `as_slice_mut_at`; [p1.rs](../../crates/wasi/src/p1.rs) | Pass explicit selected offset/count, run the original validator and memory match, and require exact returned length. The legacy pointer API delegates. | Current four-body slice-backed accessor check passed in run 48567978456 (14 constraints); Wasmtime-enabled no-std check passed (15 constraints), with three Rust-valid mutations rejected. L18 is closed by the approved annotation strengthening. Exact scalar length and selected extent checked; whole GuestPtr identity, full std and caller composition remain open. |
| 13. Direct file read and external boundary — E16, E17 | [unix.rs](../../crates/wasi/src/filesystem/unix.rs), `read_at_cursor_unspecified`; [file specs](file_read_specs.rs) | Forward exactly the supplied mutable slice to `FileExt::read_at`; successful count must fit that slice. External writes must stay in the slice on success and error and preserve unrelated allocations. | Earlier full-WASI adapter result used a modified compiler and is invalid. Recheck with the unmodified compiler. OS confinement/framing remains T-FILE; caller/effect composition is open. |
| 14. Worker ownership and task machinery — E18, E19, E20 | [p1.rs](../../crates/wasi/src/p1.rs), [filesystem.rs](../../crates/wasi/src/filesystem.rs), [runtime.rs](../../crates/wasi/src/runtime.rs), [scheduling boundary](SCHEDULING.md) | Drop the temporary guest slice, allocate initialized owned Vec, capture host buffer/position, read and truncate, then return the Vec. A cancelled task may finish its host read; it must not retain a borrowed guest pointer. | Synchronous transformed worker's returned-length contract checked with T-FILE/T-VEC. Scheduling and faithful result forwarding are T-TASK. Original callback, captures and async-to-copy composition remain open; L06. |
| 15. Subrange and copy-back — E21, E22 | ReadBuffer::prefix in [p1.rs](../../crates/wasi/src/p1.rs), copy_from_slice_at in [lib.rs](../../crates/wiggle/src/lib.rs) | Establish count <= selected count, checked u32 conversion, unchanged base, equal lengths and complete typed copy bounds. Empty copy still returns before unused-destination validation. | Approved prefix/scalar-helper refactor applied. Actual prefix contract checked with five ReadBuffer mutations rejected in run 48564582171; typed validation, pointer capacities and async caller composition remain open. |
| 16. Stdin and owned stream bytes — E23, E24 | [p1.rs](../../crates/wasi/src/p1.rs), `BlockingMode::read`; [impls.rs](../../crates/wasi-io/src/impls.rs) | Receive owned bytes from the stream boundary, explicitly reject a response longer than the iovec, then subrange/copy back. Account for closed/empty/error outcomes. The stream receives no guest pointer. | T-STREAM covers owned result validity and declared embedder effects. Debug assertions alone give no release guarantee. Original length guard, await and copy remain open. |
| 17. Generated result write and scalar store — E25, E26, E12 | [funcs.rs](../../crates/wiggle/generate/src/funcs.rs), [guest_type.rs](../../crates/wiggle/src/guest_type.rs), `validate_size_align_mut` in [lib.rs](../../crates/wiggle/src/lib.rs) | Only successful fd_read writes `Size=u32` through the separate guest output pointer. Validate all four bytes and alignment, derive the typed cell, then perform the relaxed atomic store. Invalid output can trap after payload effects. | Expansion and execution boundaries inspected/tested. Production generated store, typed write path and complete error/alias composition remain open. |
| 18. Shared-memory alternative — E27 | [wasmtime.rs](../../crates/wiggle/generate/src/wasmtime.rs), shared branches in [lib.rs](../../crates/wiggle/src/lib.rs) | Linker uses SharedMemory data and different cell/copy paths. Bounds, atomics and concurrent mutation require a separate argument. | Reachable but explicitly excluded from the initial theorem. Windows and 32-bit targets are also excluded. |
| 19. Concrete selected payload — E34 | ReadBuffer, first_non_empty_iovec_parts in [p1.rs](../../crates/wasi/src/p1.rs) | Store actual selected scalar offset/count in named fields; keep them through direct, worker and stdin branches. Preserve selector/fuel order and legacy fd_pread result conversion. | Approved code applied. Actual constructor/len/prefix checks passed with exact coverage and all five mutations rejected in run 48564582171; metadata-to-field identity and whole-caller proof remain open. No new trusted descriptor constructor. |

### 20. OpenMode access flags and crate checking boundary

OpenMode is public/re-exported and stored in host File/Dir descriptors.
Filesystem/context code accumulates READ/WRITE and tests contains to enforce
access modes. Its macro expansion also enters the actual P1 checking
environment, where stock Flux reported the L12 bounds obligation and ICE.
The user-approved OPENMODE_PRODUCTION_REVIEW.patch applies concrete usize storage,
explicit operations, the existing public Flags API and identical raw/unknown
bit behavior. It removes the hidden PublicFlags implementation and retains
hidden const iterator constructors; both boundaries are explicit in the review.
Ordinary-Rust comparison passed. The source-guard path registration initially
failed; the user subsequently approved the exact empty annotation-registry
entry in OPENMODE_REGISTRATION_REVIEW.patch. It is applied and the unchanged
guard now passes with 59 attributes and three approved production refactors.
Six production runtime regressions and ordinary P1 compilation passed in run
48532259866. Stock Flux now reports L13 on PathFlags; no completed OpenMode or
ReadBuffer proof is claimed. No guard logic, compiler or proof restriction was
changed, and no runtime repair followed the new failure.
Neighboring flag macros remain potential independent checker obstacles.

### 21. Path resolution and neighboring descriptor flags

PathFlags is crate-private, with SYMLINK_FOLLOW=1. P1 converts Lookupflags to
that bit or empty; stat_at/set_times_at/open_at/metadata_hash_at select
symlink behavior by contains, and link_at rejects the follow bit with Invalid.
Its macro participates in the actual
P1 crate checking environment and caused L13 before the approved replacement.
It carries no payload or
allocation witness. PATHFLAGS_FAILURE_REVIEW.md records the exact diagnostic
and proposes a concrete usize newtype with mask 1, unchanged callers/bit
semantics and the existing flags API. PATHFLAGS_PRODUCTION_REVIEW.md now
contains the exact patch and its comparison evidence: 339 raw values,
114921 ordered pairs, 15 parser/name cases and native compile/const checks.
The user subsequently approved applying it, including hidden-hook removal.
The exact patch is now applied and added to the cumulative filesystem record
while preserving OpenMode's approved replacement/receipt. Ordinary Rust and
six production runtime tests passed in run 48535119556; stock Flux then
stopped at OpenFlags (L14). No completed PathFlags or ReadBuffer proof is
claimed. No Flux or restriction change.
OpenFlags controls create/directory/exclusive/truncate decisions (mask 15),
and DescriptorFlags describes read/write/sync/directory mutation (mask 63).
OpenFlags subsequently received the approved replacement after L14.
DescriptorFlags remains unchanged and now has the observed L15 failure.
No filesystem authority theorem is claimed.

### 22. Open/create flags and host open decisions

OpenFlags is crate-private with CREATE=1, DIRECTORY=2, EXCLUSIVE=4, TRUNCATE=8.
P1 From<Oflags> accumulates those bits. filesystem open_at uses them for
create versus create_new, truncation/write bookkeeping, rejection of
contradictory directory flags, preopen permission enforcement and detecting
a non-directory host result. The checking environment now fails on its macro
at filesystem.rs:696 (L14). OPENFLAGS_FAILURE_REVIEW.md records the exact
diagnostic and an unapplied concrete usize/mask-15 proposal preserving every
contains predicate, raw unknown bits, existing API and caller ordering.
OPENFLAGS_PRODUCTION_REVIEW.md contains the exact reviewed patch and
ordinary-Rust differential evidence: 339 values, 114921 ordered pairs,
21 parser/name inputs, and native metadata/const checks. No new Flux run.
The user subsequently approved this exact patch and hidden-hook removal.
It is now applied in 3455ae4; the cumulative source record retains all prior
approved replacements and patch hashes. Ordinary Rust and six runtime tests
passed in run 48540287872. Stock Flux then reported L15 on DescriptorFlags;
no completed OpenFlags or ReadBuffer proof. No Flux or restriction change.

### 23. Shared OpenFlags conversions across WASI interfaces

Besides P1 From<Oflags>, P2's async filesystem host and P3's filesystem module
convert their generated OpenFlags to the shared crate-private type by the
same four named bits. P2 also has a sync-to-async generated flags bridge.
These conversions were inspected and hashed for the OpenFlags compatibility
review; they remain unchanged. Preserved constants, empty and \|= semantics
retain their results. This is compatibility inventory, not an added P3 or
whole-open_at verification claim; the 34-edge fd_read proof scope is unchanged.

### 24. Descriptor flags, status reporting and open options

DescriptorFlags carries READ=1, WRITE=2, FILE_INTEGRITY_SYNC=4,
DATA_INTEGRITY_SYNC=8, REQUESTED_WRITE_SYNC=16 and MUTATE_DIRECTORY=32.
Unix/Windows status adapters populate sync flags; Descriptor::get_flags adds
recorded access/mutation capabilities. P1 maps read/write bits into fdstat
rights and sync bits into DSYNC/RSYNC/SYNC, and builds requested flags in
path_open. P2/P3 conversions and the P2 sync bridge map the same named bits.
open_at uses them for options, read fallback, unsupported-sync errors and
the existing Windows directory/write result branch. These sources were
inspected as compatibility inventory, without expanding the proof scope.
The current macro causes L15. DESCRIPTORFLAGS_FAILURE_REVIEW.md records an
unapplied concrete usize/mask-63 proposal. DESCRIPTORFLAGS_PRODUCTION_REVIEW.md
contains the exact reviewed patch and isolated comparison: 339 values,
114921 ordered pairs, 22 parser/name inputs and native metadata/const checks.
All 64 known combinations are covered. The user subsequently approved this
exact patch and hidden-hook removal. It is applied in 003311e with earlier
replacements/receipts preserved. Ordinary Rust and six runtime tests passed
in run 48547980431. Stock Flux failed at generated P0 Rights (L16); no
completed DescriptorFlags or ReadBuffer proof. No Flux/restriction change.

### 25. Platform descriptor-status adapters

Unix get_flags reads fcntl_getfl and uses set for its existing platform-gated
DSYNC→REQUESTED_WRITE_SYNC, SYNC→FILE_INTEGRITY_SYNC and
RSYNC→DATA_INTEGRITY_SYNC mappings. Windows maps FILE_WRITE_THROUGH to
REQUESTED_WRITE_SYNC. The DescriptorFlags proposal leaves these exact bodies,
conditions and errors unchanged; preserving empty/set and bit values retains
their output. This is compatibility inspection, not a Unix/Windows status
verification theorem; the initial proof scope remains Linux/P1.

### 26. Wiggle-generated WITX flags

crates/wiggle/generate/src/types/flags.rs emits public flags with the WITX
primitive representation and member-order bit constants through bitflags.
It also emits Display, primitive/ABI TryFrom, From-to-primitive and GuestType
size/align/read/write. Generated P0 Rights now causes L16. The generator was
inspected and a copied candidate was built with ordinary pinned Rust.
WIGGLE_FLAGS_GENERATOR_PRODUCTION_REVIEW.md now records an exact unapplied
generator patch and companion registration patch. Real generated output for
48 definitions passed native API/format/conversion and real guest-memory
comparisons; the actual P1 library also type-checked with the copied candidate.
Display/conversion/GuestType bodies and name/value construction stay exactly
unchanged. Broader hidden PublicFlags removals and six new frozen inputs need
review. No production, trust, feature, guard-logic or Flux change was made.

### 27. Preview 0 compatibility dependency in the P1 crate

lib.rs includes p0 and p1 under the same p1 feature. P0's from_witx invocation
at p0.rs:26 generates wasi_unstable types, including u64 Rights, and adapters
to WasiP1Ctx. It is present in the actual P1 compilation and now blocks the
ReadBuffer positive. It was not excluded. This is dependency/checking
inventory, not a P0 theorem or expansion of the initial P1 proof scope.
The recorded fd_read graph remains 34 edges.

### 28. Generated flags' integer and guest-memory boundary

The generator converts the signed Wasm ABI integer to the unsigned WITX
primitive before flag validation. GuestType reads the same primitive first,
then checks unknown bits; writes extract all raw bits and use the unchanged
primitive store. Size/alignment delegate to that primitive. The unapplied
generator patch preserves those bodies exactly. Native comparison covered
all four widths, empty/partial/full masks, signed/narrowing errors, invalid
flags, alignment/bounds and byte footprints in real unshared/shared memory.
These are finite compatibility tests, with shared cases single-threaded;
they add no fd_read proof, concurrency theorem or trust assumption.

### 29. Production-body selection and coverage accounting boundary

The actual P1 crate is compiled with six name spellings selecting ReadBuffer's
new, len and prefix methods. Other functions are unverified and appear as trusted
in the stock selector's summary. Static initializers contribute to checked but
not processed/trusted counts. Run 48559585070 returned zero with 3991 processed,
2525 checked, 3988 trusted and zero ignored; the exact-three-checked guard stopped.
No mutation was run and no complete ReadBuffer gate is accepted. Exact per-item
identity collection is proposed in READBUFFER_COVERAGE_REVIEW.md, without any
compiler, contract, trust or coverage requirement change. This is a verification
boundary, not an additional runtime operation on guest memory.

The approved diagnostic retry adds only -Ftimings=on. Run 48561509878 retained
2525 timing entries: the exact three ReadBuffer methods once each, plus 1261
tracing __CALLSITE and 1261 nested META static-initializer entries, with no
other body paths. Display paths are not unique DefIds and must not be deduplicated.
Tracing statics describe logging callsites/fields, not payload byte access; the
checker counts them alongside methods. The exact coverage guard still fails,
five mutations/later gates were skipped, and no ReadBuffer gate is accepted.
See READBUFFER_COVERAGE_REVIEW.md and evidence/run-48561509878. Any coverage
accounting change remains an unapplied proposal requiring user review.

## Error order, aliasing and lifetime obligations

Metadata may be read before a bad descriptor is rejected. File reads may modify
payload bytes before file-position overflow is detected. The final `nread`
pointer may alias metadata or payload; its write occurs after hostcall success.
An invalid final pointer can trap without rolling back a completed read. Every
effect must fit when it occurs, including effects before errors. These ordering
facts are inspected, not yet one composed Flux effect theorem.

Rust borrowing and the declared primitive contracts supply reference validity
and lifetime assumptions; integer inequalities alone do not supply provenance,
initialization, exclusivity, or liveness. Worker capture discipline and guest
memory across suspension remain local obligations even with T-TASK.

## Compiler-reported limitations and decisions

These are historical diagnostics retained on this branch. An E0999 proof
failure identifies an open obligation; it does not by itself establish either
a runtime defect or an unsupported compiler feature.

| ID | Exact location / diagnostic evidence | What it establishes | Workaround status |
| --- | --- | --- | --- |
| L01 | [iterator_probe-flux.log](evidence/run-48263914611/iovec-metadata/iterator_probe-flux.log): E0999 `a postcondition cannot be proved` at `.and_then(...)`; note points to `base + index * 8 <= u32::MAX` | Pinned Option::and_then spec does not retain the exact success discriminant needed here. Full offset success has not checked; explicit-match isolated experiment did check. | The annotation-only successful-value contract passed in run 48263914611 (three combined isolated bodies, 15 constraints; wrong-base/stride mutations rejected). It does not establish success for unwrap/expect. Explicit-match production rewrite or changed Option specification still requires discussion. |
| L02 | [provenance_probe-flux.log](evidence/run-44408846497/provenance_probe-flux.log): E0999 `a postcondition cannot be proved` at `with_exposed_provenance_mut(addr)` | A numeric address/extent input does not yield an allocation witness. | A separately approved, selected-allocation bridge is now explicit under T-LINMEM. It requires the valid selected witness; the isolated arbitrary-address provenance theorem remains unproved. |
| L03 | [passing original forwarding](evidence/run-48447833151/vm-allocation/flux.log); [passing accessor experiment](evidence/run-48447833151/slice-accessor-wasmtime/flux.log) | Exact width, guard, pointer capacity and conditional Ok now check in the four original Wasmtime forwarding bodies relative to the approved VM/std boundaries. The expect checks in the existing temporary accessor experiment. | Five original-body mutations rejected. This closes the prior forwarding gap in the no-std configuration. Original associated-tuple access, full std, producer correctness and whole-hostcall effects remain open. |
| L04 | [payload-flux.log](evidence/run-44396215837/payload-flux.log): crash in `fold_unfold.rs:567:26`, handling `Pointee::Pointer` for `[u8]` | Stock checker crashed on the original associated tuple field representation. | The separately approved concrete tuple-accessor workaround is applied as the sole runtime refactor. [Actual production bounds proof](evidence/run-48452374872/slice-accessor-wasmtime/flux.log) and two mutations passed. The helper is not trusted; exact input identity remains open at L10–L11. |
| L05 | [flux.log](evidence/run-44401676665/flux.log): `pagemap` bitflags associated-type checker crash | An unrelated enabled module blocked the initial production probe after its range proof failures. | Existing diagnostic probe disables std to isolate the constructor. This changes the probe feature set, not the production body; full configuration remains open. |
| L06 | Historical async/closure inference and projection failures in [STATUS.md](STATUS.md), with checker patch receipts in the referenced evidence | Compatibility experiments progressed into worker subrange obligations but do not establish input-dependent contracts across await. | Existing authorized T-TASK trusts scheduling/result forwarding only. Future accepted runs use stock pinned Flux; no further async trust expansion has been adopted. |
| L07 | [allocation contract diagnostics](evidence/run-48445725645/flux.log): E0999 `parameter definition cannot be determined` | An equality on an existential map did not determine the selected definition index. | The accepted model carries a first-order generation token directly in the store field and derives the selected entry by token/instance/index. No runtime body or verifier restriction changes. |
| L08 | [higher-order diagnostics](evidence/run-48447012177/flux.log): E0999 `illegal use of refinement parameter` of function sort | Passing the function-valued allocation map through these field/output positions is unsupported by pinned Flux. | First-order generation token and an uninterpreted lookup with no axioms preserve the approved relation. Four trusted observations remain unchanged. |
| L09 | [selector diagnostics](evidence/run-48446300923/flux.log): Rust AST-lowering ICE querying a synthetic opaque lifetime | Source-position include matching reached a HIR node absent from its parent's children. | Existing name-based selection avoids this matcher. A mandatory four-body count and five mutations guard coverage. The pinned checker was not patched. |
| L10 | [production tuple contract diagnostic](evidence/run-48450572442/flux.log): E0999 no field 0/1 on the Pointee::Pointer sort | Even GuestPtr<[u8]>'s refinement index retains an abstract associated sort in this annotation position. Direct tuple projection cannot express the exact helper contract there. | The associated-refinement attempt also failed at L11. Both exact targets are retained in pointer_identity.rs as open capability probes, not accepted production specifications or rejected semantic mutations. |
| L11 | [associated-refinement diagnostic](evidence/run-48451318658/flux.log): E0999 mismatched sorts, expected unit | Pinned sort_of.rs maps Rust tuples to unit; a whole tuple behind the associated type does not become a pair of logical value indices. | Exact identity/count is unproved. Concrete per-component tuple controls are a separate capability test. See POINTER_IDENTITY_REVIEW.md for the source receipt and next checker/representation boundary; no additional trust or flag change has been adopted. |
| L12 | [production ReadBuffer gate](evidence/run-48491984916/flux.log): filesystem.rs:130 bitflags OpenMode emits a bounds obligation and an ICE comparing InternalBitFlags with the PublicFlags::Internal associated type | Stock Flux did not complete the actual P1 crate check; ReadBuffer identity is not established. Ordinary Rust and six runtime regressions passed. | The user separately approved the exact explicit OpenMode implementation and hidden-hook removal. It is applied in 13cf79e. Ordinary Rust and six production runtime tests passed; the next stock-Flux gate now fails at PathFlags (L13). No new ignore/trust, feature exclusion or compiler patch. |
| L13 | [ReadBuffer positive after approved OpenMode repair](evidence/run-48532259866/flux.log): filesystem.rs:413 PathFlags bounds obligation, then ICE comparing InternalBitFlags with PathFlags::PublicFlags::Internal | Same bitflags mechanisms reported for a crate-private path-resolution type. Source scope, baseline identity, ordinary Rust and six production runtime tests passed. No ReadBuffer proof. | The user approved the exact mask-1 production replacement and hidden-hook removal. It is applied in 12936c5; ordinary Rust and six runtime tests passed. Stock Flux now stops at OpenFlags (L14). No Flux, trust or proof-flag change. |
| L14 | [ReadBuffer positive after approved PathFlags repair](evidence/run-48535119556/flux.log): filesystem.rs:696 OpenFlags bounds obligation, then ICE comparing InternalBitFlags with OpenFlags::PublicFlags::Internal | Same bitflags mechanisms reported for the four-bit open/create type. Source scope, baseline identity, ordinary Rust and six runtime tests passed. No ReadBuffer proof. | The user approved the exact mask-15 replacement and hidden-hook removal; applied in 3455ae4. Ordinary Rust and six runtime tests passed, then stock Flux failed at DescriptorFlags (L15). No Flux, trust or restriction change. |
| L15 | [ReadBuffer positive after approved OpenFlags repair](evidence/run-48540287872/flux.log): filesystem.rs:991 DescriptorFlags bounds obligation, then ICE comparing InternalBitFlags with DescriptorFlags::PublicFlags::Internal | Same macro mechanisms reported for the six-bit descriptor/status type. Ordinary Rust and six runtime tests passed. No ReadBuffer proof. | User approved the exact mask-63 replacement and hidden-hook removal; applied in 003311e. Ordinary Rust/runtime checks passed, then stock Flux failed at generated P0 Rights (L16). No Flux/trust/restriction change. |
| L16 | [ReadBuffer positive after approved DescriptorFlags repair](evidence/run-48547980431/flux.log): p0.rs:26 from_witx-generated Rights bounds obligation, then ICE comparing InternalBitFlags with Rights::PublicFlags::Internal | Same macro mechanisms reported in a public generated u64 type. P0 is enabled by the p1 gate. Source scope, baseline identity, ordinary Rust and six runtime tests passed. | The user subsequently approved both exact generator patches including hidden-hook removal, applied in a676f04. Six runtime tests passed and Flux exited zero without the former errors in run 48559585070. The coverage guard now stops at L17; no accepted ReadBuffer gate. Flux/trust/restrictions unchanged. |
| L17 | [ReadBuffer coverage result](evidence/run-48559585070/read-buffer-result.json), confirmed by [timing retry](evidence/run-48561509878/timing-analysis.json): Flux exits zero with 2525 checked, while the former gate required three | Harness coverage mismatch, not a compiler rejection. Exact timings identify new/len/prefix once each plus 2522 tracing static-initializer entries. FnChecked includes statics; 3991 processed minus 3988 trusted equals three functions. | User approved exact-method accounting. Run 48564582171 passed the production positive and rejected all five Rust-valid mutations. No compiler, production, contract, trust or proof-restriction change. |
| L18 | [Slice-backed accessor diagnostic](evidence/run-48564582171/accessor-flux.log): E0999 at lib.rs:166:38, legacy result postcondition unproved | The helper result predicate alone did not imply the legacy predicate over arbitrary abstract integer kinds. No crash or established runtime defect. | User approved an annotation-only conjunction preserving all guarantees. Run 48567978456 passed both four-body accessor configurations and all three Wasmtime accessor mutations; runtime code, Flux, trust and restrictions unchanged. See ACCESSOR_RESULT_CONTRACT_REVIEW.md. |

## Continuation rule agreed December 9, 2026

Current L17 resolution: the user approved exact-method coverage accounting;
run 48564582171 passed the production positive and all five semantic mutations.
The static/function counting obstacle is resolved for ReadBuffer without a
compiler, production, trust or proof-restriction change. The next stop is L18:
legacy as_slice_mut cannot discharge its existing result relation from the
helper's differently expressed result predicate. See
ACCESSOR_RESULT_CONTRACT_REVIEW.md and evidence/run-48564582171/accessor-flux.log.
The proposed annotation-only helper strengthening is unapplied. Iovec,
allocation-extent, Wasmtime-enabled accessor and capability gates were skipped.

The approved, applied production workaround for L10–L11 is recorded in
[POINTER_IDENTITY_PRODUCTION_REVIEW.md](POINTER_IDENTITY_PRODUCTION_REVIEW.md).
It inventories the selected-payload descriptor, selector, direct accessor,
typed copy-back and legacy API boundaries. Full verification is pending.
Flux, proof restrictions and accepted trust remain unchanged.

The user explicitly reaffirmed: **never change the Flux compiler**, including
isolated candidates. The later tuple compiler experiment was reverted; its
candidate results do not satisfy this rule. Use production Wasmtime code and
annotations for workarounds while preserving proof restrictions and trust.
See AGENTS.md and the latest STATUS.md checkpoint. This standing constraint
supersedes any historical proposal to patch compiler/specification machinery.

The first resumed runner hit an infrastructure block before Flux: the moving
Fixpoint nightly download failed its pinned checksum, and the original asset
ID returned 404. The user approved rebuilding the same historical source with
its unchanged dependency lock. That rebuild and its controls passed in run
48263914611; see [TOOLCHAIN_RECOVERY.md](TOOLCHAIN_RECOVERY.md). The new successful
offset contract is reflected in component 7/L01. The user then approved the
constructor contract; runs 48440003420 and 48441399449 checked its positive and
negative controls and a real slice/expect model. Components 3–4/L03 now reflect
those results. [SLICE_CONTRACT_REVIEW.md](SLICE_CONTRACT_REVIEW.md) records the
accepted primitive scope; [VM_ALLOCATION_CONTRACT_REVIEW.md](VM_ALLOCATION_CONTRACT_REVIEW.md)
records the separately approved VM allocation boundary. Its original forwarding
and Wasmtime-enabled validator checks passed in run 48447833151. The machine model
indexes the borrowed store's allocation map by instance identity and memory
index. The map's stability/generation, allocation validity, and the producer
that supplies this witness remain explicit assumptions. Local mutable-range
checks and forwarding now check in the no-std diagnostic configuration.

Try annotations on unchanged production bodies first. Keep stock pinned Flux,
strict overflow and raw-dereference restrictions. Keep unchecked bodies open.
For a compiler limitation, save the source, exact diagnostic, target/features,
command, checker identity and proposed production remedy. Never change Flux,
its proof restrictions or accepted trust to work around the limitation.
Before changing production control flow or representation, report the concrete
limitation and proposed change to the user.
The latest user authorization permits proceeding autonomously with minimal
behavior-preserving production workarounds after reviewing and recording the
failure; repeated approval is no longer required. Flux, strict flags, accepted
trust, existing guarantees and controls remain fixed. See AGENTS.md.

Maintain this map when a major component is discovered or its status changes.
Use STATUS.md for run-by-run evidence and TRUST.md for assumptions. Models and
source snapshots remain explicitly separate from original-body results.
