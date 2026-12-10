# Isolated immutable MemoryRanges diagnostic

This runner probe is a labeled structural snapshot, not a production refactor
or proof of the original source arrangement. M1 stays open until the missing
selected-allocation, metadata and result-store obligations are checked.

## Supported selection and snapshot scope

The pinned Flux [IncludePattern parser](https://github.com/flux-rs/flux/blob/b68c177c5ace7cb3644fdeea140dc5d18669c6cc/crates/flux-config/src/lib.rs)
supports file globs, definition substrings and source positions. It provides
no exclusion filter. Its [selection implementation](https://github.com/flux-rs/flux/blob/b68c177c5ace7cb3644fdeea140dc5d18669c6cc/crates/flux-middle/src/global_env.rs)
uses substring matching for names; source positions perform the unguarded HIR
lookup implicated in the inherited synthetic-lifetime crash. Neither a checker
patch nor a trust/ignore annotation is needed for the file-glob alternative.

`m1_immutable_probe.py` copies the full Wasmtime crate on the runner. It moves
the exact method text (docs, attributes, signatures and bodies) for `len` and
`data` into two separate `include!` files, each containing an inherent impl
with the same lifetime and self type. The original impl retains its other
four methods unchanged. A third included file contains the existing untrusted
same-receiver comparison `data().len() == len()`, returned as a boolean with
a checked `bool[true]` result contract. No method is deleted from the
crate; production sources remain unchanged. The report hashes original and
snapshot sources and each relocated method, and checks every other copied
file against its production input.

Stock `-Finclude=glob:<relative-file>` selects these included files. It avoids
the ambiguous name prefix and the position lookup. Ordinary compilation runs
before every Flux attempt, with distinct compiler cfgs to prevent cached Rust
results from substituting for Flux results. No HIR dump is needed.

## Checks and interpretation

| Group | Expected checked bodies | Interpretation |
| --- | --- | --- |
| len | len | Body under its existing default contract; no exact VM extent relationship is specified |
| data | data | Existing `<= isize::MAX` return obligation only |
| witness | untrusted caller | Conditional diagnostic; accessor bodies are excluded in this invocation |
| combined | len, data, untrusted caller | Checks all three bodies together under existing contracts; still depends on VM and primitive boundaries |

A successful invocation must report exactly the expected checked count and
zero ignored bodies. Flux's trusted count includes excluded local bodies;
record it as an exclusion/trust boundary, never as verified coverage. The
mutable helpers remain unchecked and their previously observed failures stay
open. Additional conservatively selected macro bodies would make the expected
count fail rather than silently expanding the claim. A failed invocation with
no summary cannot establish a passing body count from missing diagnostics.

Only after the combined positive passes, compile and check three temporary
controls: return `false`, return the opposite inequality, and increase the
raw constructor length by one. Require ordinary Rust acceptance and genuine Flux
refinement rejection; unsupported constructs, crashes and timeouts do not
count. These controls do not establish allocation identity or exact extent.
Unsafe mutants are never executed. Stop on any checker crash.

Use the unchanged pinned checker, inherited primitive specs, strict overflow
and raw-dereference restriction. The no-std diagnostic feature subset remains
`runtime,component-model,async`; full P1/std is not covered by this proof probe.
The independent integration job retains the original P1 package and binding
tests. Do not rerun Wiggle's known crash as part of this isolation experiment.

Results, commands and complete snapshots are uploaded under
`artifacts/fd-write/m1-immutable`. Record observed results in STATUS.md and
archive digest-verified evidence before making any stronger claim.

## First isolation result and corrected witness

Run 48510681480 established the exact selection counts: one body for each
individual check, three in the combined group, zero ignored. The combined
group solved one constraint and excluded/trusted 4323 bodies. Both mutable
helpers remain present in the crate and excluded. Ordinary Rust passed.

The first witness used ordinary Rust `assert!`. Flux also accepted its
`assert!(false)` control, so that equality was never accepted as proof.
The stock checker permits panicking calls unless panic freedom is required;
its [call checking](https://github.com/flux-rs/flux/blob/b68c177c5ace7cb3644fdeea140dc5d18669c6cc/crates/flux-refineck/src/checker.rs)
conditions panic checks on the caller's no-panic contract. Stock
[flux_rs::assert](https://github.com/flux-rs/flux/blob/b68c177c5ace7cb3644fdeea140dc5d18669c6cc/lib/flux-rs/src/lib.rs)
instead enforces a true boolean input. The continuation uses the equivalent
explicit checked true-result obligation on the untrusted witness itself,
without loading another crate or introducing a trusted assertion helper.

The +1 constructor-width control was rejected only for potential arithmetic
overflow; this is not an exact-extent or provenance result. The first run's
failed control gate is retained in evidence/run-48510681480. The corrected
witness must pass before any new comparison mutation is attempted.

## Corrected witness result

Run 48513013948 completed ordinary compilation for all four groups. len and
data each checked exactly one body with zero ignored (zero and one constraint
respectively). Both the standalone caller and combined group emitted E0999
at the comparison: the explicit true-result postcondition cannot be proved.
Neither failing group produced a passing summary, and mutations were skipped.
No checker crash occurred. M0 and independent P1 integration passed.

The isolation is complete; the exact-extent relationship is still open. The
next annotation-first investigation must connect both getters to the same
selected VM extent without assuming the relationship at an unchecked helper.
The existing <= isize::MAX bound does not establish this or constructor safety.
Digest-verified full archives and logs are in evidence/run-48513013948.

## Immutable constructor diagnostic

The workflow also checks `immutable_constructor.rs` before the snapshot probe.
This standalone, untrusted function asks whether the existing primitive
specifications establish the exact length returned by the immutable
`slice::from_raw_parts`, assuming a bounded pointer and the documented Rust
validity and lifetime conditions. It does not derive those assumptions from
Wasmtime. Ordinary Rust compilation precedes Flux, and a passing positive must
check exactly one body and reject a Rust-compilable wrong-width mutation.
If the positive postcondition fails, mutations are not run; an unrelated
diagnostic, unsupported construct or crash is an infrastructure failure.

This diagnostic adds no primitive specification and cannot establish
allocation identity, pointer provenance, stable VM lookup, or M1. Its result
will be recorded separately from the unchanged `MemoryRanges::data` body.

Run 48515830430 compiled the positive probe as ordinary Rust, but Flux failed
at `std::slice::from_raw_parts(start, width)` with E0999, `a postcondition
cannot be proved`. No mutation was run. The bounded-pointer premise and
documented safety obligations were inputs to this isolated probe, not facts
derived from the selected VM memory. An immutable constructor specification
would be a new trusted boundary and requires discussion before implementation;
it would not by itself establish the selected extent or getter equality.
