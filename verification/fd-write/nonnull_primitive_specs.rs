//! Diagnostic-only primitive contracts. They assert no pointer validity or extent.

#[flux_rs::extern_spec(core::ptr)]
#[flux::sig(fn(addr: usize) -> *mut{p: p.addr == addr} T)]
fn with_exposed_provenance_mut<T>(addr: usize) -> *mut T;
