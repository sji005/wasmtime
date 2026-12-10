//! Diagnostic-only trusted specification for Rust's immutable slice constructor.
//!
//! Numeric refinements do not establish allocation provenance, initialization,
//! lifetime, or the absence of mutation. Those remain Rust safety obligations.

#[flux_rs::extern_spec(core::slice)]
#[flux::sig(fn(data: *const[@p] T, len: usize) -> &[T][len]
    requires p.addr > 0
        && p.addr % T::align_of() == 0
        && p.base <= p.addr
        && len * T::size_of() <= p.size
        && len * T::size_of() <= isize::MAX
        && p.addr + len * T::size_of() <= usize::MAX)]
unsafe fn from_raw_parts<'a, T>(data: *const T, len: usize) -> &'a [T];
