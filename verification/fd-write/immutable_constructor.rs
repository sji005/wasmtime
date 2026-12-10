//! Diagnostic only: a bounded pointer is assumed, not obtained from Wasmtime.

#[cfg(flux)]
extern crate flux_core;

/// # Safety
/// `start` must be valid and aligned for `width` initialized bytes in one
/// live allocation, with no mutation for the returned lifetime.
#[cfg_attr(flux, flux::sig(fn(start: *mut[@p] u8, width: usize) -> &[u8][width] requires 0 < p.addr && p.base <= p.addr && width <= p.size && width <= isize::MAX))]
pub unsafe fn immutable_constructor<'a>(start: *mut u8, width: usize) -> &'a [u8] {
    // SAFETY: the caller supplies the initialized, shared region.
    unsafe { std::slice::from_raw_parts(start, width) }
}
