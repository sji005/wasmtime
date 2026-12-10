#[cfg(flux)]
extern crate flux_core;

// Stock raw-pointer invariant: p.addr + p.size <= usize::MAX.
#[cfg_attr(flux, flux::sig(fn(start: *const[@p] u8, width: usize)
    requires width <= p.size
    ensures p.addr + width <= usize::MAX))]
pub fn no_wrap(_start: *const u8, _width: usize) {}
