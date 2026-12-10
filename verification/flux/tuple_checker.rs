//! Candidate checker regressions, not a production fd_read proof.

#[cfg(flux)]
extern crate flux_core;

pub type Pair = (u32, u32);

#[cfg_attr(flux, flux::sig(fn(Pair[@p]) -> u32[p.1]))]
pub fn project(parts: Pair) -> u32 {
    parts.1
}

#[cfg_attr(flux, flux::sig(fn(u32[@a], u32[@b]) -> Pair[(a, b)]))]
pub fn construct(a: u32, b: u32) -> Pair {
    (a, b)
}

#[cfg_attr(flux, flux::sig(fn(Pair[@p], u32[@replacement]) -> Pair[(replacement, p.1)]))]
pub fn update(mut parts: Pair, replacement: u32) -> Pair {
    parts.0 = replacement;
    parts
}

#[cfg_attr(flux, flux::sig(fn(Pair[@p]) -> Pair[(p.1, p.0)]))]
pub fn swap(mut parts: Pair) -> Pair {
    let first = parts.0;
    parts.0 = parts.1;
    parts.1 = first;
    parts
}

#[cfg_attr(flux, flux::sig(fn(Pair[@p], bool[@choose]) -> u32[if choose { p.0 } else { p.1 }]))]
pub fn branch(parts: Pair, choose: bool) -> u32 {
    if choose { parts.0 } else { parts.1 }
}

pub type Nested = (Pair, u32);

#[cfg_attr(flux, flux::sig(fn(Nested[@p]) -> u32[(p.0).1]))]
pub fn nested(parts: Nested) -> u32 {
    parts.0.1
}
