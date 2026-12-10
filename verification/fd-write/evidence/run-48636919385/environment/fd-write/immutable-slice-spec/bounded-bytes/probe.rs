#[cfg(flux)]
extern crate flux_core;

/// # Safety
/// Caller supplies a live allocation containing width initialized, valid u8
/// values, shared for 'a without mutation except through permitted UnsafeCell.
/// Numeric premises do not establish these permissions. Diagnostic only.
#[cfg_attr(flux, flux::sig(fn(start: *const[@p] u8, width: usize) -> &[u8][width]
    requires p.addr > 0 && p.base <= p.addr && p.size >= 0 && p.addr % 1 == 0 && width * 1 <= p.size && width * 1 <= isize::MAX && p.addr + width * 1 <= usize::MAX))]
pub unsafe fn rebuild<'a>(start: *const u8, width: usize) -> &'a [u8] {
    unsafe { core::slice::from_raw_parts(start, width) }
}
