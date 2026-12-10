//! Primitive-contract probes, not a production MemoryRanges proof.
//! Unsafe callers supply one live allocation, initialized elements and
//! exclusive access for the returned lifetime. Mutations are never executed.

#[cfg(flux)]
extern crate flux_core;

/// # Safety
/// The pointer must satisfy Rust's from_raw_parts_mut contract for len bytes.
#[cfg_attr(flux, flux::sig(fn(ptr: *mut[@p] u8, len: usize) -> &mut [u8][len]
    requires p.addr > 0 && p.base <= p.addr && len <= p.size && len <= isize::MAX))]
pub unsafe fn byte_slice<'a>(ptr: *mut u8, len: usize) -> &'a mut [u8] {
    unsafe { std::slice::from_raw_parts_mut(ptr, len) }
}

/// # Safety
/// As above, with len initialized u32 values and alignment four.
#[cfg_attr(flux, flux::sig(fn(ptr: *mut[@p] u32, len: usize) -> &mut [u32][len]
    requires p.addr > 0 && p.base <= p.addr && p.addr % 4 == 0 &&
             len * 4 <= p.size && len * 4 <= isize::MAX))]
pub unsafe fn word_slice<'a>(ptr: *mut u32, len: usize) -> &'a mut [u32] {
    unsafe { std::slice::from_raw_parts_mut(ptr, len) }
}

/// # Safety
/// Non-null aligned zero-sized elements still obey the reference lifetime rules.
#[cfg_attr(flux, flux::sig(fn(ptr: *mut[@p] (), len: usize) -> &mut [()][len]
    requires p.addr > 0 && p.base <= p.addr && p.size >= 0))]
pub unsafe fn zero_sized_slice<'a>(ptr: *mut (), len: usize) -> &'a mut [()] {
    unsafe { std::slice::from_raw_parts_mut(ptr, len) }
}

// This caller obtains pointer/capacity from an actual valid mutable Rust slice.
#[cfg_attr(flux, flux::sig(fn(bytes: &mut [u8][@n]) -> &mut [u8][n]))]
pub fn reborrow_bytes(bytes: &mut [u8]) -> &mut [u8] {
    let len = bytes.len();
    let ptr = bytes.as_mut_ptr();
    // SAFETY: this exclusive borrow supplies initialized bytes and the lifetime.
    unsafe { std::slice::from_raw_parts_mut(ptr, len) }
}
