# fd_read verification report — work in progress

This report is being maintained during the autonomous continuation requested
on December 10, 2026. **The complete fd_read memory-isolation theorem is not
yet established.** A green component pipeline is not an end-to-end proof.

## What we are trying to establish

The user reaffirmed that the objective is **memory isolation only**. Selection
semantics, file contents, cursor correctness, fuel accounting, permissions and
termination are outside the proof objective. Existing behavior remains a
requirement for code changes, checked by review and focused runtime regressions.
Only pointer/length relationships needed for access confinement are pursued.

This narrower objective reduces the remaining proof work. For example, a
copy-back sink can validate arbitrary numeric guest offsets and complete source
lengths; proving the first nonempty iovec was selected is unnecessary for that
sink's memory isolation. It does not remove allocation-origin, complete-effect,
error/cancellation or caller-coverage obligations. Flux's metadata processing
and ordinary build costs remain, so no measured speedup factor is claimed.

Latest write checkpoint: six actual production bodies pass (byte writer,
byte-copy API, generic write forwarding, u32 writer, mutable accessor and range
validator). Four Rust-valid spatial mistakes are refinement-rejected. All eight
Wiggle runtime regressions pass, including comparison with the retained atomic
integer writes and original byte-copy behavior. This does not yet connect the
async caller or generated result-store callsite. Flux and accepted trust remain
unchanged; see evidence/local-byte-write-checkpoint/receipt.json.

The target is the Linux x86-64 Preview 1 call with unshared guest memory,
including its direct-file, worker/copy-back and stdin branches. Each metadata
read, payload write and final result write must stay within the selected linear
memory, with the complete access width and without arithmetic overflow.
The argument includes errors and aliasing: an error after a file read does
not undo the bytes already written, and the final result pointer may overlap
an earlier buffer.

The Rust compiler/lifetime model, the reviewed OS and standard-library contracts,
valid selected allocation and host stream assumptions remain explicit boundaries.
Scheduling is trusted to run the supplied computation and forward its exact
result. Its callback body, captured resources and guest accesses must still be
verified. Shared-memory concurrency, other hostcalls, filesystem authority,
compiler/kernel correctness and allocator internals are outside this first claim.

## What was already checked before this continuation

Run 48567978456 established the current component checkpoint using stock Flux:

- ReadBuffer construction, length and prefix preserve their scalar values;
  five deliberate mistakes in those methods were rejected.
- Byte-range validation and mutable access return the specified size within
  the selected memory. Both slice-backed and Wasmtime-enabled/no-std accessor
  checks passed, including three deliberate accessor mistakes.
- Selected VM forwarding bodies retain the allocation witness; five wrong
  forwarding/length/result variants were rejected under the accepted VM boundary.
- The sequential worker experiment satisfies its returned-length contract.
  It remains an experiment until the actual production worker is connected.
- Isolated iovec arithmetic and allocation-extent controls passed. They do
  not establish the original selector, typed reader or async caller.
- Production boundary tests exercised the generated P1 entry and real byte
  effects. These finite tests complement universal contracts; they do not
  replace them.

The full evidence and component reading map are in STATUS.md, COMPONENTS.md
and evidence/run-48567978456.

## Why verification required production workarounds

Some difficulties have been representational rather than evidence of a runtime
defect. The pinned checker cannot consistently reason about the hidden storage
types expanded by bitflags, or whole tuples hidden behind associated pointer
types. Earlier experiments that modified Flux were discarded and remain invalid.
Accepted work has kept Flux and its strict overflow/raw-pointer restrictions
unchanged, making production representations easier for the checker instead.

The reviewed flags work expands the supported macro API into explicit integer
storage and operations. It preserves named bits, unknown-bit behavior, constant
methods, iteration, formatting and the relevant layout. Hidden implementation
hooks were removed with authorization. Wiggle-generated guest conversions and
memory layout were compared on actual generated types before application.

The scalar ReadBuffer refactor gives the selected offset and count explicit
names, so direct reads, returned prefixes and copy-back do not have to project
an opaque associated tuple. This proves the descriptor's own operations; its
connection to original metadata remains a separate obligation.

An accessor-contract mismatch was resolved by adding a checked guarantee to
the helper, retaining its old guarantees and runtime body. Its original boolean
formula and the wrapper's formula agree for real memory variants but do not
imply each other for arbitrary abstract integer indices. The stronger helper
contract checked in both tested configurations.

## Coverage and dependency integration

The checker's aggregate checked count mixes methods and static initializers.
Per-item timings showed exactly three ReadBuffer methods plus 2522 tracing
initializers. The harness now requires the exact method names once each,
accounts for tracing entries separately, rejects ignored or unexpected bodies
and retains the mutation tests. It does not accept an arbitrary larger count.

The current selector work also needs actual refinement metadata from its
dependencies. Ordinary Rust metadata preserves Rust types but does not expose
all Flux fields or enum variants. Dependency emission is now explicit; excluded
dependency bodies remain unverified, and actual feature configurations are kept.
Missing metadata is not repaired by assuming a local helper's correctness.

A crate-wide logical declaration triggered a Rust macro-reexport lint during
this full dependency build. Moving the identical logical declaration onto a
private unit constant retains its name, parameters and meaning, with no new
axiom or executable behavior. Exact source registration and allowlist tests
ensure that moving the declaration cannot admit arbitrary logical assumptions.

The newly enabled Linux page-map Categories macro hit the same associated-
storage checker crash as earlier flags. Its concrete transparent u64 replacement
passed 689 raw-value cases, 474721 operation pairs and 21 parser/name cases.
Custom formatting, layout and the ioctl call sites are retained. This finite
compatibility evidence is not verification of the kernel page-map subsystem.

Position-based selection reproduced a known AST-lowering crash. Name-based
selection of an existing memory-kind method avoids that selector mechanism.
An exact predicate for its old matches! expression initially failed; spelling
out all three equivalent cases made the predicate check without changing what
the method returns. The original selector postcondition is still being checked.

The next pointer obstacle was concrete: array pointers stored their offset and
length in an associated tuple type, whose components Flux could not name. The
production representation now uses named offset/length fields internally,
while preserving the public tuple constructor and offset, casts, scalar and
slice/string layouts, values and thread-safety traits. Making equivalent type
arguments explicit also avoided a default-type normalization limitation. No
compiler changes or pointer validity assumptions were introduced.

The actual pointer component now checks 18 exactly identified bodies with zero
ignored bodies, and seven Rust-valid semantic mutations are rejected. The
ordinary old/new production comparison passed 324 offset/length pairs and 144
overflow-aware iterator cases, and all five actual Wiggle memory regressions
passed. Generic whole-tuple logical identity remains unsupported; concrete
conversions and the named-parts constructor carry checked component contracts.
These results do not by themselves establish selector/caller composition.

## Remaining work

The actual generated P1 Iovec reader and size/alignment methods now check, with
exact three-method coverage. The typed-length annotation attempt exposed an
immutable raw-slice contract gap. The production workaround uses the existing
checked pointer-copy rules to read unshared integer bytes into local arrays,
retaining shared atomics and the original bounds/alignment/error order. A checked
VM pointer accessor supplies the same existing selected-allocation witness and
exports derived non-nullness. Four helper spatial mutations are rejected, and
six actual Wiggle regressions pass, including 78144 comparisons with shared
atomics. No trusted observation, compiler change or weaker proof flag was added.

These results cover concrete typed reads. Exact pointer displacement/stride and
selector/caller composition still need strengthening and controls. See
TYPED_READ_COMPONENTS.md and evidence/local-typed-read-checkpoint/receipt.json.

The original selector and its address/result composition still need complete
contracts and controls connecting the metadata to the selected buffer. The actual
production worker, typed copy-back, original direct/stdin caller composition,
generated final result store and error/effect framing remain open. Known
whole-associated-tuple capability diagnostics remain recorded as open, rather
than being counted as successful identity proofs.

No completion claim will be made by weakening these obligations, adding broad
trusted wrappers or replacing a production proof with a copied-source model.
