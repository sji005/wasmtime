# Isolated tuple checker candidate

The user authorized this isolated checker experiment on December 9, 2026,
with verification restrictions preserved. It is not an accepted production
proof or a replacement for the pinned baseline.

The triggering diagnostics are L10 and L11 in COMPONENTS.md: the exact
GuestPtr helper signature cannot project the associated tuple index, and
the associated-refinement attempt finds a unit sort instead of an integer
pair. The previous production bounds/result proof remains unchanged.

## Candidate components

| Component | Required change | Reason / control |
| --- | --- | --- |
| Sort computation, flux-middle/sort_of.rs | Map Rust and refined tuples to the tuple of their component value sorts | A whole tuple index must have the same logical shape as its fields |
| Type representation and construction, flux-middle/rty/mod.rs | Inspect value sorts through wrappers; derive a constructed tuple's index from known component indices | Preserve types/predicates and avoid a new existential wrapper in the place environment after field writes |
| Canonicalization and inference, flux-middle/rty/canonicalize.rs and flux-infer/infer.rs | Relate an unpacked tuple index to its unpacked component indices | Tuple value correspondence, not an arbitrary identity axiom |
| Place updates and folding, flux-refineck/type_env/place_ty.rs | Reconstruct the aggregate index when fields change or are folded | Prevent stale indices after a field write; include write and swap mutations |
| Type projection fallback, flux-infer/projections.rs | Apply the existing fail-closed projection patch | Unresolved projections report a limitation rather than erase value refinements |
| Isolated build and metadata | Build from the pinned revision plus tuple-index.patch; rebuild unchanged standard-spec source | Keep driver and metadata coherent; require baseline sysroot hashes before/after to match |
| Candidate gate | Run strict M0, then construction, projection, branch, nesting and field-write controls | Rust failures, sort failures, crashes and timeouts never count as semantic mutation rejections |

Generic associated-sort instantiation is a separate component. The extended
candidate stores dependent sort templates as additional logical datatype
parameters and instantiates them with the actual Rust type arguments, before
normalizing sort shape. This changes Flux metadata, so the isolated rebuild
is mandatory. Sort shape alone cannot distinguish u8 and [u8], although
their Pointee::Pointer associated types differ.

Run 48480547959 compiled the first candidate driver, passed baseline M0,
and confirmed the baseline sysroot was unchanged. Its standard-spec build
stopped at unresolved Index::Output and SliceIndex::Output sorts. The next
candidate keeps rustc normalization confined to logical sort computation,
as the existing SortNormalizer already does. Its value-type normalization
still uses refined candidates and fails closed when none exist. No returned
Rust-normalized type is used to discharge a value refinement.

Run 48481068663 built the candidate driver and metadata and passed both
baseline and candidate strict M0. The tuple suite stopped at ambiguous
nested projection syntax, corrected from p.0.1 to (p.0).1 in its annotation.
Run 48481327232 reached field writes and caught a checker crash on the second
assignment of a swap. Rebuilding a tuple through the default existential
constructor had left a wrapper where the place environment expects an
indexed type. The next candidate directly derives a tuple index from known
component indices, preserving that invariant and avoiding stale values.
Neither failure is counted as a semantic rejection or a production proof.

## Unchanged restrictions and acceptance

Keep strict overflow, raw dereference prohibition, standard external specs,
and the existing 30-second solver timeout. Do not add trusted local tuple
bodies, tuple identity axioms, weaker contracts, runtime representation
changes or a solver patch. The baseline workflow and sysroot remain separate.

The first gate is whole-tuple identity with all six bodies checked and seven
Rust-valid semantic mutations rejected. Production acceptance also requires
the associated GuestPtr identity probes, exact original helper and accessor
count contracts, M0, and existing constructor/VM/accessor controls. Passing
concrete tuple tests alone does not close L10/L11.

Run 48481615888 passed that first gate and the associated GuestPtr gate:
six tuple bodies / seven constraints and five GuestPtr bodies / two constraints,
zero trusted or ignored local bodies, eleven Rust-valid mutation rejections.
Strict M0 passed for baseline and candidate. Baseline sysroot hashes matched.
The checker is still an isolated candidate. check_tuple_accessor.py next
changes exactly two Flux attributes in a copy of production Wiggle source,
records and reverses those edits to assert that runtime source is identical,
and checks the slice-backed accessor plus wrong helper/result mutations.
It does not change accepted production annotations or imply a Wasmtime proof.

## Passed slice-backed annotation experiment

[Run 48482478668](https://github.com/sji005/wasmtime/actions/runs/48482478668)
passed the candidate build, rebuilt metadata, both strict M0 gates, eleven
standalone mutation controls, and the production annotation-copy experiment.
The copy changes exactly these specifications:

- slice_parts returns (offset, count) equal to the input GuestPtr's two components.
- On Ok(Some(slice)), as_slice_mut returns a slice of exactly the requested
  count, bounded by the memory extent. On Ok, Some occurs exactly for unshared
  memory in this slice-backed configuration.

The three selected copied bodies checked with 14 constraints, 100 other
bodies excluded/trusted and zero ignored. The helper was checked, not trusted.
Both a swapped helper and an always-zero-length result compiled as Rust and
were rejected with refinement errors. The baseline sysroot hashes matched.
The complete artifact and selected logs/commands are retained under
evidence/run-48482478668; artifact SHA-256:
`51cd288b4ff130464dde0e77ab1bb516cfb263840aae0c4d3e2fb4964614c804`.

TUPLE_EXACT_COUNT_ANNOTATIONS.patch records these two annotation changes for
review (SHA-256 3bcf1899c5386d461ca8d6105f1686d99dbaa9bc8840daf9965195be0c55a53a);
it is not applied to production. All runtime files and accepted
production annotations remain unchanged by this experiment. Wasmtime-enabled
exact-count integration, the existing VM/constructor/accessor controls under
the candidate, and the complete fd_read theorem remain open. No weakening
of overflow, raw-dereference, solver-timeout or trust restrictions was needed.
