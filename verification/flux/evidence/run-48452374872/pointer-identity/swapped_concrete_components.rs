//! Capability probe only: exact GuestPtr tuple identity is not verified here.

#[cfg(flux)]
extern crate flux_core;

#[cfg(any(direct_projection, associated_projection))]
mod guest {
    #[cfg_attr(all(flux, associated_projection), flux::assoc(fn count(pointer: Self::Pointer) -> int))]
    pub trait Pointee {
        type Pointer: Copy;
    }

    #[cfg_attr(all(flux, associated_projection), flux::assoc(fn count(pointer: (int, int)) -> int { pointer.1 }))]
    impl<T> Pointee for [T] {
        type Pointer = (u32, u32);
    }

    #[cfg_attr(flux, flux::refined_by(pointer: <T as Pointee>::Pointer))]
    pub struct GuestPtr<T: ?Sized + Pointee> {
        #[cfg_attr(flux, flux::field(T::Pointer[pointer]))]
        pointer: T::Pointer,
    }

    impl GuestPtr<[u8]> {
        #[cfg_attr(all(flux, direct_projection), flux::sig(fn(GuestPtr<[u8]>[@p]) -> (u32[p.pointer.0], u32[p.pointer.1])))]
        #[cfg_attr(all(flux, associated_projection), flux::sig(fn(GuestPtr<[u8]>[@p]) -> (u32, u32[<[u8] as Pointee>::count(p.pointer)])))]
        pub fn slice_parts(self) -> (u32, u32) {
            self.pointer
        }
    }
}

#[cfg(tuple_components)]
#[cfg_attr(flux, flux::sig(fn((u32[@offset], u32[@count])) -> (u32[offset], u32[count])))]
pub fn tuple_identity(parts: (u32, u32)) -> (u32, u32) {
    (parts.1, parts.0)
}
