//! Trusted primitive only: the std implementation for File, not a local wrapper.
//! The success count is encoded below. Confinement of writes to the supplied
//! mutable slice on success AND error, and framing of other allocations, remain
//! explicit external assumptions; Flux does not establish a heap-effect theorem.

#![cfg_attr(flux, feature(allocator_api))]

// Reuse the exact length assumptions already accepted and exercised by the
// sequential worker experiment. No worker or scheduler wrapper is trusted.
#[cfg(flux)]
mod sequential_vec_specs;

use std::fs::File;
use std::io;
use std::ops::Range;
use std::os::unix::fs::FileExt;

// Rust 1a2c4797ef2570bd76ca5dee34449169bc7dc457:
// core/src/clone.rs, blob 61528873a38c7e87c50e4b481ea1e12f22090df6:
// these primitive Clone implementations return *self.
#[flux_rs::extern_spec]
#[flux_rs::assoc(fn cloned(old: int, new: int) -> bool { old == new })]
impl Clone for usize {
    #[flux::sig(fn(&usize[@n]) -> usize[n])]
    fn clone(&self) -> Self;
}

// core/src/ops/range.rs, blob d81279cb56be3cbc0ead7c4cd10db6ebbb60ff04:
// Range derives Clone field by field. Do not assume arbitrary Idx::clone is
// identity: retain the element implementation's own cloned relation.
#[flux_rs::extern_spec]
#[flux_rs::assoc(fn cloned(old: Self, new: Self) -> bool {
    <Idx as Clone>::cloned(old.start, new.start) && <Idx as Clone>::cloned(old.end, new.end)
})]
impl<Idx: Clone> Clone for Range<Idx> {
    #[flux::sig(fn(&Range<Idx>[@r]) -> Range<Idx>{out: <Idx as Clone>::cloned(r.start, out.start) && <Idx as Clone>::cloned(r.end, out.end)})]
    fn clone(&self) -> Self;
}

// Rust at 1a2c4797ef2570bd76ca5dee34449169bc7dc457:
// core/src/iter/range.rs, blob 331c367314e635195cd72ff81a4e7447c53dcb22
// core/src/iter/traits/exact_size.rs, blob 908830d8a95141763e1db55464e48faa9e8ee5c4
// Range<usize> uses the default len with an exact size hint, including zero
// for an empty or reversed range.
#[flux_rs::extern_spec(core::iter)]
#[flux_rs::assoc(fn length_matches(r: Self, n: int) -> bool { true })]
trait ExactSizeIterator: Iterator {
    #[flux::sig(fn(&Self[@r]) -> usize{n: <Self as ExactSizeIterator>::length_matches(r, n)})]
    fn len(&self) -> usize;
}

#[flux_rs::extern_spec]
#[flux_rs::assoc(fn length_matches(r: Self, n: int) -> bool {
    n == (if r.start <= r.end { r.end - r.start } else { 0 })
})]
impl std::iter::ExactSizeIterator for Range<usize> {}

#[flux_rs::extern_spec]
impl FileExt for File {
    #[flux::sig(fn(&File, &mut [u8][@n], u64) -> Result<usize{v: v <= n}, io::Error>)]
    fn read_at(&self, buf: &mut [u8], offset: u64) -> io::Result<usize>;
}

// User-approved primitive contract. Rust 1a2c4797ef2570bd76ca5dee34449169bc7dc457,
// library/core/src/slice/raw.rs, blob 80b2176933dab215bef525076ceb9089c04389cb.
// Spatial requirements are explicit, including non-null/alignment for empty
// slices and ZSTs. The pointer's size is remaining BYTES, not element count.
// Rust validity still requires initialized values in one live allocation and
// exclusive access for 'a. Those temporal/ownership facts are T-RUST obligations,
// not consequences of these integer predicates. No local wrapper is trusted.
#[flux_rs::extern_spec(core::slice)]
#[flux::sig(fn(data: *mut[@p] T, len: usize) -> &mut [T][len]
    requires p.addr > 0 && p.base <= p.addr && p.size >= 0 &&
             p.addr % T::align_of() == 0 &&
             len * T::size_of() <= p.size &&
             len * T::size_of() <= isize::MAX &&
             p.addr + len * T::size_of() <= usize::MAX)]
unsafe fn from_raw_parts_mut<'a, T>(data: *mut T, len: usize) -> &'a mut [T];
