#[cfg(flux)]
extern crate flux_core;

// The borrow supplies validity, initialization, immutability and lifetime.
#[cfg_attr(flux, flux::sig(fn(source: &[u8][@n]) -> &[u8][n]))]
pub fn rebuild(source: &[u8]) -> &[u8] {
    unsafe { core::slice::from_raw_parts(source.as_ptr(), source.len()) }
}
