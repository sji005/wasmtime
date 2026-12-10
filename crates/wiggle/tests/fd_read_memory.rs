//! Execution regressions for original dependencies reached by P1 fd_read.
//! These tests do not prove fd_read, its generated caller, or async composition.

use wiggle::{GuestError, GuestMemory, GuestPtr, GuestType};

#[repr(align(8))]
struct Aligned([u8; 32]);

#[test]
fn named_pointer_storage_preserves_public_values_layout_and_traits() {
    use wiggle::Pointee;
    fn construct<T: ?Sized + Pointee>(raw: T::Pointer) -> GuestPtr<T> {
        GuestPtr::new(raw)
    }
    fn raw<T: ?Sized + Pointee>(pointer: &GuestPtr<T>) -> T::Pointer {
        pointer.offset()
    }
    fn cast<T: ?Sized + Pointee, U: ?Sized + Pointee<Pointer = T::Pointer>>(
        pointer: GuestPtr<T>,
    ) -> GuestPtr<U> {
        pointer.cast()
    }
    fn auto_traits<T: Send + Sync + Unpin + std::panic::UnwindSafe + std::panic::RefUnwindSafe>() {}
    auto_traits::<GuestPtr<std::rc::Rc<u8>>>();
    auto_traits::<GuestPtr<[std::rc::Rc<u8>]>>();
    auto_traits::<GuestPtr<str>>();
    assert_eq!(std::mem::size_of::<GuestPtr<u8>>(), 4);
    assert_eq!(std::mem::size_of::<GuestPtr<[u8]>>(), 8);
    assert_eq!(std::mem::size_of::<GuestPtr<str>>(), 8);
    assert_eq!(std::mem::align_of::<GuestPtr<[u8]>>(), std::mem::align_of::<(u32, u32)>());
    for offset in [0, 1, 4, u32::MAX / 2, u32::MAX] {
        let scalar = construct::<u8>(offset);
        assert_eq!(raw(&scalar), offset);
        assert_eq!(format!("{scalar:?}"), format!("*guest {offset:#x}"));
        for len in [0, 1, 7, u32::MAX] {
            let pointer = construct::<[u8]>((offset, len));
            assert_eq!(raw(&pointer), (offset, len));
            assert_eq!(pointer, GuestPtr::<[u8]>::from_parts(offset, len));
            assert_eq!(pointer.offset_base(), offset);
            assert_eq!(pointer.len(), len);
            assert_eq!(pointer.as_ptr().offset(), offset);
            assert_eq!(scalar.as_array(len), pointer);
            let text: GuestPtr<str> = cast(pointer);
            assert_eq!(text.offset(), (offset, len));
            assert_eq!(text.as_bytes(), pointer);
            assert_eq!(format!("{text:?}"), format!("*guest {offset:#x}/{len}"));
        }
    }
    let pointers = GuestPtr::<[u32]>::new((u32::MAX - 4, 3));
    let mut iter = pointers.iter();
    assert_eq!(iter.len(), 3);
    assert_eq!(iter.next().unwrap().unwrap().offset(), u32::MAX - 4);
    assert_eq!(iter.next().unwrap().unwrap().offset(), u32::MAX);
    assert!(matches!(iter.next().unwrap(), Err(GuestError::PtrOverflow)));
    assert!(iter.next().is_none());
}

#[test]
fn integer_reads_preserve_shared_values_alignment_and_error_order() {
    #[repr(align(8))]
    struct Cells([std::cell::UnsafeCell<u8>; 48]);
    let pattern: [u8; 48] = std::array::from_fn(|i| (i as u8).wrapping_mul(37).wrapping_add(0x81));
    macro_rules! check {
        ($ty:ty) => {{
            for base in 0..8 {
                for len in 0..=32 {
                    let shared = Cells(std::array::from_fn(|i| std::cell::UnsafeCell::new(pattern[i])));
                    let mut unshared = AlignedRead(pattern);
                    let shared_memory = GuestMemory::Shared(&shared.0[base..base + len]);
                    let unshared_memory = GuestMemory::Unshared(&mut unshared.0[base..base + len]);
                    for offset in 0..=36u32 {
                        let ordinary = unshared_memory.read::<$ty>(GuestPtr::new(offset));
                        // The original shared atomic path provides the reference
                        // behavior for the same aligned backing, range and bytes.
                        let atomic = shared_memory.read::<$ty>(GuestPtr::new(offset));
                        assert_eq!(format!("{ordinary:?}"), format!("{atomic:?}"),
                                   "{} base={base} len={len} offset={offset}", stringify!($ty));
                    }
                    assert_eq!(unshared.0, pattern);
                }
            }
        }};
    }
    #[repr(align(8))]
    struct AlignedRead([u8; 48]);
    check!(u8);
    check!(u16);
    check!(u32);
    check!(u64);
    check!(i8);
    check!(i16);
    check!(i32);
    check!(i64);
}

#[test]
fn integer_writes_preserve_shared_bytes_alignment_and_error_order() {
    #[repr(align(8))]
    struct Cells([std::cell::UnsafeCell<u8>; 48]);
    #[repr(align(8))]
    struct Bytes([u8; 48]);
    let pattern: [u8; 48] = std::array::from_fn(|i| (i as u8).wrapping_mul(37).wrapping_add(0x81));
    macro_rules! check {
        ($ty:ty) => {{
            for base in 0..8 {
                for len in 0..=32 {
                    for offset in 0..=36u32 {
                        let shared = Cells(std::array::from_fn(|i| std::cell::UnsafeCell::new(pattern[i])));
                        let mut unshared = Bytes(pattern);
                        let mut old = GuestMemory::Shared(&shared.0[base..base + len]);
                        let mut new = GuestMemory::Unshared(&mut unshared.0[base..base + len]);
                        let value = 0x0123456789abcdefu64 as $ty;
                        let ordinary = new.write(GuestPtr::<$ty>::new(offset), value);
                        let atomic = old.write(GuestPtr::<$ty>::new(offset), value);
                        assert_eq!(format!("{ordinary:?}"), format!("{atomic:?}"),
                                   "{} base={base} len={len} offset={offset}", stringify!($ty));
                        drop(new);
                        drop(old);
                        // No thread accesses these live initialized cells after
                        // the synchronous store has completed.
                        let atomic_bytes: [u8; 48] = std::array::from_fn(|i| unsafe { *shared.0[i].get() });
                        assert_eq!(unshared.0, atomic_bytes);
                    }
                }
            }
        }};
    }
    check!(u8);
    check!(u16);
    check!(u32);
    check!(u64);
    check!(i8);
    check!(i16);
    check!(i32);
    check!(i64);
}

#[test]
fn byte_copy_preserves_empty_mismatch_errors_and_memory_footprint() {
    for offset in [0, 1, 31, 32, 33, u32::MAX] {
        for len in [0, 1, 2, 31, 32, 33, u32::MAX] {
            for source_len in [0, 1, 2, 31, 32, 33] {
                let source = vec![0x77; source_len];
                let mut old_bytes = Aligned([0xa5; 32]);
                let mut new_bytes = Aligned([0xa5; 32]);
                let mut old = GuestMemory::Unshared(&mut old_bytes.0);
                let mut new = GuestMemory::Unshared(&mut new_bytes.0);
                let old_result = old.copy_from_slice_at(&source, offset, len);
                let new_result = new.copy_from_bytes_at(&source, offset, len);
                assert_eq!(format!("{old_result:?}"), format!("{new_result:?}"),
                           "offset={offset} len={len} source_len={source_len}");
                drop(old);
                drop(new);
                assert_eq!(old_bytes.0, new_bytes.0);
            }
        }
    }
}

#[test]
fn explicit_offset_helpers_preserve_empty_ranges_and_error_order() {
    let mut bytes = Aligned([0xa5; 32]);
    let mut memory = GuestMemory::Unshared(&mut bytes.0);
    assert_eq!(memory.as_slice_mut_at(32, 0).unwrap().unwrap().len(), 0);
    assert!(memory.as_slice_mut_at(33, 0).is_err());
    assert!(memory.as_slice_mut_at(u32::MAX, u32::MAX).is_err());

    // Empty copies still skip validating an unused destination.
    memory.copy_from_slice_at::<u8>(&[], u32::MAX, 0).unwrap();
    // Length mismatch still precedes destination validation.
    assert!(matches!(
        memory.copy_from_slice_at::<u8>(&[], u32::MAX, 1),
        Err(GuestError::SliceLengthsDiffer)
    ));
    assert!(matches!(
        memory.copy_from_slice_at(&[1u32], 1, 1),
        Err(GuestError::PtrNotAligned(..))
    ));
    memory.copy_from_slice_at(&[0x11u8, 0x22], 30, 2).unwrap();
    drop(memory);
    assert_eq!(&bytes.0[..30], &[0xa5; 30]);
    assert_eq!(&bytes.0[30..], &[0x11, 0x22]);

    let shared: [_; 32] = std::array::from_fn(|_| std::cell::UnsafeCell::new(0u8));
    let mut memory = GuestMemory::Shared(&shared);
    assert!(memory.as_slice_mut_at(0, 32).unwrap().is_none());
    assert!(memory.as_slice_mut_at(32, 0).unwrap().is_none());
    assert!(memory.as_slice_mut_at(33, 0).is_err());
    memory.copy_from_slice_at::<u8>(&[], u32::MAX, 0).unwrap();
}

#[test]
fn original_unshared_range_and_copy_boundaries() {
    for start in 0..=40u32 {
        for count in 0..=40u32 {
            let mut bytes = Aligned([0xa5; 32]);
            let mut memory = GuestMemory::Unshared(&mut bytes.0);
            let ptr = GuestPtr::new((start, count));
            let fits = start <= 32 && count <= 32 - start;
            let result = memory.as_slice_mut(ptr);
            assert_eq!(result.is_ok(), fits, "range {start}+{count}");
            if let Ok(Some(slice)) = result {
                assert_eq!(slice.len(), count as usize);
            }
            let source = vec![0x5a; count as usize];
            let result = memory.copy_from_slice(&source, ptr);
            // Original copy_from_slice exits before validation for empty copies.
            assert_eq!(result.is_ok(), fits || count == 0);
            drop(memory);
            for (index, byte) in bytes.0.iter().enumerate() {
                let written = fits && (start as usize..(start + count) as usize).contains(&index);
                assert_eq!(*byte, if written { 0x5a } else { 0xa5 });
            }
        }
    }
}

#[test]
fn original_typed_width_alignment_and_overflow() {
    let mut bytes = Aligned([0; 32]);
    let mut memory = GuestMemory::Unshared(&mut bytes.0);
    memory.write(GuestPtr::new(28), 0x12345678u32).unwrap();
    assert_eq!(memory.read::<u32>(GuestPtr::new(28)).unwrap(), 0x12345678);
    assert!(memory.write(GuestPtr::new(29), 1u32).is_err());
    assert!(matches!(
        memory.read::<u32>(GuestPtr::new(1)),
        Err(GuestError::PtrNotAligned(..))
    ));
    assert!(matches!(
        memory.to_vec::<u64>(GuestPtr::new((0, u32::MAX / 8 + 1))),
        Err(GuestError::PtrOverflow)
    ));
    assert!(
        memory
            .as_slice_mut(GuestPtr::new((u32::MAX, u32::MAX)))
            .is_err()
    );
    // get_range(0..n), as used by fd_read copy-back, retains the selected base.
    let ptr = GuestPtr::<[u8]>::new((20, 12));
    assert_eq!(ptr.get_range(0..12).unwrap().offset(), (20, 12));
    assert!(ptr.get_range(0..13).is_none());
    let mut pointers = GuestPtr::<[u64]>::new((u32::MAX - 7, 2))
        .iter()
        .collect::<Vec<_>>();
    assert!(pointers.remove(0).is_ok());
    assert!(matches!(pointers.remove(0), Err(GuestError::PtrOverflow)));
    assert_eq!(u32::guest_size(), 4);
}

#[cfg(feature = "wasmtime")]
#[test]
fn original_ranges_keep_full_length_and_exact_fit() {
    use wasmtime::{Engine, Memory, MemoryType, Store};
    let engine = Engine::default();
    let mut store = Store::new(&engine, ());
    let memory = Memory::new(&mut store, MemoryType::new(1, None).unwrap()).unwrap();
    let full_len = memory.data_size(&store);
    let (mut ranges, _) = memory.data_ranges_and_store_data_mut(&mut store);
    assert_eq!(ranges.data_range_mut(full_len..full_len).unwrap().len(), 0);
    assert!(ranges.data_range_mut(full_len + 1..full_len + 1).is_err());
    assert!(ranges.data_range_mut(2..1).is_err());
    let mut guest = GuestMemory::Ranges(ranges);
    let end = full_len as u32;
    guest
        .copy_from_slice(&[1u8, 2, 3, 4], GuestPtr::new((end - 4, 4)))
        .unwrap();
    assert_eq!(
        guest
            .as_slice_mut(GuestPtr::new((0, end)))
            .unwrap()
            .unwrap()
            .len(),
        full_len
    );
    guest.write(GuestPtr::new(end - 4), 42u32).unwrap();
    assert_eq!(guest.read::<u32>(GuestPtr::new(end - 4)).unwrap(), 42);
    assert!(guest.write(GuestPtr::new(end - 3), 42u32).is_err());
    assert!(guest.as_slice_mut(GuestPtr::new((end, 1))).is_err());
    assert!(
        guest
            .as_slice_mut(GuestPtr::new((u32::MAX, u32::MAX)))
            .is_err()
    );
}
