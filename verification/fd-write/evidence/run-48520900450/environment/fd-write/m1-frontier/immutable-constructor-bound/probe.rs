#[cfg(flux)]
extern crate flux_core;

// The input borrow supplies a live, initialized, immutable u8 allocation and
// ties the returned lifetime to the input. No numeric-only validity assumption.
#[cfg_attr(flux, flux::sig(fn(source: &[u8][@n]) -> &[u8]{v: v <= isize::MAX}))]
pub fn rebuild(source: &[u8]) -> &[u8] {
    unsafe { core::slice::from_raw_parts(source.as_ptr(), source.len()) }
}
