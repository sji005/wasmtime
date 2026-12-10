//! Isolated named-storage experiment; not production verification evidence.

use std::marker::PhantomData;

#[derive(Copy, Clone, PartialEq, Eq)]
#[repr(C)]
#[cfg_attr(flux, flux::refined_by(offset: int, len: int))]
pub struct Parts {
    #[cfg_attr(flux, flux::field(u32[offset]))]
    offset: u32,
    #[cfg_attr(flux, flux::field(u32[len]))]
    len: u32,
}

pub trait DefaultStorage: Sized + Copy + PartialEq {
    type Repr: Copy + PartialEq + Send + Sync + Unpin + std::panic::UnwindSafe + std::panic::RefUnwindSafe;
}

#[cfg_attr(flux, flux::assoc(fn represents(storage: R, pointer: Self) -> bool))]
pub trait Storage<R: Copy + PartialEq>: Sized + Copy + PartialEq {
    #[cfg_attr(flux, flux::sig(fn(pointer: Self[@p]) -> R{r: <Self as Storage<R>>::represents(r, p)}))]
    fn store(pointer: Self) -> R;
    #[cfg_attr(flux, flux::sig(fn(storage: R[@s]) -> Self{p: <Self as Storage<R>>::represents(s, p)}))]
    fn restore(storage: R) -> Self;
}

impl DefaultStorage for u32 { type Repr = u32; }
#[cfg_attr(flux, flux::assoc(fn represents(storage: int, pointer: int) -> bool { storage == pointer }))]
impl Storage<u32> for u32 {
    #[cfg_attr(flux, flux::sig(fn(p: u32) -> u32[p]))]
    fn store(pointer: u32) -> u32 { pointer }
    #[cfg_attr(flux, flux::sig(fn(s: u32) -> u32[s]))]
    fn restore(storage: u32) -> u32 { storage }
}

impl DefaultStorage for (u32, u32) { type Repr = Parts; }
#[cfg_attr(flux, flux::assoc(fn represents(storage: Parts, pointer: Self) -> bool { true }))]
impl Storage<Parts> for (u32, u32) {
    #[cfg_attr(flux, flux::sig(fn((u32[@o], u32[@n])) -> Parts[o, n]))]
    fn store(pointer: (u32, u32)) -> Parts { Parts { offset: pointer.0, len: pointer.1 } }
    #[cfg_attr(flux, flux::sig(fn(Parts[@s]) -> (u32[s.offset], u32[s.len])))]
    fn restore(storage: Parts) -> (u32, u32) { (storage.offset, storage.len) }
}

pub trait Pointee {
    type Pointer: DefaultStorage + Storage<<Self::Pointer as DefaultStorage>::Repr>;
}
impl<T> Pointee for T { type Pointer = u32; }
impl<T> Pointee for [T] { type Pointer = (u32, u32); }
impl Pointee for str { type Pointer = (u32, u32); }
type Repr<T> = <<T as Pointee>::Pointer as DefaultStorage>::Repr;

#[repr(transparent)]
#[cfg_attr(flux, flux::refined_by(pointer: R))]
pub struct Ptr<T: ?Sized + Pointee, R = Repr<T>> {
    #[cfg_attr(flux, flux::field(R[pointer]))]
    pointer: R,
    marker: PhantomData<fn(*const T) -> *const T>,
}

impl<T: ?Sized + Pointee, R: Copy + PartialEq> Ptr<T, R>
where T::Pointer: Storage<R> {
    #[cfg_attr(flux, flux::sig(fn(raw: T::Pointer[@p]) -> Ptr<T, R>{out: <T::Pointer as Storage<R>>::represents(out.pointer, p)}))]
    pub fn new(raw: T::Pointer) -> Self { Self { pointer: T::Pointer::store(raw), marker: PhantomData } }
    #[cfg_attr(flux, flux::sig(fn(&Ptr<T, R>[@p]) -> T::Pointer{raw: <T::Pointer as Storage<R>>::represents(p.pointer, raw)}))]
    pub fn offset(&self) -> T::Pointer { T::Pointer::restore(self.pointer) }
    #[cfg_attr(flux, flux::sig(fn(&Ptr<T, R>[@p]) -> Ptr<U, R>[Ptr { pointer: p.pointer }]))]
    pub fn cast<U: ?Sized + Pointee<Pointer = T::Pointer>>(&self) -> Ptr<U, R> {
        Ptr { pointer: self.pointer, marker: PhantomData }
    }
}

impl<T: Pointee<Pointer = u32>> Ptr<T, u32> {
    #[cfg_attr(flux, flux::sig(fn(&Ptr<T, u32>[@p], n: u32) -> Ptr<[T], Parts>[Ptr { pointer: Parts { offset: p.pointer, len: n } }]))]
    pub fn as_array(&self, len: u32) -> Ptr<[T], Parts> {
        Ptr::<[T], Parts>::from_parts(self.offset(), len)
    }
}

impl<T> Ptr<[T], Parts> {
    #[cfg_attr(flux, flux::sig(fn(o: u32, n: u32) -> Ptr<[T], Parts>[Ptr { pointer: Parts { offset: o, len: n } }]))]
    pub fn from_parts(offset: u32, len: u32) -> Self { Self { pointer: Parts { offset, len }, marker: PhantomData } }
    #[cfg_attr(flux, flux::sig(fn(&Ptr<[T], Parts>[@p]) -> u32[p.pointer.len]))]
    pub fn len(&self) -> u32 { self.pointer.len }
    #[cfg_attr(flux, flux::sig(fn(&Ptr<[T], Parts>[@p]) -> u32[p.pointer.offset]))]
    pub fn offset_base(&self) -> u32 { self.pointer.offset }
    #[cfg_attr(flux, flux::sig(fn(&Ptr<[T], Parts>[@p]) -> Ptr<T, u32>[Ptr { pointer: p.pointer.offset }]))]
    pub fn as_ptr(&self) -> Ptr<T, u32> { Ptr::new(self.pointer.offset) }
}

#[cfg_attr(flux, flux::sig(fn(n: u32) -> u32[n]))]
pub fn scalar_roundtrip(n: u32) -> u32 { Ptr::<u8>::new(n).offset() }
#[cfg_attr(flux, flux::sig(fn(o: u32, n: u32) -> u32[n]))]
pub fn array_length(o: u32, n: u32) -> u32 { Ptr::<u8>::new(o).as_array(n).len() }
#[cfg_attr(flux, flux::sig(fn(o: u32, n: u32) -> u32[o]))]
pub fn array_base(o: u32, n: u32) -> u32 { Ptr::<[u8]>::from_parts(o, n).as_ptr().offset() }

pub fn generic_constructor<T: ?Sized + Pointee>(raw: T::Pointer) -> Ptr<T> { Ptr::new(raw) }
pub fn generic_offset<T: ?Sized + Pointee>(pointer: &Ptr<T>) -> T::Pointer { pointer.offset() }

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn public_values_and_layout() {
        assert_eq!(std::mem::size_of::<Ptr<u8>>(), 4);
        assert_eq!(std::mem::size_of::<Ptr<[u8]>>(), 8);
        assert_eq!(std::mem::align_of::<Ptr<[u8]>>(), std::mem::align_of::<(u32, u32)>());
        fn auto_traits<T: Send + Sync + Unpin + std::panic::UnwindSafe + std::panic::RefUnwindSafe>() {}
        auto_traits::<Ptr<std::rc::Rc<u8>>>();
        auto_traits::<Ptr<str>>();
        auto_traits::<Ptr<[std::rc::Rc<u8>]>>();
        for offset in [0, 1, 4, u32::MAX / 2, u32::MAX] {
            for len in [0, 1, 7, u32::MAX] {
                let pointer = Ptr::<[u8]>::new((offset, len));
                assert_eq!(pointer.offset(), (offset, len));
                assert_eq!(pointer.offset_base(), offset);
                assert_eq!(pointer.len(), len);
                assert_eq!(pointer.cast::<str>().offset(), (offset, len));
                assert_eq!(pointer.as_ptr().as_array(len).offset(), (offset, len));
            }
        }
    }
}
