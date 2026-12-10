#[cfg(flux)]
extern crate flux_core;

/// # Safety
/// Caller supplies a live allocation containing width initialized, valid T
/// values, shared for 'a without mutation except through permitted UnsafeCell.
/// Numeric premises do not establish these permissions. Diagnostic only.
#[cfg_attr(flux, flux::sig(fn(start: *const[@p] T, width: usize) -> &[T][width]
    requires p.addr > 0 && p.base <= p.addr && p.size >= 0 && p.addr % T::align_of() == 0 && width * T::size_of() <= p.size && width * T::size_of() <= isize::MAX && p.addr + width * T::size_of() <= usize::MAX))]
pub unsafe fn rebuild<'a, T>(start: *const T, width: usize) -> &'a [T] {
    unsafe { core::slice::from_raw_parts(start, width) }
}
