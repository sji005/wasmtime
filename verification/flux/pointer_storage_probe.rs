//! Isolated representation experiment, not a production GuestPtr proof.

#[derive(Copy, Clone, PartialEq, Eq)]
#[repr(C)]
#[cfg_attr(flux, flux::refined_by(offset: int, len: int))]
pub struct Parts {
    #[cfg_attr(flux, flux::field(u32[offset]))]
    offset: u32,
    #[cfg_attr(flux, flux::field(u32[len]))]
    len: u32,
}

#[cfg_attr(flux, flux::assoc(fn base(storage: Self::Repr) -> int))]
#[cfg_attr(flux, flux::assoc(fn length(storage: Self::Repr) -> int))]
#[cfg_attr(flux, flux::assoc(fn represents(base: int, len: int, pointer: Self) -> bool))]
pub trait Storage: Sized + Copy + PartialEq {
    type Repr: Copy + PartialEq;
    #[cfg_attr(flux, flux::sig(fn(pointer: Self[@p]) -> Self::Repr{r: <Self as Storage>::represents(<Self as Storage>::base(r), <Self as Storage>::length(r), p)}))]
    fn store(pointer: Self) -> Self::Repr;
    #[cfg_attr(flux, flux::sig(fn(storage: Self::Repr[@s]) -> Self{p: <Self as Storage>::represents(<Self as Storage>::base(s), <Self as Storage>::length(s), p)}))]
    fn restore(storage: Self::Repr) -> Self;
}

#[cfg_attr(flux, flux::assoc(fn base(storage: int) -> int { storage }))]
#[cfg_attr(flux, flux::assoc(fn length(storage: int) -> int { 0 }))]
#[cfg_attr(flux, flux::assoc(fn represents(base: int, len: int, pointer: int) -> bool { base == pointer && len == 0 }))]
impl Storage for u32 {
    type Repr = u32;
    #[cfg_attr(flux, flux::sig(fn(p: u32) -> u32[p]))]
    fn store(pointer: u32) -> u32 { pointer }
    #[cfg_attr(flux, flux::sig(fn(s: u32) -> u32[s]))]
    fn restore(storage: u32) -> u32 { storage }
}

#[cfg_attr(flux, flux::assoc(fn base(storage: Parts) -> int { storage.offset }))]
#[cfg_attr(flux, flux::assoc(fn length(storage: Parts) -> int { storage.len }))]
#[cfg_attr(flux, flux::assoc(fn represents(base: int, len: int, pointer: Self) -> bool { true }))]
impl Storage for (u32, u32) {
    type Repr = Parts;
    #[cfg_attr(flux, flux::sig(fn((u32[@o], u32[@n])) -> Parts[o, n]))]
    fn store(pointer: (u32, u32)) -> Parts {
        Parts { offset: pointer.0, len: pointer.1 }
    }
    #[cfg_attr(flux, flux::sig(fn(Parts[@s]) -> (u32[s.offset], u32[s.len])))]
    fn restore(storage: Parts) -> (u32, u32) { (storage.offset, storage.len) }
}

pub trait Pointee { type Pointer: Storage; }
impl<T> Pointee for T { type Pointer = u32; }
impl<T> Pointee for [T] { type Pointer = (u32, u32); }
impl Pointee for str { type Pointer = (u32, u32); }

type Repr<T> = <<T as Pointee>::Pointer as Storage>::Repr;

#[repr(transparent)]
#[cfg_attr(flux, flux::refined_by(offset: int, len: int))]
pub struct Ptr<T: ?Sized + Pointee> {
    #[cfg_attr(flux, flux::field(Repr<T>{s: <T::Pointer as Storage>::base(s) == offset && <T::Pointer as Storage>::length(s) == len}))]
    pointer: Repr<T>,
}

impl<T: ?Sized + Pointee> Ptr<T> {
    #[cfg_attr(flux, flux::sig(fn(raw: T::Pointer[@p]) -> Ptr<T>{out: <T::Pointer as Storage>::represents(out.offset, out.len, p)}))]
    pub fn new(raw: T::Pointer) -> Self { Self { pointer: T::Pointer::store(raw) } }

    #[cfg_attr(flux, flux::sig(fn(&Ptr<T>[@p]) -> T::Pointer{raw: <T::Pointer as Storage>::represents(p.offset, p.len, raw)}))]
    pub fn offset(&self) -> T::Pointer { T::Pointer::restore(self.pointer) }

    #[cfg_attr(flux, flux::sig(fn(&Ptr<T>[@p]) -> Ptr<U>[p.offset, p.len]))]
    pub fn cast<U: ?Sized + Pointee<Pointer = T::Pointer>>(&self) -> Ptr<U> {
        Ptr { pointer: self.pointer }
    }

    #[cfg_attr(flux, flux::sig(fn(&Ptr<T>[@p], n: u32) -> Ptr<[T]>[p.offset, n]))]
    pub fn as_array(&self, len: u32) -> Ptr<[T]>
    where T: Sized + Pointee<Pointer = u32> {
        Ptr::<[T]>::from_parts(self.offset(), len)
    }
}

impl<T> Ptr<[T]> {
    #[cfg_attr(flux, flux::sig(fn(o: u32, n: u32) -> Ptr<[T]>[o, n]))]
    pub fn from_parts(offset: u32, len: u32) -> Self {
        Self { pointer: Parts { offset, len } }
    }
    #[cfg_attr(flux, flux::sig(fn(&Ptr<[T]>[@p]) -> u32[p.len]))]
    pub fn len(&self) -> u32 { self.pointer.len }
    #[cfg_attr(flux, flux::sig(fn(&Ptr<[T]>[@p]) -> u32[p.offset]))]
    pub fn offset_base(&self) -> u32 { self.pointer.offset }
    #[cfg_attr(flux, flux::sig(fn(&Ptr<[T]>[@p]) -> Ptr<T>[p.offset, 0]))]
    pub fn as_ptr(&self) -> Ptr<T> { Ptr::new(self.pointer.offset) }
}

#[cfg_attr(flux, flux::sig(fn(n: u32) -> u32[n]))]
pub fn scalar_roundtrip(n: u32) -> u32 { Ptr::<u8>::new(n).offset() }

#[cfg_attr(flux, flux::sig(fn(o: u32, n: u32) -> u32[n]))]
pub fn array_length(o: u32, n: u32) -> u32 { Ptr::<u8>::new(o).as_array(n).len() }

#[cfg_attr(flux, flux::sig(fn(o: u32, n: u32) -> u32[o]))]
pub fn array_base(o: u32, n: u32) -> u32 { Ptr::<[u8]>::from_parts(o, n).as_ptr().offset() }

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn public_values_and_layout() {
        assert_eq!(std::mem::size_of::<Ptr<u8>>(), std::mem::size_of::<u32>());
        assert_eq!(std::mem::size_of::<Ptr<[u8]>>(), std::mem::size_of::<(u32, u32)>());
        assert_eq!(std::mem::align_of::<Ptr<[u8]>>(), std::mem::align_of::<(u32, u32)>());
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
