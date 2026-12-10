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
| Type representation, flux-middle/rty/mod.rs | Inspect component value sorts through existential and predicate wrappers | Preserve the actual types and predicates; compute only the index sort |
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
