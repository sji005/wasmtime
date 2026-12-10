//! Standalone ordinary-Rust comparison; no Flux proof is claimed.
mod original {
    bitflags::bitflags! {
        /// Flags determining the method of how paths are resolved.
        #[derive(Copy, Clone, Debug, PartialEq, Eq)]
        pub(crate) struct PathFlags: usize {
            /// This directory can be read, for example its entries can be iterated
            /// over and files can be opened.
            const SYMLINK_FOLLOW = 0b1;
        }
    }
}
mod proposed {
    include!("pathflags_proposed.rs");
}

macro_rules! const_api {
    ($module:ident) => {
        const _: () = {
            use $module::PathFlags as F;
            let a = F::SYMLINK_FOLLOW;
            let b = F::empty();
            assert!(F::empty().is_empty());
            assert!(F::all().is_all());
            assert!(a.bits() == 1);
            assert!(F::from_bits(1).is_some());
            assert!(F::from_bits(2).is_none());
            assert!(F::from_bits_truncate(7).bits() == 1);
            assert!(F::from_bits_retain(7).bits() == 7);
            assert!(a.intersects(a));
            assert!(a.contains(b));
            assert!(a.intersection(b).bits() == 0);
            assert!(a.union(b).bits() == 1);
            assert!(a.difference(b).bits() == 1);
            assert!(a.symmetric_difference(b).bits() == 1);
            assert!(a.complement().bits() == 0);
            assert!(F::from_bits(usize::MAX).is_none());
            assert!(F::from_bits_retain(usize::MAX).bits() == usize::MAX);
            assert!(F::from_bits_truncate(usize::MAX).bits() == 1);
            assert!(F::from_bits_retain(usize::MAX).is_all());
            assert!(F::from_bits_retain(usize::MAX).difference(a).bits() == usize::MAX - 1);
            assert!(
                F::from_bits_retain(1 << (usize::BITS - 1))
                    .complement()
                    .bits()
                    == 1
            );
            let _: bitflags::iter::Iter<F> = a.iter();
            let _: bitflags::iter::IterNames<F> = a.iter_names();
            match a {
                F::SYMLINK_FOLLOW => (),
                _ => panic!("constant pattern changed"),
            }
            assert!(core::mem::size_of::<F>() == core::mem::size_of::<usize>());
            assert!(core::mem::align_of::<F>() == core::mem::align_of::<usize>());
        };
    };
}
const_api!(original);
const_api!(proposed);

macro_rules! unary_snapshot {
    ($module:ident, $bits:expr) => {{
        use $module::PathFlags as F;
        let f = F::from_bits_retain($bits);
        // Exact predicate used by the unchanged filesystem callers.
        assert_eq!(f.contains(F::SYMLINK_FOLLOW), $bits & 1 == 1);
        fn traits<
            T: Copy
                + Clone
                + Eq
                + Send
                + Sync
                + Unpin
                + std::panic::UnwindSafe
                + std::panic::RefUnwindSafe
                + bitflags::Flags<Bits = usize>,
        >() {
        }
        traits::<F>();
        let _: F = f.clone();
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
                    f == F::SYMLINK_FOLLOW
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
                (parser_output, truncated, strict),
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
        use $module::PathFlags as F;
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
        use $module::PathFlags as F;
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
    let mut values: Vec<usize> = (0..256).collect();
    for shift in 0..usize::BITS {
        let bit = 1usize << shift;
        values.extend([bit, bit | 3, !bit]);
    }
    values.extend([
        usize::MAX,
        usize::MAX - 1,
        usize::MAX / 3,
        usize::MAX / 3 * 2,
    ]);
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
        "",
        "SYMLINK_FOLLOW",
        "symlink_follow",
        " SYMLINK_FOLLOW ",
        "SYMLINK_FOLLOW|0x2",
        "SYMLINK_FOLLOW | SYMLINK_FOLLOW",
        "0x0",
        "0x2",
        "0xffffffff",
        "MISSING",
        "SYMLINK_FOLLOW||0x2",
        "|",
        "0xgg",
        "READ",
        "WRITE",
    ];
    for text in names {
        assert_eq!(
            parse_snapshot!(original, text),
            parse_snapshot!(proposed, text),
            "parse {text}"
        );
    }
    println!(
        "PASS: {}-bit usize; {} raw values; {} ordered pairs; {} text cases; const API and traits compiled",
        usize::BITS,
        values.len(),
        values.len() * values.len(),
        names.len()
    );
}
