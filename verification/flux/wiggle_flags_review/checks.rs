// Ordinary-Rust compatibility checks; no Flux proof is claimed.
fn raw_values(width: u32, known: u128) -> Vec<u128> {
    let max = (1u128 << width) - 1;
    let mut values: Vec<_> = (0..=max.min(255)).collect();
    values.extend([known, max, max - 1, max / 3, max / 3 * 2]);
    for shift in 0..width {
        let bit = 1u128 << shift;
        values.extend([bit, bit | known, max ^ bit]);
    }
    values.sort();
    values.dedup();
    values
}

macro_rules! api_const {
    ($ty:path, $word:ty, $abi:ty, $known:expr) => {
        const _: () = {
            type F = $ty;
            let a = F::from_bits_retain(1);
            let b = F::from_bits_retain(2);
            assert!(F::empty().is_empty());
            assert!(F::all().bits() == $known && F::all().is_all());
            assert!(F::from_bits($known).is_some());
            assert!(F::from_bits(<$word>::MAX).is_some() == ($known == <$word>::MAX));
            assert!(F::from_bits_truncate(<$word>::MAX).bits() == $known);
            assert!(F::from_bits_retain(<$word>::MAX).bits() == <$word>::MAX);
            assert!(a.contains(a) && a.intersects(a));
            assert!(a.intersection(b).bits() == 0);
            assert!(a.union(b).bits() == 3);
            assert!(a.difference(b).bits() == 1);
            assert!(a.symmetric_difference(b).bits() == 3);
            assert!(a.complement().bits() == ((!1 as $word) & $known));
            let _: wiggle::bitflags::iter::Iter<F> = a.iter();
            let _: wiggle::bitflags::iter::IterNames<F> = a.iter_names();
            const EMPTY: F = F::empty();
            match EMPTY { EMPTY => (), _ => panic!("structural pattern lost") }
        };
    };
}

macro_rules! guest_read {
    ($ty:path, $word:ty, $value:expr, $offset:expr, $shared:expr) => {{
        type F = $ty;
        let mut backing = [const { std::cell::UnsafeCell::new(0xa5a5a5a5a5a5a5a5u64) }; 16];
        // The backing is live, initialized and aligned for every tested width.
        let bytes = unsafe { std::slice::from_raw_parts_mut(backing.as_mut_ptr().cast::<u8>(), 128) };
        let start = $offset as usize;
        let raw = ($value as $word).to_le_bytes();
        if start.checked_add(raw.len()).is_some_and(|end| end <= bytes.len()) {
            bytes[start..start + raw.len()].copy_from_slice(&raw);
        }
        let before = bytes.to_vec();
        let result = {
            let memory = if $shared {
                // Exclusive test-owned backing, no concurrent accesses; the
                // shared view ends before bytes are inspected again.
                wiggle::GuestMemory::Shared(unsafe {
                    std::slice::from_raw_parts(bytes.as_mut_ptr().cast::<std::cell::UnsafeCell<u8>>(), bytes.len())
                })
            } else { wiggle::GuestMemory::Unshared(&mut *bytes) };
            memory.read(wiggle::GuestPtr::<F>::new($offset))
                .map(|v| v.bits() as u128).map_err(|e| format!("{e:?}"))
        };
        assert_eq!(bytes, before, "read modified guest bytes");
        result
    }};
}

macro_rules! guest_write {
    ($ty:path, $word:ty, $value:expr, $offset:expr, $shared:expr) => {{
        type F = $ty;
        let mut backing = [const { std::cell::UnsafeCell::new(0xa5a5a5a5a5a5a5a5u64) }; 16];
        let bytes = unsafe { std::slice::from_raw_parts_mut(backing.as_mut_ptr().cast::<u8>(), 128) };
        let before = bytes.to_vec();
        let result = {
            let mut memory = if $shared {
                wiggle::GuestMemory::Shared(unsafe {
                    std::slice::from_raw_parts(bytes.as_mut_ptr().cast::<std::cell::UnsafeCell<u8>>(), bytes.len())
                })
            } else { wiggle::GuestMemory::Unshared(&mut *bytes) };
            memory.write(wiggle::GuestPtr::<F>::new($offset), F::from_bits_retain($value as $word))
                .map_err(|e| format!("{e:?}"))
        };
        let mut expected = before;
        if result.is_ok() {
            let raw = ($value as $word).to_le_bytes();
            expected[$offset as usize..$offset as usize + raw.len()].copy_from_slice(&raw);
        }
        assert_eq!(bytes, expected, "write changed bytes outside its primitive footprint");
        (result, bytes.to_vec())
    }};
}

macro_rules! check_pair {
    ($old:path, $new:path, $word:ty, $abi:ty, $known:expr, $label:literal) => {{
        type A = $old;
        type B = $new;
        fn bounds<T>() where T: Copy + Clone + Eq + Send + Sync + Unpin
            + std::panic::UnwindSafe + std::panic::RefUnwindSafe
            + std::fmt::Debug + std::fmt::Display + std::fmt::Binary + std::fmt::Octal
            + std::fmt::LowerHex + std::fmt::UpperHex + wiggle::GuestType
            + wiggle::bitflags::Flags<Bits=$word>
            + TryFrom<$word, Error=wiggle::GuestError> + TryFrom<$abi, Error=wiggle::GuestError>
            + Into<$word> + std::ops::BitOr<Output=T> + std::ops::BitAnd<Output=T>
            + std::ops::BitXor<Output=T> + std::ops::Sub<Output=T> + std::ops::Not<Output=T>
            + Extend<T> + FromIterator<T> + IntoIterator<Item=T> {}
        bounds::<A>(); bounds::<B>();
        let _: fn(&str) -> Option<A> = A::from_name;
        let _: fn(&str) -> Option<B> = B::from_name;
        assert_eq!(std::mem::size_of::<A>(), std::mem::size_of::<B>());
        assert_eq!(std::mem::align_of::<A>(), std::mem::align_of::<B>());
        assert_eq!(<A as wiggle::GuestType>::guest_size(), <$word as wiggle::GuestType>::guest_size());
        assert_eq!(<A as wiggle::GuestType>::guest_size(), <B as wiggle::GuestType>::guest_size());
        assert_eq!(<A as wiggle::GuestType>::guest_align(), <B as wiggle::GuestType>::guest_align());
        let values = raw_values(<$word>::BITS, $known as u128);
        let mut guest_cases = 0usize;
        let mut text_cases = 0usize;
        let mut abi_cases = 0usize;
        for &raw in &values {
            let value = raw as $word;
            assert_eq!(unary_snapshot!($old, $word, value), unary_snapshot!($new, $word, value), "{} unary {raw:#x}", $label);
            let a = A::try_from(value).map(|v| v.bits()).map_err(|e| format!("{e:?}"));
            let b = B::try_from(value).map(|v| v.bits()).map_err(|e| format!("{e:?}"));
            assert_eq!(a, b, "{} primitive conversion {raw:#x}", $label);
            let a: $word = A::from_bits_retain(value).into();
            let b: $word = B::from_bits_retain(value).into();
            assert_eq!((a, b), (value, value));
            for &other in &values {
                assert_eq!(binary_snapshot!($old, value, other as $word), binary_snapshot!($new, value, other as $word), "{} binary {raw:#x} {other:#x}", $label);
            }
            let width = std::mem::size_of::<$word>() as u32;
            let offsets = [0u32, width, 1, 128-width, 129-width, 128, u32::MAX];
            for offset in offsets {
                for shared in [false, true] {
                    assert_eq!(guest_read!($old, $word, value, offset, shared), guest_read!($new, $word, value, offset, shared), "{} guest read {raw:#x} at {offset}, shared={shared}", $label);
                    assert_eq!(guest_write!($old, $word, value, offset, shared), guest_write!($new, $word, value, offset, shared), "{} guest write {raw:#x} at {offset}, shared={shared}", $label);
                    guest_cases += 2;
                }
            }
        }
        let mut abi_values = vec![<$abi>::MIN, -1, 0, 1, <$abi>::MAX];
        for &raw in &values {
            if let Ok(v) = <$abi>::try_from(raw) { abi_values.push(v); }
        }
        if let Ok(v) = <$abi>::try_from(<$word>::MAX as u128 + 1) { abi_values.push(v); }
        abi_values.sort(); abi_values.dedup();
        for value in abi_values {
            let a = A::try_from(value).map(|v| v.bits()).map_err(|e| format!("{e:?}"));
            let b = B::try_from(value).map(|v| v.bits()).map_err(|e| format!("{e:?}"));
            assert_eq!(a, b, "{} signed ABI {value}", $label);
            abi_cases += 1;
        }
        let mut texts = ["", "0x0", "0xffffffffffffffff", "MISSING", "|", "0xgg"].into_iter().map(str::to_owned).collect::<Vec<_>>();
        for flag in <A as wiggle::bitflags::Flags>::FLAGS {
            texts.extend([flag.name().to_string(), flag.name().to_lowercase(), format!(" {} ", flag.name()), format!("{}|0x1", flag.name()), format!("{}||{}", flag.name(), flag.name())]);
        }
        texts.push(<A as wiggle::bitflags::Flags>::FLAGS.iter().map(|f| f.name()).collect::<Vec<_>>().join(" | "));
        for text in texts {
            assert_eq!(parse_snapshot!($old, &text), parse_snapshot!($new, &text), "{} parser {text}", $label);
            text_cases += 1;
        }
        println!("PASS\t{}\t{}\t{}\t{}\t{}\t{}", $label, values.len(), values.len()*values.len(), text_cases, abi_cases, guest_cases);
    }};
}
