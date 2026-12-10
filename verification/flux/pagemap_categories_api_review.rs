//! Standalone ordinary-Rust comparison; no Flux proof is claimed.
mod original {
    use std::fmt;
    bitflags::bitflags! {
        /// Categories that can be filtered with [`PageMapScan`]
        #[derive(Copy, Clone, PartialEq, Eq)]
        #[repr(transparent)]
        pub struct Categories: u64 {
            /// The page has asynchronous write-protection enabled.
            const WPALLOWED = 1 << 0;
            /// The page has been written to from the time it was write protected.
            const WRITTEN = 1 << 1;
            /// The page is file backed.
            const FILE = 1 << 2;
            /// The page is present in the memory.
            const PRESENT = 1 << 3;
            /// The page is swapped.
            const SWAPPED = 1 << 4;
            /// The page has zero PFN.
            const PFNZERO = 1 << 5;
            /// The page is THP or Hugetlb backed.
            const HUGE = 1 << 6;
            // NB: I don't know what this is and I can't find documentation for
            // it, it's just included here for complete-ness with the API that
            // `PAGEMAP_SCAN` provides.
            const SOFT_DIRTY = 1 << 7;
        }
    }
    impl fmt::Debug for Categories {
        fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
            bitflags::parser::to_writer(self, f)
        }
    }

    impl fmt::Display for Categories {
        fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
            bitflags::parser::to_writer(self, f)
        }
    }
}
mod proposed {
    use std::fmt;
    include!("pagemap_categories_proposed.rs");
    impl fmt::Debug for Categories {
        fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
            bitflags::parser::to_writer(self, f)
        }
    }

    impl fmt::Display for Categories {
        fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
            bitflags::parser::to_writer(self, f)
        }
    }
}

macro_rules! const_api {
    ($module:ident) => {
        const _: () = {
            use $module::Categories as F;
            assert!(core::mem::size_of::<F>() == 8);
            assert!(core::mem::align_of::<F>() == core::mem::align_of::<u64>());
            assert!(F::all().bits() == 255);
            assert!(F::from_bits(255).is_some());
            assert!(F::from_bits(256).is_none());
            assert!(F::from_bits_truncate(u64::MAX).bits() == 255);
            assert!(F::from_bits_retain(u64::MAX).bits() == u64::MAX);
            assert!(F::from_bits_retain(1 << 63).complement().bits() == 255);
            let _: bitflags::iter::Iter<F> = F::all().iter();
            let _: bitflags::iter::IterNames<F> = F::all().iter_names();
            match F::WPALLOWED {
                F::WPALLOWED => (),
                _ => panic!("pattern"),
            }
            assert!(F::WPALLOWED.bits() == 1 << 0);
            assert!(F::WRITTEN.bits() == 1 << 1);
            assert!(F::FILE.bits() == 1 << 2);
            assert!(F::PRESENT.bits() == 1 << 3);
            assert!(F::SWAPPED.bits() == 1 << 4);
            assert!(F::PFNZERO.bits() == 1 << 5);
            assert!(F::HUGE.bits() == 1 << 6);
            assert!(F::SOFT_DIRTY.bits() == 1 << 7);
        };
    };
}
const_api!(original);
const_api!(proposed);

macro_rules! unary_snapshot {
    ($module:ident, $bits:expr) => {{
        use $module::Categories as F;
        let f = F::from_bits_retain($bits);
        fn traits<
            T: Copy
                + Clone
                + Eq
                + Send
                + Sync
                + Unpin
                + std::panic::UnwindSafe
                + std::panic::RefUnwindSafe
                + bitflags::Flags<Bits = u64>,
        >() {
        }
        traits::<F>();
        let _: F = f.clone();
        let display = format!("{}", f);
        let _: bitflags::iter::Iter<F> = f.iter();
        let _: bitflags::iter::IterNames<F> = f.iter_names();
        let mut names = f.iter_names();
        let named: Vec<_> = names.by_ref().map(|(n, v)| (n, v.bits())).collect();
        let remaining = names.remaining().bits();
        let flags: Vec<_> = <F as bitflags::Flags>::FLAGS
            .iter()
            .map(|v| (v.name(), v.value().bits()))
            .collect();
        let mut parser_output = String::new();
        bitflags::parser::to_writer(&f, &mut parser_output).unwrap();
        let mut truncated = String::new();
        bitflags::parser::to_writer_truncate(&f, &mut truncated).unwrap();
        let mut strict = String::new();
        bitflags::parser::to_writer_strict(&f, &mut strict).unwrap();
        format!(
            "{:?}",
            (
                (
                    f.bits(),
                    F::from_bits($bits).map(|v| v.bits()),
                    F::from_bits_truncate($bits).bits(),
                    f.is_empty(),
                    f.is_all(),
                    f.complement().bits(),
                    (!f).bits(),
                    f == F::WPALLOWED
                ),
                (
                    format!("{:?}", f),
                    format!("{:#?}", f),
                    format!("{:>24?}", f),
                    format!("{:b}", f),
                    format!("{:#064b}", f),
                    format!("{:o}", f),
                    format!("{:#024o}", f),
                    format!("{:x}", f),
                    format!("{:#018x}", f),
                    format!("{:X}", f),
                    format!("{:#018X}", f)
                ),
                (
                    f.iter().map(|v| v.bits()).collect::<Vec<_>>(),
                    named,
                    remaining,
                    f.into_iter().collect::<F>().bits(),
                    flags
                ),
                (parser_output, truncated, strict, display),
                (
                    <F as bitflags::Flags>::bits(&f),
                    <F as bitflags::Flags>::all().bits(),
                    <F as bitflags::Flags>::from_bits($bits).map(|v| v.bits()),
                    <F as bitflags::Flags>::from_bits_retain($bits).bits(),
                    <F as bitflags::Flags>::iter(&f)
                        .map(|v| v.bits())
                        .collect::<Vec<_>>()
                )
            )
        )
    }};
}

macro_rules! binary_snapshot {
    ($module:ident, $a:expr, $b:expr) => {{
        use $module::Categories as F;
        let a = F::from_bits_retain($a);
        let b = F::from_bits_retain($b);
        let mut insert = a;
        insert.insert(b);
        let mut remove = a;
        remove.remove(b);
        let mut toggle = a;
        toggle.toggle(b);
        let mut set_true = a;
        set_true.set(b, true);
        let mut set_false = a;
        set_false.set(b, false);
        let mut or_assign = a;
        or_assign |= b;
        let mut and_assign = a;
        and_assign &= b;
        let mut xor_assign = a;
        xor_assign ^= b;
        let mut sub_assign = a;
        sub_assign -= b;
        let mut extended = a;
        extended.extend([b]);
        (
            a.contains(b),
            a.intersects(b),
            a == b,
            [
                a.intersection(b).bits(),
                a.union(b).bits(),
                a.difference(b).bits(),
                a.symmetric_difference(b).bits(),
                (a | b).bits(),
                (a & b).bits(),
                (a ^ b).bits(),
                (a - b).bits(),
                insert.bits(),
                remove.bits(),
                toggle.bits(),
                set_true.bits(),
                set_false.bits(),
                or_assign.bits(),
                and_assign.bits(),
                xor_assign.bits(),
                sub_assign.bits(),
                extended.bits(),
                [a, b].into_iter().collect::<F>().bits(),
                <F as bitflags::Flags>::union(a, b).bits(),
                <F as bitflags::Flags>::difference(a, b).bits(),
            ],
        )
    }};
}

macro_rules! parse_snapshot {
    ($module:ident, $text:expr) => {{
        use $module::Categories as F;
        (
            F::from_name($text).map(|v| v.bits()),
            bitflags::parser::from_str::<F>($text)
                .map(|v| v.bits())
                .map_err(|e| e.to_string()),
            bitflags::parser::from_str_truncate::<F>($text)
                .map(|v| v.bits())
                .map_err(|e| e.to_string()),
            bitflags::parser::from_str_strict::<F>($text)
                .map(|v| v.bits())
                .map_err(|e| e.to_string()),
        )
    }};
}

fn main() {
    let mut values: Vec<u64> = (0..512).collect();
    for shift in 0..u64::BITS {
        let bit = 1u64 << shift;
        values.extend([bit, bit | 255, !bit]);
    }
    values.extend([u64::MAX, u64::MAX - 1, u64::MAX / 3, u64::MAX / 3 * 2]);
    values.sort();
    values.dedup();
    for &a in &values {
        assert_eq!(
            unary_snapshot!(original, a),
            unary_snapshot!(proposed, a),
            "unary {a:#x}"
        );
        for &b in &values {
            assert_eq!(
                binary_snapshot!(original, a, b),
                binary_snapshot!(proposed, a, b),
                "binary {a:#x} {b:#x}"
            );
        }
    }
    let names = [
        "FILE",
        "PRESENT",
        "SWAPPED",
        "PFNZERO",
        "HUGE",
        "SOFT_DIRTY",
        "WPALLOWED | SOFT_DIRTY",
        "",
        "WPALLOWED",
        "WRITTEN",
        "read",
        "WPALLOWED | WRITTEN",
        " READ ",
        "WPALLOWED|0x4",
        "0x0",
        "0x4",
        "0xffffffff",
        "MISSING",
        "WPALLOWED||WRITTEN",
        "|",
        "0xgg",
    ];
    for text in names {
        assert_eq!(
            parse_snapshot!(original, text),
            parse_snapshot!(proposed, text),
            "parse {text}"
        );
    }
    println!(
        "PASS: {}-bit u64; {} raw values; {} ordered pairs; {} text cases; const API and traits compiled",
        u64::BITS,
        values.len(),
        values.len() * values.len(),
        names.len()
    );
}
