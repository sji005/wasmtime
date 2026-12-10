# fd_write execution checkpoint

## Stock-only rule selected

The user selected the fetched source branch's rule: never modify Flux, do not
broaden trust, and stop on unexpected Flux failures for review of a
behavior-preserving production workaround. Modified-compiler results are
invalid as verification evidence and remain archived as diagnostic history.
The experimental candidate workflow and active VM/Vec bridge steps are
disabled.
This checkpoint supersedes the older continuation instructions below.

## Approved accessor workarounds and stock-Flux diagnostics

The user approved replacing the associated-pointer tuple field reads in
`GuestMemory::as_slice` with concrete accessors. The first implementation used
`slice_parts`; the source guard registered its exact transformation, and the
first workflow's ordinary integration and boundary tests passed. The stock
probe's ordinary compilation passed, but the identity witness failed at the
existing generic `GuestPtr<[T]>::offset_base` refinement:

```text
error[E0999]: no field `0` on sort `<{b0. T } as Pointee>::Pointer::sort`
  --> crates/wiggle/src/lib.rs:486
```

No mutation ran. The user approved a concrete checked tuple identity
contract, but the next run stopped earlier, while parsing that contract in the
generic GuestPtr add probe:

```text
error[E0999]: syntax error
  --> .../wiggle/src/lib.rs:552:74
  --> unexpected token, expected `<eof>`
```

The rejected token was the tuple-return refinement `(u32, u32)[p.pointer]`.
That run did not reach the accessor probe or execute mutations. The user then
approved two private borrowed scalar accessors, each with a concrete checked
field-identity contract. Those edits are being validated under the unchanged
stock checker, strict overflow and raw-dereference restrictions; there is no
new Flux result yet. No trust boundary or verifier restriction was relaxed.
M1 and the full theorem remain open.

Run [48637526528](https://github.com/sji005/wasmtime/actions/runs/48637526528)
passed the integration job: Wiggle and WASI P1 compilation, the original-
binding boundary regressions, and generated ABI capture all succeeded. The
environment job passed M0 and preceding diagnostics, then stopped at the
identity probe; the later extent frontier was skipped.

## Source branch divergence

The latest fetch found six commits on `origin/flux/fd-write-memory-isolation`
that are not on this continuation. Its `AGENTS.md` now says never modify Flux
or broaden trust, while this continuation separately received approval for a
diagnostic checker candidate and a diagnostic Vec allocation bridge. No
source-branch changes have been merged. The candidate results below remain
diagnostic history only. The user resolved the rule conflict by selecting the
source branch's stock-only rule.

## Guest-to-owned-vector copy diagnostic

The next runner-only full Wiggle snapshot selects the original-text
`GuestMemory::to_vec` body with no new contract or trusted specification.
If the default-contract positive passes, a Rust-compilable oversized `set_len`
mutation tests whether stock Flux rejects that specific capacity violation.
Neither outcome establishes source validity, copy effects, initialization,
allocation identity or M2.

[Run 48602436195](https://github.com/sji005/wasmtime/actions/runs/48602436195)
compiled the original-text copy as Rust. Flux crashed in
`fold_unfold.rs:567` on an implicit downcast of the abstract
`<[T] as Pointee>::Pointer` projection. No positive checked-body summary or
mutation was produced. Four integration tests passed. This is a checker
limitation, not a rejected unsafe program or copy proof; M2 remains open.
Full digest-verified [evidence](evidence/run-48602436195/) is retained.
The next runner-only case replaces tuple field projections with a selected,
untrusted `slice_parts` helper in the snapshot. It first repeats the original
case, retains its crash as a failing gate, and labels the transformed case
separately. The helper and transformed body must both check before the
oversized `set_len` control is attempted; neither can prove the original body.

[Run 48604127246](https://github.com/sji005/wasmtime/actions/runs/48604127246)
reproduced the original associated-pointer crash. The transformed snapshot
compiled as Rust and avoided that crash, but Flux failed E0999 on four
`ptr::copy` preconditions; neither selected body received a passing summary
and no mutation was attempted. The pinned, hash-verified Flux specification
requires source and destination validity and alignment. Four integration
tests passed; the environment job failed at the original crash, before the
later M1 frontier step. This snapshot does not prove original copy safety.
Full digest-verified [evidence](evidence/run-48604127246/) is retained.
The user approved a separate, narrowly patched Flux diagnostic, without
weakening the strict overflow or raw-dereference restrictions. The candidate
uses the existing associated-field structural-normalization patch together
with its fail-closed projection patch. Stock M0, candidate M0 and the existing
projection controls must pass before the candidate is used. It is not the
pinned stock checker, and its results will not establish a stock-checker
proof or eliminate the independent `ptr::copy` obligations.

[Run 48614484723](https://github.com/sji005/wasmtime/actions/runs/48614484723)
passed stock M0, the separate candidate M0 and the existing structural
projection controls. The candidate avoided the stock crash on the
original-text `to_vec`, but Flux failed E0999 on all four source/destination
`ptr::copy` validity and alignment preconditions. There was no positive
checked-body summary, so no mutation ran. The generic associated-field sort
control also remained open. The candidate workflow's success means its
diagnostic ran, not that the copy or M2 was proved. The candidate is not the
stock checker and its normalization is not a soundness proof. Full
digest-verified [evidence](evidence/run-48614484723/) is retained.
The next stock-checker diagnostic separates a borrowed `UnsafeCell<u8>`
source from a `Vec<u8>` destination using standalone byte-specialized examples.
Each requires an ordinary Rust positive and exactly one checked body before a
specific oversized-copy or zero-capacity mutation is tried. These examples
do not prove the generic original body or any guest allocation facts.

[Run 48617820582](https://github.com/sji005/wasmtime/actions/runs/48617820582)
checked the standalone `UnsafeCell<u8>`-slice to mutable-slice copy (one
checked, zero trusted, zero ignored, four constraints); an oversized-copy
mutation compiled and was rejected at both source and destination validity.
The standalone borrowed-slice to newly allocated `Vec<u8>` example compiled
as Rust, but failed the destination-validity `ptr::copy` precondition; its
mutation was skipped. The pinned Flux Vec refinement tracks length, not
capacity, and its Vec extern specification has no `with_capacity` contract
(verified `lib/flux-alloc/src/vec/mod.rs` Git blob
`2d1b69b4de5b27fe8129a1ccd2f37e2eae8bb72c`).
Four integration tests passed. The environment job failed at the existing
original-copy checker crash, before the later M1 frontier step. These results
do not prove VM identity, generic layout, initialization or M2. Full
digest-verified [evidence](evidence/run-48617820582/) is retained.
The next standalone case tests the same slice-to-slice source shape with a
generic `T: Copy`, keeping both borrowed slices at the same element length.
It adds no trusted contract and cannot establish the guest or Vec boundaries.

[Run 48621555483](https://github.com/sji005/wasmtime/actions/runs/48621555483)
compiled the generic slice-to-slice case as Rust, but stock Flux failed three
`ptr::copy` preconditions: source validity and alignment and destination
validity. No generic mutation ran. The byte-specific slice case again
checked and rejected the oversized-copy mutation; the Vec destination
remained open. Four integration tests passed; the environment job failed at
the original-copy checker crash. These are isolated diagnostics, not proofs
of the generic production copy or M2.
Full digest-verified [evidence](evidence/run-48621555483/) is retained.
The user approved a diagnostic-only trusted `Vec<u8>` allocation bridge. The
next standalone runner first checks an untrusted numeric carrier and a
missing-capacity mutation. Only after those pass does it test a byte-copy
consumer under the bridge, with a zero-capacity copy control. It separately
checks whether oversized `set_len` is rejected and whether the resulting
length can be established. The assumed same-allocation identity, lifetime,
provenance and initialization are not proved.

[Run 48632391892](https://github.com/sji005/wasmtime/actions/runs/48632391892)
checked the untrusted numeric carrier and rejected its missing-capacity
mutation. Under the approved trusted allocation bridge, the standalone
byte-copy consumer checked (one checked, one trusted, zero ignored, four
constraints), and the zero-capacity copy mutation was rejected. Crucially,
the checker **accepted** a Rust-compilable `set_len(usize::MAX)` mutation;
it also could not prove the actual resulting vector length. The mutation was
compiled and checked, not executed. This is a proof-coverage failure, not a
production vulnerability or a successful `set_len` proof. Four integration
tests passed; the environment job later failed at the original-copy checker
crash. Neither the bridge assumptions nor M2 are proved. Full digest-verified
[evidence](evidence/run-48632391892/) is retained.

## Guest range validator diagnostic

The next runner-only full Wiggle snapshot selects the original-text
`GuestMemory::validate_range` body and its existing annotation. It adds no
trusted specification. A positive must check exactly one body before an
empty-range mutation is attempted; a passing mutation gate would not prove
the selected VM extent, actual loads or M1.

[Run 48589185603](https://github.com/sji005/wasmtime/actions/runs/48589185603)
checked the original-text method and its existing success contract (one
checked, 101 excluded/trusted, zero ignored, seven constraints). Replacing
the range with an empty range compiled as Rust and was rejected at the
annotated length postcondition. Four integration tests passed; the environment
job failed at the existing M1 frontier. The contract does not relate the
`Ranges` variant to the selected VM extent; excluded callees, actual accesses
and M1 remain open. Full digest-verified
[evidence](evidence/run-48589185603/) is retained.

The next separate control removes the bounds-error branch to test whether
the same contract detects an unchecked out-of-bounds result for slice-backed
memory. It does not strengthen the `Ranges` contract.

[Run 48599692507](https://github.com/sji005/wasmtime/actions/runs/48599692507)
rechecked the original-text method (one checked, 101 excluded/trusted, zero
ignored, seven constraints). Both the empty-range and omitted bounds-error
mutations compiled as Rust and were rejected at the respective length and
slice-backed bound postconditions. Four integration tests passed. The
environment job failed at the existing M1 frontier. The bound is conditional
on `m.kind != 2`; it does not establish bounds for `GuestMemory::Ranges`
against its VM allocation, actual memory accesses or M1. Full digest-verified
[evidence](evidence/run-48599692507/) is retained.

## Checked stream remainder decrease

[Run 48546670596](https://github.com/sji005/wasmtime/actions/runs/48546670596)
checked the instrumented stream body and Boolean helper for
`rest.len() < bytes.len()` on each entered iteration (two checked, 5,184
excluded/trusted, zero ignored, two constraints). A zero-length split
compiled as Rust and was rejected at the helper. Four integration tests
passed. This numeric progress fact does not prove asynchronous completion,
stream effects or guest-memory confinement. M1 and M3 remain open.
Full digest-verified [evidence](evidence/run-48546670596/) is retained.
The next separate snapshot checks whether stock Flux relates the owned
`Vec::from(chunk)` length to the source chunk; if positive, a zero-length
copy mutation must be rejected. This does not assume or prove copy effects.

## Owned-copy length remains open

[Run 48549783606](https://github.com/sji005/wasmtime/actions/runs/48549783606)
compiled the instrumented stream snapshot as Rust. Flux failed E0999 at the
untrusted helper requiring `Vec::from(chunk).len() == chunk.len()`; the
zero-length-copy mutation was not attempted after the positive failed. This
is a verifier obligation, not a runtime finding. Four integration tests
passed; the environment job remains failed with M1 open. Full digest-verified
[evidence](evidence/run-48549783606/) is retained. No new Vec specification
or copy-effect assumption was introduced.

## Stream partition diagnostic

The next runner-only snapshot checks that the two `split_at` result lengths
partition the current input length. A duplicated-slice mutation must compile
and fail at the untrusted Boolean helper after a positive. This adds no trust
contract and does not establish contiguity, byte contents, ownership or M3.

[Run 48585770966](https://github.com/sji005/wasmtime/actions/runs/48585770966)
checked the instrumented split-length partition and helper (two checked,
5,184 excluded/trusted, zero ignored, four constraints). A duplicated-slice
mutation compiled as Rust and was rejected at the helper. Four integration
tests passed; the environment job failed at the existing M1 frontier.
This is not a proof of contiguity, copying, stream effects or M3.
Full digest-verified [evidence](evidence/run-48585770966/) is retained.

## Approved VM bridge diagnostic

The user approved designing and testing a diagnostic-only trusted bridge
for the selected unshared VM allocation and extent. The first experiment
introduces no bridge or trusted assumption: it tests whether stock Flux can
represent a pointer and its matching byte length together in a refined
carrier. A positive must check before a missing-capacity construction is
tried. This numeric experiment establishes no VM identity or Rust validity.

[Run 48555831492](https://github.com/sji005/wasmtime/actions/runs/48555831492)
checked the untrusted carrier construction (one checked, zero trusted, zero
ignored, zero constraints). Removing its capacity premise compiled as Rust
and failed E0999 at carrier construction. Four integration tests passed.
[Evidence](evidence/run-48555831492/) has the digest-verified artifacts.
The next separate snapshot tests the approved trusted bridge around the actual
store/instance/index lookup, with an oversized-constructor mutation. The
bridge assumes rather than proves allocation identity, extent, provenance,
initialization and lifetime; the transformed accessor is not the original
body and cannot close M1.

[Run 48558104945](https://github.com/sji005/wasmtime/actions/runs/48558104945)
checked the transformed accessor under the approved bridge and immutable
constructor contract (one checked, 4,326 excluded/trusted, zero ignored,
four constraints). Replacing the constructor length with `usize::MAX`
compiled as Rust and was rejected at the constructor precondition. Four
integration tests passed. This is conditional on the unverified bridge,
not a proof of the original accessor, allocator or M1. Full digest-verified
[evidence](evidence/run-48558104945/) is retained.
The next instrumented case checks the returned slice length against the
bridge-provided length, with a zero-length constructor mutation. It does
not establish equality with `MemoryRanges::len()` or prove the bridge.

[Run 48560349148](https://github.com/sji005/wasmtime/actions/runs/48560349148)
checked the instrumented equality between the slice and bridge lengths
under the trusted bridge and constructor (two checked, 4,326
excluded/trusted, zero ignored, five constraints). A zero-length
constructor mutation compiled as Rust and was rejected at the helper.
Four integration tests passed. This does not prove the bridge, the
original accessor or equality with `MemoryRanges::len()`. Full digest-verified
[evidence](evidence/run-48560349148/) is retained.
The next separate case selects the original `len` body and compares it
with the bridge length using an untrusted helper; any result remains
conditional on the bridge.

[Run 48562931433](https://github.com/sji005/wasmtime/actions/runs/48562931433)
compiled the bridge-versus-`MemoryRanges::len()` case as Rust, but Flux
failed E0999 at the equality helper with the original `len` body selected.
The wrong-length mutation was skipped. Four integration tests passed. This
is an open refinement relationship, not a runtime finding. The approved
bridge does not encode the relationship between its length and `len()`;
assuming that equality would introduce an additional trust boundary.
Full digest-verified [evidence](evidence/run-48562931433/) is retained.
The user approved a separate diagnostic-only assumption that the bridge
length equals the same receiver's `len()` result. The next snapshot tests
this assumption with one designated call and a wrong-comparison control.
The trusted signature cannot express the required relationship on arbitrary
inputs: it is restricted to that call and is not a generally valid contract.
Neither VM validity nor the equality is proved by that experiment.

[Run 48567634083](https://github.com/sji005/wasmtime/actions/runs/48567634083)
checked the selected-length comparison under that explicit assumption
(three checked, 4,325 excluded/trusted, zero ignored, five constraints);
a wrong-comparison mutation compiled and was rejected. Four integration
tests passed. The trusted signature is unsound for arbitrary supplied lengths
and is limited to the designated call, which passes the same receiver's
`len()` result. This checks only consumption of the assumption, not its
truth, original-body composition or M1. Full digest-verified
[evidence](evidence/run-48567634083/) is retained.
The next case combines the selected-length assumption with the constructor
and checks the resulting slice length using an untrusted assertion helper.
It remains a transformed, conditional diagnostic.

[Run 48570237439](https://github.com/sji005/wasmtime/actions/runs/48570237439)
checked the instrumented slice-to-selected-length comparison under the
trusted VM bridge, equality assumption and constructor (three checked,
4,325 excluded/trusted, zero ignored, six constraints). A zero-length
constructor mutation compiled and failed at the helper. Four integration
tests passed. The trusted equality signature remains invalid for arbitrary
inputs and is confined to the designated call. This is not a proof of
the assumptions, original accessor, or M1. Full digest-verified
[evidence](evidence/run-48570237439/) is retained.

## Checked stream output-slice bound

[Run 48544693414](https://github.com/sji005/wasmtime/actions/runs/48544693414)
checked the instrumented original stream body and Boolean helper for
`chunk.len() <= 4096` (two checked, 5,184 excluded/trusted, zero ignored,
two constraints). Removing the minimum compiled as Rust and was rejected at
the helper. Four integration tests passed. This does not establish guest
source bounds, Vec copying, stream effects, loop termination or M3.
Full digest-verified [evidence](evidence/run-48544693414/) is retained.
The next separate diagnostic checks strict decrease of the remaining slice
with a zero-progress mutation, without asserting overall asynchronous liveness.

## Independent positioned-write diagnostic

The runner isolates the original positioned-write adapter with an untrusted
annotation that a successful count cannot exceed the input slice length. It
adds no OS contract, checks ordinary Rust and exactly one Flux body, and
requires a Rust-compilable wrong-count rejection before claiming even that
local relation. OS read confinement, excluded callees and M2 remain open.

[Run 48544992998](https://github.com/sji005/wasmtime/actions/runs/48544992998)
compiled the annotated original-text adapter as Rust, but Flux failed E0999
at `file.write_at(data, pos)` because it could not prove the successful count
is at most `data.len()`. The wrong-count control was not attempted because
the positive failed. This is not a runtime finding. Four integration tests
passed. Full digest-verified [evidence](evidence/run-48544992998/) is retained.
An OS result-count and read-confinement contract remains a distinct,
not-yet-approved trusted boundary.

## Checked stream chunk-length bound

[Run 48543186529](https://github.com/sji005/wasmtime/actions/runs/48543186529)
checked both the instrumented stream body and its untrusted Boolean
precondition helper (two checked, 5,184 excluded/trusted, zero ignored,
two constraints). Removing `min(4096)` compiled as Rust and was rejected at
the helper call. The exact original split also passed its oversized mutation
control, and four integration tests passed. This is not a full stream or
guest-memory proof. Full digest-verified
[evidence](evidence/run-48543186529/) is retained.

The next separate instrumented case checks the resulting `chunk.len()` rather
than just the split index, with the same unbounded-split negative control.

## Independent stream-body diagnostic

While M1 remains open, the runner also isolates the exact original-text
`BlockingMode::write` body in a full WASI snapshot using the established
stock file selector. It requires ordinary Rust compilation and one checked
Flux body before attempting a Rust-compilable oversized `split_at` mutation.
Excluded callees, source bounds, stream effects, liveness and full M3 remain
open. This adds no trust specification or production-body change.

[Run 48540272328](https://github.com/sji005/wasmtime/actions/runs/48540272328)
checked the original-text stream body (one checked, 5,184 excluded/trusted,
zero ignored, one constraint) and rejected an oversized split mutation at
`split_at`. This establishes only the selected check under excluded callee
contracts, not full M3. Full digest-verified
[evidence](evidence/run-48540272328/) is retained. The next separately
labeled snapshot inserts an untrusted assertion that each chunk is at most
4096 bytes; if it checks, a mutation removing `min(4096)` must fail at that
assertion.

[Run 48541781374](https://github.com/sji005/wasmtime/actions/runs/48541781374)
checked both the instrumented `assert!` and its unbounded mutation; the
negative control failed, so it proves no 4096-byte bound. The original split
control still passed, as did four integration tests. Digest-verified
[evidence](evidence/run-48541781374/) is retained. The next instrumented
snapshot replaces `assert!` with a separately selected, untrusted helper
whose `bool[true]` argument makes the bound an explicit Flux precondition.
Both bodies must be checked, and removing `min(4096)` must fail at that call.

## Address contract does not close the pointer chain

[Run 48537144773](https://github.com/sji005/wasmtime/actions/runs/48537144773)
passed M0, the approved address-preservation controls and four integration
tests. With that contract loaded, the annotated `as_ptr` alone checked one
body with 4,325 excluded/trusted and zero ignored; its null-return control
was rejected. Selecting `as_non_null` too still failed the nonnull precondition
of `NonNull::new_unchecked`. The data accessor still lacked base, capacity,
size and nonwrapping premises. No pointer-chain, allocation, extent or M1
proof follows. The overall environment job failed while M1 remains open.
Full digest-verified [evidence](evidence/run-48537144773/) is retained.

## Two primitive nonnull relationships are missing

[Run 48533979076](https://github.com/sji005/wasmtime/actions/runs/48533979076)
compiled both standalone diagnostics as Rust. Flux rejected the untrusted
postcondition `value.get() > 0` for `NonZeroUsize` and independently rejected
the postcondition that `with_exposed_provenance_mut(addr)` has a nonzero
address when `addr > 0`. Both produced E0999; neither wrong-result mutation
ran because its positive did not pass. This does not show a runtime defect.
M0 and four integration tests passed; the environment job remains failed with
M1 open. Full digest-verified [evidence](evidence/run-48533979076/) is retained.

A possible next experiment is two narrowly scoped trusted primitive contracts:
`NonZeroUsize::get` returns a positive integer and exposed-provenance pointer
construction preserves its input address. Neither promises a valid allocation,
pointer capacity, live provenance, lifetime or VM identity. Both would need
explicit approval and controls before use; they would not solve the remaining
base/capacity/extent or generic-pointer obligations.

The user approved testing these two contracts. The new runner gate first
compiles them and checks standalone positive and wrong-result controls. It
does not yet load them into the original-text pointer or accessor diagnostics.
[Run 48535307753](https://github.com/sji005/wasmtime/actions/runs/48535307753)
stopped at the new gate: Flux's extern-spec parser expected `fn` rather than
`pub const fn` in the `NonZeroUsize` impl. No contract or control ran.
The retry removes those declaration modifiers without changing either
contract's meaning.
[Run 48536212367](https://github.com/sji005/wasmtime/actions/runs/48536212367)
then rejected the specialization: the underlying `NonZero<T>` implementation
is generic, and Flux requires the extern impl's generic parameters to match.
This did not test either contract. The next gate tests only the independent
address-preservation contract; it does not generalize positivity to signed
`NonZero<T>` or assume the `NonZeroUsize::get` result.
[Run 48536735945](https://github.com/sji005/wasmtime/actions/runs/48536735945)
passed the separate address-preservation gate, including exact-address and
nonnull positives and the zero-address wrong-result rejection. The next
snapshot loads this approved contract only after those controls and a source
hash check, and repeats the nonnull control and original pointer chain.

## VM pointer chain remains open

[Run 48532740892](https://github.com/sji005/wasmtime/actions/runs/48532740892)
checked the annotated original-text `VmPtr::as_ptr` alone (one checked,
4,325 excluded/trusted, zero ignored) and rejected a Rust-compilable null
return. This is conditional on its excluded `as_non_null` callee. Selecting
that callee as well failed E0999: Flux could not establish the nonnull
precondition of `NonNull::new_unchecked` after exposed-provenance pointer
reconstruction. The accessor plus `as_ptr`, still excluding `as_non_null`,
no longer reported the constructor's nonnull premise, but still could not
prove base, capacity, size or nonwrapping. It did not establish the pointer
chain, selected allocation or extent. Four integration tests passed.
[Evidence](evidence/run-48532740892/) includes digest-verified full artifacts.

The smallest next diagnostic isolates whether stock Flux preserves nonzero
values through `NonZeroUsize::get` and preserves a nonzero address through
`with_exposed_provenance_mut`. These are untrusted standalone functions, with
Rust-compilable wrong-result controls only after positive checks. They assume
no VM allocation extent or provenance and introduce no external spec.

## Original accessor still lacks constructor premises

[Run 48531363081](https://github.com/sji005/wasmtime/actions/runs/48531363081)
passed the constructor controls and compiled the original-text `data` snapshot
as Rust with the approved specification loaded. Flux then rejected the call
to `from_raw_parts`: nonnull, base, remaining capacity, isize size limit and
address nonwrapping could not be proved. The combined length witness was not
attempted. This is an open VM/provenance obligation, not a runtime finding.
Four independent integration tests passed. Full digest-verified artifacts are
in [evidence/run-48531363081](evidence/run-48531363081/).

The next runner-only annotation checks `VmPtr::as_ptr` for a nonnull result
and requires a null-return mutation to fail. It also checks the
`as_non_null`/`as_ptr` chain separately before comparing the accessor with the
annotated pointer method. Excluded helper bodies are not treated as verified.

## Borrowed-slice constructor control passes

[Run 48530546419](https://github.com/sji005/wasmtime/actions/runs/48530546419)
checked the borrowed-slice reconstruction under the approved external
constructor specification: one body, zero ignored and six constraints. A
Rust-compilable zero-length reconstruction was rejected at the expected
postcondition. All preceding constructor controls also passed. Four
independent integration tests passed; the M1 environment job remained failed.

This validates the specification on an actual borrowed u8 slice, not the
original VM-backed accessor or its allocation/identity obligations. The next
gated diagnostic applies it to the original-text accessor snapshot. Complete
digest-verified artifacts are in
[evidence/run-48530546419](evidence/run-48530546419/).

## Constructor controls pass within the Flux pointer model

[Run 48530026411](https://github.com/sji005/wasmtime/actions/runs/48530026411)
compiled the approved diagnostic-only external constructor contract. Its u8,
u16, ZST and empty positives checked; the wrong-length control and omitted
nonnull, alignment, base, capacity and size controls were rejected. A separate
reachability control rejected an unconditionally false postcondition under
the other premises, but accepted it when additionally assuming a wrapping
address. Thus the wrap violation is unreachable under those premises in this
Flux pointer model; this does not establish real allocation provenance.

The original-text fuel guard and its missing-guard control also passed.
Independent integration passed four tests. The environment job still failed
at the open M1 frontier. The constructor contract has not been loaded into the
original-body probes; a real-borrow test is pending. See the digest-verified
[evidence](evidence/run-48530026411/).

## Immutable constructor diagnostic: nonwrapping control open

[Run 48529095895](https://github.com/sji005/wasmtime/actions/runs/48529095895)
compiled the user-approved diagnostic-only constructor specification. The u8,
u16, zero-sized and empty positives checked one body each, and a wrong-length
return was rejected. Removing nonnull, alignment, base, capacity or size
premises caused constructor precondition failures. Removing the nonwrapping
premise nevertheless checked, so the control gate failed and the specification
has not been accepted for production-body probes.

The next diagnostic separately checks whether the remaining premises are
reachable and whether a wrapping address is expressible in Flux's pointer
model. A passing model implication cannot establish real allocation
provenance, initialized values or lifetime. The full digest-verified
environment artifact is in
[evidence/run-48529095895](evidence/run-48529095895/). M1 remains open.

## File-write alias and error ordering regressions

[Run 48526072112](https://github.com/sji005/wasmtime/actions/runs/48526072112),
source `d04f0444b0250d7c26c3e9de014dc057ce698b9d`, passed all four Linux
integration tests. Twelve additional cases cover invalid payloads, result
pointers aliasing the payload, and invalid result pointers after file output,
across direct and worker writes with and without append. Whole guest memory
and file contents are checked. The runner's formatting patch was empty.

The separate environment job failed in the previously recorded fuel-probe
root-directory PermissionDenied, before a fuel positive or mutation. This
run predates the merged correction and does not affect the later fuel evidence.
Digest-verified archives and selected logs are in
[evidence/run-48526072112](evidence/run-48526072112/). These concrete tests do
not prove M1 or the full guest-memory isolation theorem.

## Original-text fuel subtraction guard checked with a real arithmetic control

[Run 48525222008](https://github.com/sji005/wasmtime/actions/runs/48525222008),
source 9bdb89be734af73c4e75d925c7ca46918cdc0ff2, passed ordinary compilation
of the exact original consume_fuel method in the full WASI snapshot. The
corrected source/output paths isolated exactly one checked body, 5184
excluded/trusted bodies, zero ignored, and two solved constraints. Removing
the guard compiled as ordinary Rust and Flux rejected the unsigned subtraction
at fd_write_m1_fuel.rs:6 with E0999 arithmetic operation may overflow.

The environment job still failed: its control gate expected the literal word
underflow, while this pinned checker uses overflow for the subtraction. The
original report/logs are preserved unchanged. The continuation corrects only
the diagnostic match to accept over/underflow at the same subtraction. Rust
source, mutation and checker flags are unchanged; that classification-only
fix was not recompiled. The positive and genuine negative logs support the
local guard result, not a claim that the historical job succeeded.

Independent integration passed all four tests / 33 scenarios, with empty
formatting output. The later extent-frontier step was skipped after the gate
failure; run 48520900450 remains the recorded result for those gaps. No new
checker crash occurred in this attempt. No trusted specification or production
runtime body changed.

Scope: the existing guard prevents arithmetic failure in the subtraction.
This is an original-text snapshot/default-contract result, not a checked exact
fuel state transition, success/error equivalence, array charging composition,
guest-memory footprint or complete M1 theorem. Selected VM extent, exact
immutable constructor length, generic pointer sorts and generated accesses
remain open. The constructor proposal awaits the user's decision under the
plan's explicit specification/trust discussion rule.

Full digest-verified artifacts and logs:
[evidence/run-48525222008](evidence/run-48525222008/). SHA-256 environment
fc43277e2e478fc9529b6316bd2c2ecb2242fe4f4a29f25831668e0c1a72d74d;
integration 44fc3e415218c15b97af6e36fa9f88db13003d40d398351e1596f7626405aa74.

## Fuel path-normalization attempt: temporary-directory infrastructure failure

[Run 48523987333](https://github.com/sji005/wasmtime/actions/runs/48523987333),
source f0b9e8a6966a43d07dcb3aae25607f1a39732b63, passed ordinary compilation
with compiler working directory `/`. Flux then panicked creating a temporary
directory there: PermissionDenied at global_env.rs:80. This is an output-path
infrastructure failure before the selection experiment produced a result,
not a refinement rejection or recurrence of the bitflags type error. There
was no positive fuel summary or mutation. Integration passed four tests /
33 scenarios. Full digest-verified archives and logs are in
[evidence/run-48523987333](evidence/run-48523987333/).

The pinned flags source provides lean-dir, defaulting to `./`; global_env
creates a temporary directory there even with Lean checking off. The next
retry sets this existing output option to the absolute case artifact path.
The source context, body, glob, checker and strict verification settings stay
as in the last attempt. No permissions are changed. Ordinary compilation and
the exact-count/underflow control gates still apply. See M1_EXTENT.md.

SHA-256: environment
1c4ebe7aa67d6a241d055ab9191dfb9db4d79f6507a769f56a2b0e25b3ebd56b;
integration cc67b63c461a0c06e81006c042c83874b0c0b8097c335c9561d6fd74106bf4de.

## Full WASI fuel attempt stopped on unrelated macro selection

[Run 48522957315](https://github.com/sji005/wasmtime/actions/runs/48522957315),
source d507c9d2aaac91281749964688d21ed49cf86020, passed ordinary compilation
of the full WASI fuel snapshot. Stock Flux conservatively included foreign
bitflags definitions while applying the file glob, then emitted an unrelated
bounds diagnostic and crashed at filesystem.rs:130 OpenMode expansion:
`incompatible base types: InternalBitFlags - <OpenMode as PublicFlags>::Internal`
in refineck/type_env/place_ty.rs:917:47. The attempt stopped before a positive
fuel summary or missing-guard mutation. No fuel proof or unsafe finding is
claimed. Independent integration passed four tests / 33 scenarios; runner
formatting is empty after the archived patch was applied.

The exact case status in the original report is checker-crash. Its exception
handler overwrote the top-level status to infrastructure-or-control-failure;
that evidence is preserved verbatim and the handler is fixed separately.

The next supported-selection experiment changes only the selected compiler
process's working directory to `/`, preserving absolute source, dependency,
log and output paths. Its glob is relative to that directory. Registry real
paths can then normalize under the working directory instead of taking the
pinned selector's conservative outside-directory inclusion branch. Ordinary
compilation must pass first, and success still requires exactly one checked
body, zero ignored, then a real underflow rejection for the missing guard.
Cargo stays in the repository. No checker patch, ignored/trusted annotation,
new primitive specification or production edit is introduced.

Full digest-verified archives/logs:
[evidence/run-48522957315](evidence/run-48522957315/). SHA-256 environment
b25c64b51ab0ad12bf1377fa392509c6c062b558a8615cc08c982ed9aeb4407e;
integration aaef9b16548fcca5aa54ad55f1c8441ae07d1b50839510492bf4504a73db3b9e.

## Constructor and VM-forwarding gaps separated; 33 binding scenarios pass

[Run 48520900450](https://github.com/sji005/wasmtime/actions/runs/48520900450),
source 755f33ad12d7e7a3f721e69335d7cfb01063a91b, passed preservation, M0,
inherited specialized metadata arithmetic/controls and independent integration.
All four regression tests passed, covering 33 scenarios. The 14 new M1 cases
confirmed metadata/result alignment, zero-count behavior, first-nonempty
stopping, bad-descriptor/error ordering, fuel exhaustion and exact fuel.
The runner formatting patch is archived and applied in the continuation.

| Diagnostic | Observed result |
| --- | --- |
| Exact borrowed-slice identity | 1 checked, 0 trusted, 0 ignored; wrong-length Rust control rejected by Flux |
| Borrow-based immutable reconstruction, weak isize bound | 1 checked, 0 trusted, 0 ignored; 1 constraint; no negative control |
| Same reconstruction, exact input length | Ordinary Rust passed; E0999 at from_raw_parts result postcondition |
| Original-text VM lookup comparison, without slice construction | Ordinary Rust passed; E0999 at expected == definition.current_length() |
| Generic GuestPtr::add annotation | Mismatched sorts: associated Pointee::Pointer sort is not resolved to the arithmetic sort |

The reconstruction takes a real &[u8] and ties the output lifetime to it, so
the constructor diagnostic does not depend on manufacturing validity from a
numeric address. Its exact positive failed; no constructor mutation was run.
The separate VM snapshot selected len, internal_data_size, current_length
and an untrusted comparison caller. The failing group has no passing summary;
do not claim four accepted bodies. Neither experiment crashed the checker.

Thus adding only a constructor length specification could not establish the
matching stable VM extent. Conversely, VM forwarding alone cannot recover
the missing primitive result relation. Generic-pointer sort resolution is a
third, separate specification/checker obstacle, not an arithmetic rejection.
All production bodies and trusted boundaries remain unchanged. M1 is open.

Full digest-verified archives and selected sources/logs are retained in
[evidence/run-48520900450](evidence/run-48520900450/). SHA-256: environment
902a0969aa44f55462d80d70e1911ade6408d514026a8e816704cd942dcfc233;
integration 05eeee55011d279c17cdcfcce9d1eab47dd4cc60987360d22fe491ee66e02548.
The immutable primitive proposal is written in
[IMMUTABLE_SLICE_CONTRACT_REVIEW.md](IMMUTABLE_SLICE_CONTRACT_REVIEW.md);
it is unimplemented and would require the plan's boundary discussion.

The next independent M1 check isolates the exact original consume_fuel body
in a full WASI snapshot and tests its subtraction guard. It adds no production
annotation or trusted specification. A missing-guard mutation runs only after
the positive passes and must be Rust-compilable and rejected for underflow.

## Generic GuestPtr addition diagnostic: associated sort remains open

A file-isolated full Wiggle snapshot retains the exact `GuestPtr::add` body
and adds an untrusted, conditional success-value annotation. The diagnostic
checks the original arithmetic under the existing `GuestType` layout
relationship, without requiring `Ok` or modifying production code. Checked
count and excluded dependencies are recorded; wrong-base and wrong-stride
mutations run only after a positive.

Run 48519947627 compiled the snapshot as Rust, but Flux rejected the annotation
with E0999 `mismatched sorts`: `p.pointer` remained an abstract
`<T as Pointee>::Pointer::sort` rather than an integer. It did not check the
body; no mutations ran. A follow-up snapshot repeats the method's existing
`GuestType + Pointee<Pointer = u32>` bounds on its enclosing impl, leaving
the method text and body unchanged. This is a separate structural snapshot,
not a proof of the original impl arrangement.

[Run 48520697322](https://github.com/sji005/wasmtime/actions/runs/48520697322),
source `1f70873b35e8e62d07ac84139a547037215d8447`, compiled that follow-up
as Rust, but Flux reported the same mismatched-sort diagnostic at `p.pointer`.
Neither attempt produced a checked-body summary or ran mutations; the generic
success contract remains open. M0 and integration passed on both runs; the environment
jobs failed at the existing immutable extent witness. Both complete archives
and selected logs were independently digest-checked and retained in
[run-48519947627](evidence/run-48519947627/) and
[run-48520697322](evidence/run-48520697322/).

## Metadata arithmetic and Ciovec layout checks

[Run 48517863473](https://github.com/sji005/wasmtime/actions/runs/48517863473),
source `7206dd258b4e24e1c623d12b4478002325c41af9`, passed M0 and the
unchanged inherited specialized iovec arithmetic checks and controls. The
partial successful-offset contract checked three bodies and 15 constraints,
with zero trusted or ignored local bodies. Wrong-stride, wrong-field,
missing-bounds, wrong-base and partial wrong-stride mutations compiled as Rust
and were rejected by Flux. The stronger exact-success probe still failed E0999
at `and_then`; a successful value contract does not establish success.

Independent P1 integration passed, including three runtime tests and fresh
expansion. The generated Ciovec stride 8, alignment 4 and read offsets 0 and 4
matched the newly checked syntax anchors. This matches the specialized model's
layout but does not check the generic iterator, generated reader, typed loads,
or their composition. The environment job still failed at the same M1 extent
witness. No new specification or production body was changed.

Both artifact archives were independently digest-checked and retained in
[evidence/run-48517863473](evidence/run-48517863473/). M1 remains open.

## Immutable constructor diagnostic: exact length remains open

[Run 48515830430](https://github.com/sji005/wasmtime/actions/runs/48515830430),
source `b3ecca6b1de58075490233ce0fd20be270322c56`, passed source preservation
and M0. The isolated immutable constructor compiled as ordinary Rust, but
stock Flux reported E0999 at `std::slice::from_raw_parts(start, width)`:
`a postcondition cannot be proved`. The diagnostic supplied a bounded-pointer
premise and asks for a returned slice of exactly `width`; it did not derive
allocation validity, provenance or lifetime from Wasmtime. The wrong-width
mutation was not attempted because the positive failed. This is a separate
open primitive obligation, not a production-body proof or a runtime bug.

The file-isolated M1 witness again failed, so M1 remains open. The diagnostic
added no trusted specification. Independent integration passed all three
runtime tests, package checks and fresh ABI capture. The environment artifact
has SHA-256
`f5d8538797cd9dfb4b4be47f846b0c6ba77dced7cf483d2888303dfc1b1e35e8`;
the integration artifact has SHA-256
`e1881fd88458cabe088c63e1140b80c1c1db5da25d5238e8fdac8eb262c561bf`.
Both downloaded archives were independently digest-checked and retained in
[evidence/run-48515830430](evidence/run-48515830430/).

## Immutable isolation complete; exact extent comparison remains open

[Run 48513013948](https://github.com/sji005/wasmtime/actions/runs/48513013948),
source f87d6dc8468a04eaf1161fd3b955f8c1df56d5da, completed the corrected
verification-only bool[true] witness. Source preservation and M0 passed with
the unchanged pinned checker. The independent integration job passed all
package checks, three tests (19 scenarios) and fresh ABI capture; formatting
was empty. All four snapshot ordinary Rust compilations passed.

| Isolated check | Stock Flux result |
| --- | --- |
| len | 1 checked, 4325 excluded/trusted, 0 ignored, 0 constraints; default contract only |
| data | 1 checked, 4325 excluded/trusted, 0 ignored, 1 constraint; existing <= isize::MAX contract only |
| True-result witness | E0999: comparison postcondition cannot be proved |
| Combined len/data/witness | Same E0999 at the witness; no passing group summary |

The precise failure is fd_write_m1_witness.rs:10, `bytes.len() == expected`,
against its bool[true] postcondition at line 6. This establishes a normal
open refinement obligation, not a checker crash or demonstrated runtime bug.
The previous assert!-based witness did not enforce this obligation. No new
mutation was attempted because the corrected combined positive failed.

The accessor checks are limited snapshot results under existing dependency
contracts. len has no exact-extent contract, and data's isize bound does not
relate its returned length to len, selected VM identity or raw-constructor
capacity/provenance. Mutable methods remain present in the full snapshot and
excluded from these checks; their prior failures remain open. The failing
groups have no successful checked/trusted summary, so no count is inferred
from the absence of other errors.

The isolation request is complete using stock file globs, with no production
body edit, checker patch, new trusted specification or verifier relaxation.
M1 remains open. The next annotation-first step is to represent the same
selected memory extent through len's lookup and data's VM definition lookup,
then check both original accessor contracts and this explicit caller result.
Do not assume their equality or add an unchecked local bridge. Allocation
identity, the immutable raw constructor, metadata and result store retain
their separate obligations; any new primitive/trust remedy needs review.

Both full archives and selected logs are retained in
[evidence/run-48513013948](evidence/run-48513013948/). SHA-256 matches GitHub:
environment 44e0d758a8c12b186a2652558b04a63ab53dd2dba820383d63f5b6a22fb00b31;
integration 3af0d2313de77b5499b8e366b0b91d66620954c38a8f0ca4d5350ab8b141a5cf.

## File isolation worked; ordinary assert did not enforce the witness

[Run 48510681480](https://github.com/sji005/wasmtime/actions/runs/48510681480),
source 3fcc4c541549326545ed9ec864208e2bea29edcb, passed source preservation,
M0 and independent integration (three tests, 19 scenarios). All four positive
snapshot groups compiled as Rust and completed Flux. Exact counts were
1 checked/4325 excluded-trusted/0 ignored for each individual, and
3 checked/4323 excluded-trusted/0 ignored for the combined group. len and
witness solved zero constraints individually; data and combined solved one.
Mutable siblings remained present and were excluded by file selection.

The combined group also accepted the Rust-compilable assert!(false) control.
Therefore no equality or M1 proof is claimed: ordinary Rust assertions permit
panic, and the witness has no no-panic contract. The +1 raw-constructor length
control was rejected at the addition for potential usize overflow, not exact
extent, allocation provenance or slice capacity. No checker crash occurred.
The environment job correctly failed its control gate. Formatting was empty.

Both full archives and selected logs are retained in
[evidence/run-48510681480](evidence/run-48510681480/). Their SHA-256 values
match GitHub metadata: environment
579a4f250272af0a75cddb673f223110d346e457020384a0c2c993e8ef25db8e;
integration 771493fda34b14d49b78d1ce2c465992f6ee28de3f8c0b19c055e2f21d1d2e97.

The next run changes only the verification-only witness to return the
comparison under an explicit bool[true] contract. This creates a checked
postcondition using existing capabilities, without a trusted helper, checker
change, new primitive specification or production edit. Remote result pending.

## Immutable-only selection probe prepared

The user authorized isolating immutable MemoryRanges checks using existing
capabilities. The next Actions run uses stock file-glob selection on a labeled
full-crate structural snapshot: exact len/data method text is relocated into
included files, while all mutable methods remain present. Separate accessor,
caller and combined invocations require exact checked counts. No production
body, checker or trusted specification changes. See
[M1_IMMUTABLE.md](M1_IMMUTABLE.md) for selection rationale and acceptance gates.
The known Wiggle crash is not retried. Remote results are pending; no new
passing contract or milestone is claimed.

## Earlier December 10, 2026: isolated M1 runner staged

The M1 runner is updated to create runner-only immutable snapshots:
MemoryRanges removes mutable range siblings, while Wiggle removes
`as_slice_mut` and adds a diagnostic `slice_parts` accessor for testing.
No production body, Flux machinery, primitive specification or trust boundary
has changed. The next Actions run will determine whether these isolated
snapshots establish a positive gate. No M1 or fd_write proof is claimed.

The first staged run found an isolated-snapshot compile defect in
`Memory::data_range_mut`/`into_range_mut` removal. The snapshot boundary was
corrected so ordinary compilation can reach the intended immutable methods;
this infrastructure result is not an M1 proof.

The rerun then found an orphaned pair of snapshot doc comments after mutable
methods were removed. The runner now removes those comments in the diagnostic
snapshot; no original or production source changed.

The Wiggle snapshot then overremoved methods between `as_slice_mut` and
`validate_range`, causing ordinary compilation to lose alignment and `to_vec`
helpers. The isolation is now narrowed to remove only `as_slice_mut` and its
associated docs/attribute, while retaining the rest of the implementation.

The continuation run also exposed HIR owner-accounting ambiguity in the
MemoryRanges snapshot. The next runner build requires exactly one isolated
`len` and `data` owner plus the witness before it can count them as selected.

## December 10, 2026: isolated M1 run reached a normal refinement gate

[Run 48505669317](https://github.com/sji005/wasmtime/actions/runs/48505669317)
completed the MemoryRanges isolated snapshot and reached a Wiggle isolated
snapshot. Integration passed. M0 passed. The environment job did not pass
because M1 remains open.

| Check | Result |
| --- | --- |
| MemoryRanges snapshot ordinary Rust | Passed |
| MemoryRanges snapshot HIR discovery | Passed |
| MemoryRanges isolated snapshot stock Flux | Checked the witness locally; 1 checked, 4321 trusted, 0 ignored |
| MemoryRanges width mutation ordinary Rust | Passed |
| MemoryRanges width mutation stock Flux | Not rejected; mutation is not accepted as evidence |
| Wiggle snapshot ordinary Rust | Passed |
| Wiggle snapshot HIR discovery | Passed |
| Wiggle isolated snapshot stock Flux | Open E0999 at `memory.data()[range]` in `as_slice` |
| Associated-pointer crash | Resolved by the runner-only `slice_parts` snapshot |

The Wiggle diagnostic is now a normal refinement obligation, not a checker
crash: Flux cannot prove the slice indexing precondition for
`memory.data()[range]`. The snapshot does not establish exact payload length,
selected VM allocation identity or immutable constructor provenance.

No original production body, mutation, external specification or trust
assumption passed this run as a complete contract. M1 remains open.

## December 10: exact-owner selector run remained undercounted

[Run 48509738518](https://github.com/sji005/wasmtime/actions/runs/48509738518)
isolated and named the HIR owners `runtime::memory::{impl#13}::len` and
`runtime::memory::{impl#13}::data`, plus the witness. Ordinary Rust and HIR
discovery passed. The Wiggle snapshot passed ordinary Rust and HIR, then
reproduced E0999 at `memory.data()[range]`.

Stock Flux reported `1 checked; 4321 trusted; 0 ignored`, so only the witness
owner was counted despite exact HIR discovery finding three owners. This run
is not a passing MemoryRanges contract. It establishes no exact
data/len relationship and no payload/index proof.

Further owner-name iteration is no longer justified. The next valid M1 step
requires a checker-selection remedy or a separately approved snapshot/spec
boundary, not repeated name guessing.

## M1 reached original bodies; stopped at the associated-pointer checker crash

[Run 48493403221](https://github.com/sji005/wasmtime/actions/runs/48493403221),
source a2a08be3b15906703e882429abd73243d944dd14, completed the corrected
probe. The environment job failed at M1; the independent integration job
passed. Both M1 snapshots compiled as ordinary Rust and HIR discovery worked.
No positive M1 contract group passed and no mutation was attempted.

| Check | Result |
| --- | --- |
| Source preservation | Passed: 29 production inputs, 200 inherited verification files, 14 ledger edges, exactly two new Flux attributes |
| M0 controls and baseline identity | Passed with unchanged driver hash and the same solver binary accepted in M0 |
| Original Wasmtime group | Ordinary compilation passed; stock Flux reported open refinements in the selected mutable sibling into_range_mut |
| Original Wiggle group | Ordinary compilation passed; stock Flux crashed on the original immutable as_slice body |
| Binding integration | Successful job: package checks, existing fd_write regressions and fresh expansion completed |

All three binding tests passed again (19 scenarios). The runner's formatting
patch was empty and fresh ABI capture reported a clean working tree.

### Exact diagnostics and interpretation

The Wasmtime name selector explicitly included all six methods of the
MemoryRanges impl plus the untrusted extent witness. Flux emitted E0999 at
memory.rs:1783 for the pointer-add capacity precondition and at 1782 for the
mutable slice's exact returned length in into_range_mut. These are the
inherited mutable-helper obligations. No separate accepted result for
immutable data(), its isize::MAX bound or the same-receiver extent assertion
can be claimed from this failing group. In particular, absence of an emitted
diagnostic at a particular method is not a passing contract result.

The Wiggle selectors included as_slice, as_slice_mut (a prefix sibling) and
validate_range. The crash is located at the original immutable as_slice,
lib.rs:141-149, in Flux ghost_statements/fold_unfold.rs:567:26:

```text
implicit downcast of non-struct:
Alias (Projection, Pointee::Pointer, <[u8]>)
```

This reproduces the associated tuple-pointer representation limitation
observed in the frozen fd_read experiment. It is a checker failure, not a
refinement rejection or a demonstrated runtime defect. The attempt stopped
on that crash, preserving exact source snapshots, commands and logs. No
compiler patch, raw-dereference relaxation, new external specification,
trusted local body or production refactor was adopted.

The final environment archive matches GitHub's published SHA-256
2d55b7504394361368a57b6cb48ea9df2bd24b5e5f2994fb7d56d2da1da608b5.
Artifacts and selected logs are retained under
[evidence/run-48493403221](evidence/run-48493403221/).
The integration archive also matches published SHA-256
9a1fbe745639620b2100422ad18ca1ae54d146b447de88a851a34a9626a117cc.

M1 remains open, including metadata reads and the generated result store.
Before another production/body/machinery workaround, review the concrete
choices in [M1_REVIEW.md](M1_REVIEW.md). The two earlier launches below were
pre-Flux harness failures; they establish no production verification result.

## Second M1 launch: HIR-reference deduplication before Flux

[Run 48492436132](https://github.com/sji005/wasmtime/actions/runs/48492436132),
source 3c984ccf3c, passed the first snapshot's ordinary compilation. HIR
collection succeeded, but discovery counted repeated references to the same
caller definition as distinct owners and stopped with Missing unique
extent-witness HIR owner. Again no M1 Flux invocation occurred. The parser
now deduplicates DefPaths. HIR debug paths use impl numbers; stock Flux uses
user-facing def_path_str names, so selection now names MemoryRanges and the
unique caller explicitly, recording the complete small impl's method owners.
Wiggle uses the existing bare method-name selector form and records prefix
siblings. These are harness/coverage corrections, not checker modifications.

The second environment archive matches published SHA-256
561054530b7d99259fc7d767d2931f5936e431f3b2c7b3515d9cdaab06b361f1.
Both pre-Flux attempts remain infrastructure failures, not proof results.

## First M1 launch: caller documentation failure before Flux

[Run 48491924856](https://github.com/sji005/wasmtime/actions/runs/48491924856),
source e75e8257c6, passed preservation, M0 controls and unchanged primitive
specification compilation. The first M1 ordinary compilation then failed:
`error: missing documentation for a function` at the appended verification
caller, memory.rs:1794, due to the crate's existing deny(missing_docs) lint.
No M1 Flux invocation or mutation occurred. This is a harness error, not a
production proof failure. The snapshot caller's comments are changed to doc
comments; the lint, production bodies, contracts and verifier settings stay
unchanged. Infrastructure failures now also set the top-level report status.
The environment archive digest was verified against GitHub's published
SHA-256, 7c8dacecb7ce034607c6156a9a885af791cad6dc5f0cd62b9cf8d9fa3bd5e2a3.

## First M1 immutable-access experiment prepared

Two registered Flux attributes are added to unchanged production bodies:
MemoryRanges::data must return at most isize::MAX bytes, and as_slice must
preserve its slice-backed memory bound and variant-dependent Some behavior.
These are necessary preliminary contracts, not selected-Ranges extent or
exact payload-length contracts. No new primitive specifications are added.

The runner-only m1_probe.py compiles real full-crate snapshots, discovers
inherent-method DefPaths from rustc HIR, and checks the original bodies with
stock Flux. Stock name selection uses substring matching; selected prefix
siblings (data_range/data_range_mut and as_slice_mut) are explicitly recorded
in matched_hir_owners rather than silently omitted from coverage accounting.
No source-position selection or patched checker is used.

The Wasmtime snapshot appends one untrusted caller asserting that data().len()
equals len() on the same borrowed MemoryRanges. This is not an assumed
postcondition or a reimplementation of either method. It exposes the exact
extent-composition obligation without adding a trusted VM/provenance bridge.
The data probe disables std to avoid the inherited unrelated pagemap checker
crash; this is a diagnostic feature subset, not proof of the full P1 target.
The separate Wiggle check enables Wasmtime/std and includes validate_range.

Both cases require ordinary compilation first. A passing positive requires
a subsequent Rust-compilable width mutation to be rejected by refinement.
Open positive obligations skip mutations; crashes stop the attempt. Nonzero
workflow status remains visible and full diagnostics/snapshots are uploaded.
M0 controls repeat before M1, while the independent integration job repeats
the existing binding regressions. No M1 result is claimed until observed.

## First Actions run: M0 passed; production theorem remains open

[Run 48479901236](https://github.com/sji005/wasmtime/actions/runs/48479901236)
checked source `740b5631cbf28fa2e9fb0b1c13a7a72a29dbe4cd`. It started
December 9 at 9:29 PM Pacific and finished at 9:41 PM Pacific. Both jobs
succeeded: environment in 11m 53s, integration in 4m 17s (11m 57s total).
All compilation, tests, Flux checks and expansion occurred on Actions runners.

| Gate | Observed result | Meaning |
| --- | --- | --- |
| Source preservation | 29 production inputs, 200 inherited verification files, 14 coverage edges; zero new production attributes | Parent production and inherited verification files match frozen inputs |
| Unmodified checker | Three positive bodies checked, six constraints, zero trusted/ignored local bodies | Arithmetic, slice and pointer smoke controls work; no production fd_write body checked |
| Negative controls | All three ordinary Rust compilations succeeded; Flux rejected overflow/wrong result, out-of-bounds indexing and oversized pointer copy with E0999 diagnostics | Real refinement/bounds rejections, not unsupported syntax or infrastructure failures |
| Package compilation | Wiggle all-features and WASI no-default-features+p1 passed on Linux x86-64 | Original production bodies compile in the intended configuration |
| Binding regressions | Three Rust tests passed; 19 scenarios in total | Concrete metadata/payload/result, stdout/stderr, chunking, direct/worker and append behaviors match expectations |
| Fresh ABI expansion | P1 wrapper, Ciovec GuestType reader and both sync/async linker closures captured | Actual layout, selected-memory setup and result/error ordering inspected |

### Runtime and ABI observations

The stdio test covers seven scenarios for each of stdout/stderr: exact fit,
truncated metadata, invalid payload, invalid output pointer, result/payload
alias, result/metadata alias and all-empty ciovecs. Invalid metadata/payload
produces no stream output in these cases. An invalid final result pointer
traps after output has already been emitted. Successful alias cases emit the
original payload and then overwrite the result's four guest bytes. All-empty
input skips an invalid unused payload pointer and stores zero.

The chunk test writes 8193 bytes through stdout (4096 + 4096 + 1 according to
the inspected implementation) and preserves guest bytes except the result.
The file test covers direct and worker configurations, each with positioned
and append writes, checking both whole guest memory and file contents.
This does not force the append adapter's fallback syscall/error branches.

Fresh expansion confirms Ciovec stride 8, alignment 4 and two u32 field
reads at offsets 0/4. Both linker closures select the caller's export named
memory and construct GuestMemory::Ranges for unshared memory. The ABI awaits
fd_write, writes Size=u32 through arg3 only for Ok(e), and handles Err(e)
without that result store. These are source observations, supported by
concrete runtime cases, not universal contracts for the generated code.

### Toolchain and evidence

Flux driver SHA-256 remains the historical unmodified baseline:
`62b01678134af6140f98c3ee24ac407d42b3988cfc36e001936c64e4f3ec25f9`.
Rust is nightly-2026-10-22, commit `1a2c4797e`; Z3 is 5.3.3. The toolchain
cache missed and bootstrap took 11m 13s. The same locked Fixpoint source
revision was rebuilt with GHC 9.10.1; its new executable SHA-256 is
`bd4074c53e31972513a9fd6eb1caabf9d692e761a73a50c8f8c37b0ab610cd49`.
It differs from the prior run's executable; the receipt identifies this build
separately, and the controls passed. No historical binary-equivalence or
fully reproducible build claim follows from the same source/lock.

Both downloaded archives match GitHub's published SHA-256 digests:

- Environment: `ca703192da092b31065684133da57fed69eb66ff2382a16bac8728e80b2c0bef`.
- Integration: `442fe38403ceefd978340ff95eff647bf4ecd5829322fd81e95bae8bc4ccdede`.

Full archives, API job/artifact metadata, selected exact logs and generated
snippets are retained in [evidence/run-48479901236](evidence/run-48479901236/).

### Limits and next work

M0 is complete for this run. M1-M4 remain open; M5 remains excluded. The
Flux report explicitly records an empty checked_production_bodies list. No
new proof of fd_write, range validation, immutable slices, typed accesses,
OS adapter forwarding or async composition was attempted by this workflow.
No memory-isolation bug or proof failure was found in the tested inputs.

Runtime cases use the synchronous linker; async linker code was captured but
not independently executed. Fuel failures, invalid descriptors, misalignment,
arithmetic overflow, partial/erroring OS/stream writes, cancellation, append
fallbacks and other configurations need their own tests/proof coverage.

Ordinary builds emit inherited unexpected-cfg(flux) warnings. The runner
formatted the regression source before compiling and retained a nonempty
rustfmt.patch. The generated capture correctly reports that test-only dirty
file; production remains unchanged. The formatting patch is archived for
later application, not silently applied during this analysis.

Next, annotate/check the unchanged selected-memory forwarding and immutable
payload access path with stock Flux, while tracking metadata and the generated
four-byte result store. Carry forward actual base/extent identity rather than
assuming bounds at a local wrapper. Apply the existing discussion rule before
new primitive specs, trust bridges, checker changes or production refactors.

## December 9, 2026: initial runner checkpoint prepared

Branch `flux/fd-write-memory-isolation` starts at fd_read checkpoint
`25eeac815c`. The fd_read experiment and its evidence are retained unchanged.
No new production body, attribute, primitive specification, checker patch,
proof flag or trust-boundary expansion is introduced by this checkpoint.

Prepared: source/coverage manifests, annotation registry, preservation guard,
fresh fd_write ABI capture, original-binding boundary regressions, and a
dedicated two-job Actions workflow. See [PLAN.md](PLAN.md) for milestones.

| Milestone | Status |
| --- | --- |
| M0: source freeze and runner controls | Prepared; remote result pending |
| M1: selected memory, metadata and output store | Open |
| M2: direct immutable file input and append | Open |
| M3: owned worker and stdout/stderr chunking | Open |
| M4: full ABI/error/alias composition | Open |
| M5: shared memory, Windows, 32-bit hosts | Excluded initially |

Local compilation, tests and solvers have not been run. The first remote
checkpoint must report each environment, compilation, runtime and expansion
result separately. Inherited fd_read results do not establish fd_write safety.

The known fd_read gaps include selected VM base/extent forwarding, pointer
reconstruction, raw-slice length, generic GuestPtr representation, exact Option
success and async composition. These remain visible; no workaround is adopted.
