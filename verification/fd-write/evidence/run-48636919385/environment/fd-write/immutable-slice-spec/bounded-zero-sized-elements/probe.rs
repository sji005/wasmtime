#[cfg(flux)]
extern crate flux_core;

/// # Safety
/// Caller supplies a live allocation containing width initialized, valid ()
/// values, shared for 'a without mutation except through permitted UnsafeCell.
/// Numeric premises do not establish these permissions. Diagnostic only.
#[cfg_attr(flux, flux::sig(fn(start: *const[@p] (), width: usize) -> &[()][width]
    requires p.addr > 0 && p.base <= p.addr && p.size >= 0 && p.addr % 1 == 0 && width * 0 <= p.size && width * 0 <= isize::MAX && p.addr + width * 0 <= usize::MAX))]
pub unsafe fn rebuild<'a>(start: *const (), width: usize) -> &'a [()] {
    unsafe { core::slice::from_raw_parts(start, width) }
}
