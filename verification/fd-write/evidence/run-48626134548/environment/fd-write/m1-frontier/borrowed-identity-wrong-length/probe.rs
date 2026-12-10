#[cfg(flux)]
extern crate flux_core;

#[cfg_attr(flux, flux::sig(fn(source: &[u8][@n]) -> &[u8][n]))]
pub fn borrowed_identity(source: &[u8]) -> &[u8] {
    &source[..0]
}
