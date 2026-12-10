#![allow(dead_code, unused_imports)]
//! Comparison of real original/candidate generator output using real Wiggle.
mod original { include!(concat!(env!("WIGGLE_REVIEW_GENERATED_ROOT"), "/generated-original/flags.rs")); }
mod candidate { include!(concat!(env!("WIGGLE_REVIEW_GENERATED_ROOT"), "/generated-candidate/flags.rs")); }
macro_rules! unary_snapshot {
    ($flag_type:path, $word:ty, $bits:expr) => {{
        type F = $flag_type;
        let f = F::from_bits_retain($bits);
        for flag in <F as wiggle::bitflags::Flags>::FLAGS {
            let bits = flag.value().bits();
            assert_eq!(f.contains(*flag.value()), $bits & bits == bits);
        }
        fn traits<
            T: Copy
                + Clone
                + Eq
                + Send
                + Sync
                + Unpin
                + std::panic::UnwindSafe
                + std::panic::RefUnwindSafe
                + wiggle::bitflags::Flags<Bits = $word>,
        >() {
        }
        traits::<F>();
        let _: F = f.clone();
        let _: wiggle::bitflags::iter::Iter<F> = f.iter();
        let _: wiggle::bitflags::iter::IterNames<F> = f.iter_names();
        let mut names = f.iter_names();
        let named: Vec<_> = names.by_ref().map(|(n, v)| (n, v.bits())).collect();
        let remaining = names.remaining().bits();
        let flags: Vec<_> = <F as wiggle::bitflags::Flags>::FLAGS
            .iter()
            .map(|v| (v.name(), v.value().bits()))
            .collect();
        let mut parser_output = String::new();
        wiggle::bitflags::parser::to_writer(&f, &mut parser_output).unwrap();
        let mut truncated = String::new();
        wiggle::bitflags::parser::to_writer_truncate(&f, &mut truncated).unwrap();
        let mut strict = String::new();
        wiggle::bitflags::parser::to_writer_strict(&f, &mut strict).unwrap();
        format!(
            "{:?}",
            (
                (format!("{}", f), format!("{:#}", f)),
                (
                    f.bits(),
                    F::from_bits($bits).map(|v| v.bits()),
                    F::from_bits_truncate($bits).bits(),
                    f.is_empty(),
                    f.is_all(),
                    f.complement().bits(),
                    (!f).bits(),
                    f == F::empty()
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
                    <F as wiggle::bitflags::Flags>::bits(&f),
                    <F as wiggle::bitflags::Flags>::all().bits(),
                    <F as wiggle::bitflags::Flags>::from_bits($bits).map(|v| v.bits()),
                    <F as wiggle::bitflags::Flags>::from_bits_retain($bits).bits(),
                    <F as wiggle::bitflags::Flags>::iter(&f)
                        .map(|v| v.bits())
                        .collect::<Vec<_>>()
                )
            )
        )
    }};
}

macro_rules! binary_snapshot {
    ($flag_type:path, $a:expr, $b:expr) => {{
        type F = $flag_type;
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
                <F as wiggle::bitflags::Flags>::union(a, b).bits(),
                <F as wiggle::bitflags::Flags>::difference(a, b).bits(),
            ],
        )
    }};
}

macro_rules! parse_snapshot {
    ($flag_type:path, $text:expr) => {{
        type F = $flag_type;
        (
            F::from_name($text).map(|v| v.bits()),
            wiggle::bitflags::parser::from_str::<F>($text)
                .map(|v| v.bits())
                .map_err(|e| e.to_string()),
            wiggle::bitflags::parser::from_str_truncate::<F>($text)
                .map(|v| v.bits())
                .map_err(|e| e.to_string()),
            wiggle::bitflags::parser::from_str_strict::<F>($text)
                .map(|v| v.bits())
                .map_err(|e| e.to_string()),
        )
    }};
}

include!("../../checks.rs");
api_const!(original::p0_rights::Rights, u64, i64, 536870911u64);
api_const!(candidate::p0_rights::Rights, u64, i64, 536870911u64);
api_const!(original::p0_fdflags::Fdflags, u16, i32, 31u16);
api_const!(candidate::p0_fdflags::Fdflags, u16, i32, 31u16);
api_const!(original::p0_fstflags::Fstflags, u16, i32, 15u16);
api_const!(candidate::p0_fstflags::Fstflags, u16, i32, 15u16);
api_const!(original::p0_lookupflags::Lookupflags, u32, i32, 1u32);
api_const!(candidate::p0_lookupflags::Lookupflags, u32, i32, 1u32);
api_const!(original::p0_oflags::Oflags, u16, i32, 15u16);
api_const!(candidate::p0_oflags::Oflags, u16, i32, 15u16);
api_const!(original::p0_eventrwflags::Eventrwflags, u16, i32, 1u16);
api_const!(candidate::p0_eventrwflags::Eventrwflags, u16, i32, 1u16);
api_const!(original::p0_subclockflags::Subclockflags, u16, i32, 1u16);
api_const!(candidate::p0_subclockflags::Subclockflags, u16, i32, 1u16);
api_const!(original::p0_riflags::Riflags, u16, i32, 3u16);
api_const!(candidate::p0_riflags::Riflags, u16, i32, 3u16);
api_const!(original::p0_roflags::Roflags, u16, i32, 1u16);
api_const!(candidate::p0_roflags::Roflags, u16, i32, 1u16);
api_const!(original::p0_sdflags::Sdflags, u8, i32, 3u8);
api_const!(candidate::p0_sdflags::Sdflags, u8, i32, 3u8);
api_const!(original::p1_rights::Rights, u64, i64, 1073741823u64);
api_const!(candidate::p1_rights::Rights, u64, i64, 1073741823u64);
api_const!(original::p1_fdflags::Fdflags, u16, i32, 31u16);
api_const!(candidate::p1_fdflags::Fdflags, u16, i32, 31u16);
api_const!(original::p1_fstflags::Fstflags, u16, i32, 15u16);
api_const!(candidate::p1_fstflags::Fstflags, u16, i32, 15u16);
api_const!(original::p1_lookupflags::Lookupflags, u32, i32, 1u32);
api_const!(candidate::p1_lookupflags::Lookupflags, u32, i32, 1u32);
api_const!(original::p1_oflags::Oflags, u16, i32, 15u16);
api_const!(candidate::p1_oflags::Oflags, u16, i32, 15u16);
api_const!(original::p1_eventrwflags::Eventrwflags, u16, i32, 1u16);
api_const!(candidate::p1_eventrwflags::Eventrwflags, u16, i32, 1u16);
api_const!(original::p1_subclockflags::Subclockflags, u16, i32, 1u16);
api_const!(candidate::p1_subclockflags::Subclockflags, u16, i32, 1u16);
api_const!(original::p1_riflags::Riflags, u16, i32, 3u16);
api_const!(candidate::p1_riflags::Riflags, u16, i32, 3u16);
api_const!(original::p1_roflags::Roflags, u16, i32, 1u16);
api_const!(candidate::p1_roflags::Roflags, u16, i32, 1u16);
api_const!(original::p1_sdflags::Sdflags, u8, i32, 3u8);
api_const!(candidate::p1_sdflags::Sdflags, u8, i32, 3u8);
api_const!(original::testtypes_rights::Rights, u64, i64, 536870911u64);
api_const!(candidate::testtypes_rights::Rights, u64, i64, 536870911u64);
api_const!(original::testtypes_fdflags::Fdflags, u16, i32, 31u16);
api_const!(candidate::testtypes_fdflags::Fdflags, u16, i32, 31u16);
api_const!(original::testtypes_fstflags::Fstflags, u16, i32, 15u16);
api_const!(candidate::testtypes_fstflags::Fstflags, u16, i32, 15u16);
api_const!(original::testtypes_lookupflags::Lookupflags, u32, i32, 1u32);
api_const!(candidate::testtypes_lookupflags::Lookupflags, u32, i32, 1u32);
api_const!(original::testtypes_oflags::Oflags, u16, i32, 15u16);
api_const!(candidate::testtypes_oflags::Oflags, u16, i32, 15u16);
api_const!(original::testtypes_eventrwflags::Eventrwflags, u16, i32, 1u16);
api_const!(candidate::testtypes_eventrwflags::Eventrwflags, u16, i32, 1u16);
api_const!(original::testtypes_subclockflags::Subclockflags, u16, i32, 1u16);
api_const!(candidate::testtypes_subclockflags::Subclockflags, u16, i32, 1u16);
api_const!(original::testtypes_riflags::Riflags, u16, i32, 3u16);
api_const!(candidate::testtypes_riflags::Riflags, u16, i32, 3u16);
api_const!(original::testtypes_roflags::Roflags, u16, i32, 1u16);
api_const!(candidate::testtypes_roflags::Roflags, u16, i32, 1u16);
api_const!(original::testtypes_sdflags::Sdflags, u8, i32, 3u8);
api_const!(candidate::testtypes_sdflags::Sdflags, u8, i32, 3u8);
api_const!(original::testflags_car_config::CarConfig, u8, i32, 7u8);
api_const!(candidate::testflags_car_config::CarConfig, u8, i32, 7u8);
api_const!(original::boundary_empty_u8::EmptyU8, u8, i32, 0u8);
api_const!(candidate::boundary_empty_u8::EmptyU8, u8, i32, 0u8);
api_const!(original::boundary_sample_u8::SampleU8, u8, i32, 7u8);
api_const!(candidate::boundary_sample_u8::SampleU8, u8, i32, 7u8);
api_const!(original::boundary_full_u8::FullU8, u8, i32, 255u8);
api_const!(candidate::boundary_full_u8::FullU8, u8, i32, 255u8);
api_const!(original::boundary_empty_u16::EmptyU16, u16, i32, 0u16);
api_const!(candidate::boundary_empty_u16::EmptyU16, u16, i32, 0u16);
api_const!(original::boundary_sample_u16::SampleU16, u16, i32, 7u16);
api_const!(candidate::boundary_sample_u16::SampleU16, u16, i32, 7u16);
api_const!(original::boundary_full_u16::FullU16, u16, i32, 65535u16);
api_const!(candidate::boundary_full_u16::FullU16, u16, i32, 65535u16);
api_const!(original::boundary_empty_u32::EmptyU32, u32, i32, 0u32);
api_const!(candidate::boundary_empty_u32::EmptyU32, u32, i32, 0u32);
api_const!(original::boundary_sample_u32::SampleU32, u32, i32, 7u32);
api_const!(candidate::boundary_sample_u32::SampleU32, u32, i32, 7u32);
api_const!(original::boundary_full_u32::FullU32, u32, i32, 4294967295u32);
api_const!(candidate::boundary_full_u32::FullU32, u32, i32, 4294967295u32);
api_const!(original::boundary_empty_u64::EmptyU64, u64, i64, 0u64);
api_const!(candidate::boundary_empty_u64::EmptyU64, u64, i64, 0u64);
api_const!(original::boundary_sample_u64::SampleU64, u64, i64, 7u64);
api_const!(candidate::boundary_sample_u64::SampleU64, u64, i64, 7u64);
api_const!(original::boundary_full_u64::FullU64, u64, i64, 18446744073709551615u64);
api_const!(candidate::boundary_full_u64::FullU64, u64, i64, 18446744073709551615u64);
api_const!(original::boundary_option::Option, u8, i32, 7u8);
api_const!(candidate::boundary_option::Option, u8, i32, 7u8);
api_const!(original::boundary_flags_debug::FlagsDebug, u16, i32, 7u16);
api_const!(candidate::boundary_flags_debug::FlagsDebug, u16, i32, 7u16);
api_const!(original::boundary_self_::Self_, u32, i32, 7u32);
api_const!(candidate::boundary_self_::Self_, u32, i32, 7u32);
api_const!(original::boundary_extend::Extend, u64, i64, 7u64);
api_const!(candidate::boundary_extend::Extend, u64, i64, 7u64);
api_const!(original::boundary_flags::Flags, u16, i32, 7u16);
api_const!(candidate::boundary_flags::Flags, u16, i32, 7u16);

fn main() {
    check_pair!(original::p0_rights::Rights, candidate::p0_rights::Rights, u64, i64, 536870911u64, "p0_rights");
    check_pair!(original::p0_fdflags::Fdflags, candidate::p0_fdflags::Fdflags, u16, i32, 31u16, "p0_fdflags");
    check_pair!(original::p0_fstflags::Fstflags, candidate::p0_fstflags::Fstflags, u16, i32, 15u16, "p0_fstflags");
    check_pair!(original::p0_lookupflags::Lookupflags, candidate::p0_lookupflags::Lookupflags, u32, i32, 1u32, "p0_lookupflags");
    check_pair!(original::p0_oflags::Oflags, candidate::p0_oflags::Oflags, u16, i32, 15u16, "p0_oflags");
    check_pair!(original::p0_eventrwflags::Eventrwflags, candidate::p0_eventrwflags::Eventrwflags, u16, i32, 1u16, "p0_eventrwflags");
    check_pair!(original::p0_subclockflags::Subclockflags, candidate::p0_subclockflags::Subclockflags, u16, i32, 1u16, "p0_subclockflags");
    check_pair!(original::p0_riflags::Riflags, candidate::p0_riflags::Riflags, u16, i32, 3u16, "p0_riflags");
    check_pair!(original::p0_roflags::Roflags, candidate::p0_roflags::Roflags, u16, i32, 1u16, "p0_roflags");
    check_pair!(original::p0_sdflags::Sdflags, candidate::p0_sdflags::Sdflags, u8, i32, 3u8, "p0_sdflags");
    check_pair!(original::p1_rights::Rights, candidate::p1_rights::Rights, u64, i64, 1073741823u64, "p1_rights");
    check_pair!(original::p1_fdflags::Fdflags, candidate::p1_fdflags::Fdflags, u16, i32, 31u16, "p1_fdflags");
    check_pair!(original::p1_fstflags::Fstflags, candidate::p1_fstflags::Fstflags, u16, i32, 15u16, "p1_fstflags");
    check_pair!(original::p1_lookupflags::Lookupflags, candidate::p1_lookupflags::Lookupflags, u32, i32, 1u32, "p1_lookupflags");
    check_pair!(original::p1_oflags::Oflags, candidate::p1_oflags::Oflags, u16, i32, 15u16, "p1_oflags");
    check_pair!(original::p1_eventrwflags::Eventrwflags, candidate::p1_eventrwflags::Eventrwflags, u16, i32, 1u16, "p1_eventrwflags");
    check_pair!(original::p1_subclockflags::Subclockflags, candidate::p1_subclockflags::Subclockflags, u16, i32, 1u16, "p1_subclockflags");
    check_pair!(original::p1_riflags::Riflags, candidate::p1_riflags::Riflags, u16, i32, 3u16, "p1_riflags");
    check_pair!(original::p1_roflags::Roflags, candidate::p1_roflags::Roflags, u16, i32, 1u16, "p1_roflags");
    check_pair!(original::p1_sdflags::Sdflags, candidate::p1_sdflags::Sdflags, u8, i32, 3u8, "p1_sdflags");
    check_pair!(original::testtypes_rights::Rights, candidate::testtypes_rights::Rights, u64, i64, 536870911u64, "testtypes_rights");
    check_pair!(original::testtypes_fdflags::Fdflags, candidate::testtypes_fdflags::Fdflags, u16, i32, 31u16, "testtypes_fdflags");
    check_pair!(original::testtypes_fstflags::Fstflags, candidate::testtypes_fstflags::Fstflags, u16, i32, 15u16, "testtypes_fstflags");
    check_pair!(original::testtypes_lookupflags::Lookupflags, candidate::testtypes_lookupflags::Lookupflags, u32, i32, 1u32, "testtypes_lookupflags");
    check_pair!(original::testtypes_oflags::Oflags, candidate::testtypes_oflags::Oflags, u16, i32, 15u16, "testtypes_oflags");
    check_pair!(original::testtypes_eventrwflags::Eventrwflags, candidate::testtypes_eventrwflags::Eventrwflags, u16, i32, 1u16, "testtypes_eventrwflags");
    check_pair!(original::testtypes_subclockflags::Subclockflags, candidate::testtypes_subclockflags::Subclockflags, u16, i32, 1u16, "testtypes_subclockflags");
    check_pair!(original::testtypes_riflags::Riflags, candidate::testtypes_riflags::Riflags, u16, i32, 3u16, "testtypes_riflags");
    check_pair!(original::testtypes_roflags::Roflags, candidate::testtypes_roflags::Roflags, u16, i32, 1u16, "testtypes_roflags");
    check_pair!(original::testtypes_sdflags::Sdflags, candidate::testtypes_sdflags::Sdflags, u8, i32, 3u8, "testtypes_sdflags");
    check_pair!(original::testflags_car_config::CarConfig, candidate::testflags_car_config::CarConfig, u8, i32, 7u8, "testflags_car_config");
    check_pair!(original::boundary_empty_u8::EmptyU8, candidate::boundary_empty_u8::EmptyU8, u8, i32, 0u8, "boundary_empty_u8");
    check_pair!(original::boundary_sample_u8::SampleU8, candidate::boundary_sample_u8::SampleU8, u8, i32, 7u8, "boundary_sample_u8");
    check_pair!(original::boundary_full_u8::FullU8, candidate::boundary_full_u8::FullU8, u8, i32, 255u8, "boundary_full_u8");
    check_pair!(original::boundary_empty_u16::EmptyU16, candidate::boundary_empty_u16::EmptyU16, u16, i32, 0u16, "boundary_empty_u16");
    check_pair!(original::boundary_sample_u16::SampleU16, candidate::boundary_sample_u16::SampleU16, u16, i32, 7u16, "boundary_sample_u16");
    check_pair!(original::boundary_full_u16::FullU16, candidate::boundary_full_u16::FullU16, u16, i32, 65535u16, "boundary_full_u16");
    check_pair!(original::boundary_empty_u32::EmptyU32, candidate::boundary_empty_u32::EmptyU32, u32, i32, 0u32, "boundary_empty_u32");
    check_pair!(original::boundary_sample_u32::SampleU32, candidate::boundary_sample_u32::SampleU32, u32, i32, 7u32, "boundary_sample_u32");
    check_pair!(original::boundary_full_u32::FullU32, candidate::boundary_full_u32::FullU32, u32, i32, 4294967295u32, "boundary_full_u32");
    check_pair!(original::boundary_empty_u64::EmptyU64, candidate::boundary_empty_u64::EmptyU64, u64, i64, 0u64, "boundary_empty_u64");
    check_pair!(original::boundary_sample_u64::SampleU64, candidate::boundary_sample_u64::SampleU64, u64, i64, 7u64, "boundary_sample_u64");
    check_pair!(original::boundary_full_u64::FullU64, candidate::boundary_full_u64::FullU64, u64, i64, 18446744073709551615u64, "boundary_full_u64");
    check_pair!(original::boundary_option::Option, candidate::boundary_option::Option, u8, i32, 7u8, "boundary_option");
    check_pair!(original::boundary_flags_debug::FlagsDebug, candidate::boundary_flags_debug::FlagsDebug, u16, i32, 7u16, "boundary_flags_debug");
    check_pair!(original::boundary_self_::Self_, candidate::boundary_self_::Self_, u32, i32, 7u32, "boundary_self_");
    check_pair!(original::boundary_extend::Extend, candidate::boundary_extend::Extend, u64, i64, 7u64, "boundary_extend");
    check_pair!(original::boundary_flags::Flags, candidate::boundary_flags::Flags, u16, i32, 7u16, "boundary_flags");
    assert_eq!(format!("{}", original::testflags_car_config::CarConfig::from_bits_retain(5)), "CarConfig(CarConfig(AUTOMATIC | SUV) (0x5))");
    assert_eq!(format!("{}", candidate::testflags_car_config::CarConfig::from_bits_retain(5)), "CarConfig(CarConfig(AUTOMATIC | SUV) (0x5))");
    assert!(original::boundary_full_u64::FullU64::try_from(u64::MAX).is_ok());
    assert!(candidate::boundary_full_u64::FullU64::try_from(u64::MAX).is_ok());
    assert!(original::boundary_full_u64::FullU64::try_from(-1i64).is_err());
    assert!(candidate::boundary_full_u64::FullU64::try_from(-1i64).is_err());
    println!("PASS: all 48 real generated definitions; public API/constness, conversions, formatting, and guest memory checks");
}
