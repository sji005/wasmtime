//! Reviewed primitive contract, isolated from inherited fd_read specifications.
//!
//! Rust 1a2c4797ef2570bd76ca5dee34449169bc7dc457,
//! library/core/src/slice/raw.rs, blob 80b2176933dab215bef525076ceb9089c04389cb.
//! The implementation constructs the descriptor with exactly `len` elements.
//!
//! TRUST: This is a contract for the standard-library primitive, not a checked
//! implementation. The caller must additionally supply a single live allocation
//! containing `len` initialized, valid T values and permission to share them for
//! 'a, with no mutation except through UnsafeCell as permitted by Rust. Those
//! provenance, initialization, lifetime and aliasing premises are T-RUST/T-LINMEM
//! obligations, not consequences of numerical pointer refinements. In particular,
//! this specification must never turn an arbitrary numeric address into permission.
//! Non-nullness and alignment apply even to empty slices and zero-sized T.

#[flux_rs::extern_spec(core::slice)]
#[flux_rs::sig(fn(data: *const[@p] T, len: usize) -> &[T][len]
    requires p.addr > 0 && p.base <= p.addr && p.size >= 0 &&
             p.addr % T::align_of() == 0 &&
             len * T::size_of() <= p.size &&
             len * T::size_of() <= isize::MAX &&
             p.addr + len * T::size_of() <= usize::MAX)]
unsafe fn from_raw_parts<'a, T>(data: *const T, len: usize) -> &'a [T];
