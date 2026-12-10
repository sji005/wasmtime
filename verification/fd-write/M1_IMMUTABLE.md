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
same-receiver assertion `data().len() == len()`. No method is deleted from the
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

Only after the combined positive passes, compile and check two temporary
controls: replace the equality witness with the opposite inequality assertion,
and increase the raw constructor length by one. Require ordinary Rust acceptance and genuine Flux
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
