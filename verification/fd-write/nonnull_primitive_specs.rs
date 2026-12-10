//! Diagnostic-only primitive contracts. They assert no pointer validity or extent.

use core::num::NonZeroUsize;

#[flux_rs::extern_spec]
impl NonZeroUsize {
    #[flux::sig(fn(NonZeroUsize) -> usize{v: v > 0})]
    pub const fn get(self) -> usize;
}

#[flux_rs::extern_spec(core::ptr)]
#[flux::sig(fn(addr: usize) -> *mut{p: p.addr == addr} T)]
fn with_exposed_provenance_mut<T>(addr: usize) -> *mut T;
