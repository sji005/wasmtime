# Named storage for guest slice pointers

The actual Wiggle iterator check failed at `GuestPtr<[T]>::as_ptr` with
`E0999: no field 0 on sort <T as Pointee>::Pointer::sort`. The associated
pointer type is `(u32, u32)` for arrays and strings, but the pinned Flux
representation cannot expose its components through that projection. The
diagnostic is preserved in `evidence/local-selector-associated-tuple/`.
Flux source, executables, proof flags and trusted observations are unchanged.

The production refactor keeps `Pointee::Pointer` as `u32` or `(u32, u32)`.
`GuestPtr::new`, `offset`, casts, pointer arithmetic, iteration, debug output
and the existing one-parameter type spelling retain their values. A defaulted
storage parameter lets the physical field have a concrete refinement sort.
Scalar storage remains `u32`; slice/string storage becomes a named pair of
`u32` fields with C layout. The transparent pointer wrapper and zero-sized,
invariant, non-owning marker preserve scalar size 4, slice/string size 8,
alignment and the existing auto traits, including non-Send pointee types.
No guest address, count, overflow check or error ordering changes.

The sealed conversion implementations explicitly copy tuple component 0 to
offset and component 1 to length, and reconstruct the same tuple on return.
Their concrete contracts express both components and require body checking.
Generic tuple refinements remain unable to describe those components: the
generic conversion relation carries no tuple-component fact. No component
identity may be inferred from it. `from_parts(offset, len)` exposes an exact
named contract without passing through the unsupported whole-tuple sort.
The scalar generic conversion relation retains exact integer identity.

The isolated design checks succeeded with zero trusted/ignored bodies and
rejected five ordinary-Rust-valid semantic mutations: swapped storage,
swapped restoration, wrong array length, changed base, and swapped named
fields. This is design evidence, not a production proof. The production
methods must be checked independently in their actual crate configuration.

That independent production component check now passes: exact timing identities
show 18 selected bodies and zero ignored bodies. Seven ordinary-Rust-valid
mutations are refinement-rejected, covering both tuple conversions, scalar
identity, array construction/base, element base and length. This is the current
production pointer component result, separate from the isolated experiment.
The original selector still needs imported sealed-trait metadata and its own
contracts/controls. Defaulted storage projections required explicitly spelling
equivalent storage arguments in the implementations, arithmetic and iterator
return types; diagnostics are retained under `evidence/local-pointer-*`.

The ordinary-Rust comparison extracts the old and current production pointer
bodies and exercises both with the same generic API, values, casts, formatting,
layout, auto-trait and iterator-overflow checks. Both passed 324 offset/length
pairs and 144 iterator cases. Its GuestType/error stubs are explicit. The real
Wiggle crate's memory regression suite is also required; neither test establishes
the full `fd_read` theorem. Source scope and the exact runtime patch are
registered in `runtime_changes.json` and `annotations.json`.
