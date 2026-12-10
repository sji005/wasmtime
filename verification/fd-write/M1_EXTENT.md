# Separate the two missing extent relationships

The continuation rule in PLAN.md supersedes historical next-step language here:
never modify Flux; modified-compiler results are invalid proof evidence. Keep
annotations first, stop unexpected failures and submit a behavior-preserving
production workaround for user review. No restriction/contract weakening or
trust expansion is allowed. M1_REVIEW.md contains the now-approved production
accessor patch. Run 48636919385 stopped at its exact identity annotation's
abstract-sort error before mutations or caller checking. The separate candidate
in M1_REPRESENTATION_REVIEW.md is unapplied; neither discharges the VM obligations
below.

## Current checkpoint: accepted constructor, open original caller

Run 48626134548 passed the reviewed immutable primitive's 22 isolated controls,
including exact borrowed reconstruction and its wrong-length rejection. It also
passed the original-text fuel guard and missing-guard control. The older
constructor/VM experiments below intentionally retain their original spec set.

Run 48627875894 repeated all 22 controls, then loaded the hash-matched primitive
only into the selected original-text data() snapshot. Ordinary Rust passed.
Flux emitted six normal E0999 precondition failures at its raw constructor:

| Unproved numeric premise | Meaning at this call |
| --- | --- |
| `p.addr > 0` | The VM pointer conversion has not forwarded non-nullness. |
| `p.base <= p.addr` | The reconstructed address has not been related to its allocation base. |
| `p.size >= 0` | Remaining allocation capacity has not been forwarded. |
| `len <= p.size` | The loaded byte extent has not been bounded by that capacity. |
| `len <= isize::MAX` | The original VM length getter supplies no checked size bound. |
| `p.addr + len <= usize::MAX` | The call lacks the capacity fact needed to derive no-wrap. |

These are related obligations, not six independent missing assumptions:
nonnegative length plus byte capacity implies nonnegative remaining capacity,
and the existing pointer invariant plus byte capacity implies no-wrap. Alignment
for u8 is trivial. No completed positive coverage summary is claimed for data(),
and no mutation follows its failed positive. This is neither a checker crash
nor evidence that Wasmtime violates these conditions at runtime.

The next annotation-first work must carry the selected store/instance/index,
allocation base/capacity and stable unshared extent along the actual path:
`data_ranges_and_store_data_mut` -> `MemoryRanges` -> store index ->
`Instance::memory` -> `VMMemoryDefinition::load` -> `current_length` and
`VmPtr::as_ptr`. The allocation-facing source `vm/memory.rs::vmmemory` derives
base and byte_size from the same LinearMemory; that relation is not yet encoded
or checked through the VM copies. The source uses exposed-provenance conversion
inside `VmPtr::as_non_null`, and VM definition loading contains a raw dereference.
Both require explicit treatment under the current raw-deref restriction.

Do not assign allocation capacity to every VmPtr: it also has dangling pointer
constructors and carries no length itself. Do not equate every relaxed atomic
load: the general getter serves shared memories. Any new trusted VM/provenance
bridge or primitive contract needs its own concrete review and user discussion;
the immutable constructor authorization does not cover it. Keep numeric bounds
separate from initialization, provenance, permissions and lifetime obligations.

## Historical diagnostics

Run 48513013948 isolated the original-text accessors and found a real failure
of the verification caller's explicit true-result postcondition. The next
runner, `m1_frontier.py`, separates constructor length from VM forwarding.
No production body/annotation, primitive specification, checker, trusted
assumption or restriction changes in this experiment.

## Immutable constructor, without VM lookup

Use a standalone diagnostic function that rebuilds a borrowed immutable u8
slice with `core::slice::from_raw_parts(source.as_ptr(), source.len())`.
The input slice supplies a live, initialized allocation and the Rust signature
ties the output lifetime to the input. The borrow prevents mutation through
safe aliases for that lifetime (u8 has no interior mutability). This avoids
pretending that numeric pointer bounds alone establish Rust reference validity.

Check an exact-length borrowed identity function first and require its
Rust-compilable zero-length return mutation to fail Flux. Then compare the
constructor's weak isize bound with the exact source-length postcondition.
If the exact positive fails, do not run constructor mutations or call the
failure a rejected negative. If it passes, require its well-typed zero-length
constructor mutation to fail. These are primitive-boundary diagnostics, not
production accessor proofs, and none of the mutations is executed.

## Original VM lookup paths, without a slice constructor

Use a full Wasmtime snapshot and the established stock file-glob mechanism.
Relocate exact original method text for `Memory::internal_data_size` and
`VMMemoryDefinition::current_length` in addition to `MemoryRanges::len`.
All other methods remain present. An untrusted caller compares `memory.len()`
with `current_length()` reached through the matching memory handle/store
lookup. Select all four bodies together, including the caller. Record exact
source/relocation hashes, flags and feature subset; a passing group must
count exactly four checked bodies and zero ignored. An open group has no
passing coverage summary and yields no theorem.

This tests extent forwarding without involving `from_raw_parts`. Default
getter contracts and the AtomicUsize load model are unchanged. In particular,
do not annotate the general VM getter as an unconditionally pure stable
function: its documented relaxed atomic behavior includes shared memory.
Any future stable-extent relationship must be tied to the selected unshared
memory, its store/instance/index and the borrow interval. A raw constructor
contract alone could not supply that relationship.

## M1 binding regressions

Extend the original generated P1 binding tests with 14 cases: metadata
alignment/address boundaries, zero-count behavior, exact-fit/misaligned result
stores, first-nonempty stopping, error ordering for invalid descriptors and
metadata, metadata/payload fuel exhaustion and exact fuel. Compare whole guest
memory and output pipes, including sentinels on errno/trap exits. The cases
also distinguish output emitted before a bad result pointer from an errno
branch that never attempts its invalid result pointer. These are concrete
runtime results, separate from universal proof obligations.

All compilation, checks, formatting and execution occur on Actions. M0 and
the independent integration job repeat. The environment job remains failed
while M1 is open, even if diagnostic collection completes normally. Archive
the full artifacts with published digest verification and propose any new
primitive/trust remedy only after inspecting the actual diagnostics.

## Results: run 48520900450

Both frontiers failed normally after ordinary Rust passed. Exact immutable
reconstruction still lacked its returned-length postcondition even with a
real input borrow. The VM-only comparison independently lacked a proof of
matching length, selecting the three original getters and the untrusted
caller. No passing count is claimed for that failed group. The borrowed
identity control checked and its Rust-compilable wrong-length mutation failed
Flux; the reconstruction's weak bound checked one body/constraint. No crash.
Independent integration passed four tests and all 33 scenarios. See STATUS.md
and evidence/run-48520900450 for exact commands and digest-verified artifacts.

The continuation also isolates original consume_fuel in a full WASI snapshot
to check the guard against unsigned subtraction underflow. The positive has
no stronger state-transition contract; a missing-guard mutation is required
before claiming even this local arithmetic result. Guest effects, complete
fuel-cost accounting and generated binding composition remain separate.

The first full WASI fuel attempt (run 48522957315) compiled normally but
triggered the stock selector's conservative handling of foreign bitflags
definition paths. It selected unrelated filesystem OpenMode code and crashed
on an associated InternalBitFlags type. It stopped before mutation; no fuel
proof follows. The next selection experiment sets only the compiler process's
working directory to `/` and uses the corresponding relative file glob.
All source/dependency/output paths remain absolute; Cargo stays in its normal
repository directory. Real registry macro paths can then be normalized under
the source-map working directory and excluded by the existing glob match.
No checker code, trust attribute or production body changes. Require matching
ordinary compilation, exactly one checked body, zero ignored and the normal
missing-guard underflow control. Record actual compiler context separately.

Run 48523987333 passed ordinary compilation with the explicit `/` context,
but Flux attempted to create a temporary file there and stopped with
PermissionDenied at global_env.rs:80. It yielded no fuel result or mutation.
The retry retains the ordinary compiler context that already compiled and
sets the stock lean-dir output path to the absolute case artifact directory,
where Flux creates its temporary directory even when Lean checking is off.
All source/dependency/output paths remain absolute and the glob is relative
to `/`. This changes an output location, not verification mode or permissions.

Run 48525222008 then checked the original-text fuel method: exactly 1 checked,
5184 excluded/trusted, 0 ignored, 2 constraints. The missing-guard mutation
compiled ordinarily and was rejected by Flux at `self.hostcall_fuel -= fuel`.
Flux labels that subtraction diagnostic “arithmetic operation may overflow”.
The harness expected the narrower word “underflow” and therefore failed its
control gate despite the genuine arithmetic rejection. Preserve that original
report and distinguish the verified local guard from the failed job label.
The continuation accepts the pinned checker's over/underflow diagnostic at
that exact subtraction; no checker setting, method text or mutation changes.
