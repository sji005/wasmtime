//! Candidate-only associated pointer identity controls.

#[cfg(flux)]
extern crate flux_core;

pub trait Pointee {
    type Pointer: Copy;
}

impl Pointee for u8 {
    type Pointer = u32;
}

impl<T> Pointee for [T] {
    type Pointer = (u32, u32);
}

#[cfg_attr(flux, flux::refined_by(pointer: <T as Pointee>::Pointer))]
pub struct GuestPtr<T: ?Sized + Pointee> {
    #[cfg_attr(flux, flux::field(T::Pointer[pointer]))]
    pointer: T::Pointer,
}

impl GuestPtr<u8> {
    #[cfg_attr(flux, flux::sig(fn(GuestPtr<u8>[@p]) -> u32[p.pointer]))]
    pub fn scalar_parts(self) -> u32 {
        self.pointer
    }

    #[cfg_attr(flux, flux::sig(fn(u32[@offset]) -> GuestPtr<u8>[offset]))]
    pub fn scalar_new(offset: u32) -> Self {
        Self { pointer: offset }
    }
}

impl GuestPtr<[u8]> {
    #[cfg_attr(flux, flux::sig(fn(GuestPtr<[u8]>[@p]) -> (u32[p.pointer.0], u32[p.pointer.1])))]
    pub fn slice_parts(self) -> (u32, u32) {
        self.pointer
    }

    #[cfg_attr(flux, flux::sig(fn(u32[@offset], u32[@count]) -> GuestPtr<[u8]>[(offset, count)]))]
    pub fn slice_new(offset: u32, count: u32) -> Self {
        Self { pointer: (offset, count) }
    }

    #[cfg_attr(flux, flux::sig(fn(GuestPtr<[u8]>[@p], u32[@count]) -> GuestPtr<[u8]>[(p.pointer.0, count)]))]
    pub fn with_count(self, count: u32) -> Self {
        let parts = self.slice_parts();
        Self { pointer: (parts.0, count) }
    }
}
