#[cfg(flux)]
extern crate flux_core;

/// # Safety
/// Caller supplies a live allocation containing width initialized, valid u16
/// values, shared for 'a without mutation except through permitted UnsafeCell.
/// Numeric premises do not establish these permissions. Diagnostic only.
#[cfg_attr(flux, flux::sig(fn(start: *const[@p] u16, width: usize) -> &[u16][width]
    requires p.addr > 0 && p.base <= p.addr && p.size >= 0 && p.addr % 2 == 0 && width * 2 <= p.size && width * 2 <= isize::MAX && p.addr + width * 2 <= usize::MAX && width == 0))]
pub unsafe fn rebuild<'a>(start: *const u16, width: usize) -> &'a [u16] {
    unsafe { core::slice::from_raw_parts(start, width) }
}
