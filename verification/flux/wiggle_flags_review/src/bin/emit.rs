//! Ordinary-Rust review tool: run the real generator on WITX flag records.
use std::fmt::Write;
use std::path::PathBuf;

fn main() {
    let mut args = std::env::args().skip(1);
    let out = PathBuf::from(args.next().expect("output directory"));
    std::fs::create_dir_all(&out).unwrap();
    let mut generated = String::new();
    let mut inventory = String::new();
    for pair in args.collect::<Vec<_>>().chunks_exact(2) {
        let group = &pair[0];
        let input = PathBuf::from(&pair[1]);
        let doc = witx::load(&[input]).unwrap();
        for nt in doc.typenames() {
            let witx::TypeRef::Value(ty) = &nt.tref else { continue };
            let witx::Type::Record(record) = &**ty else { continue };
            let Some(repr) = record.bitflags_repr() else { continue };
            let bits = match repr {
                witx::IntRepr::U8 => 8,
                witx::IntRepr::U16 => 16,
                witx::IntRepr::U32 => 32,
                witx::IntRepr::U64 => 64,
            };
            let name = wiggle_generate::names::type_(&nt.name);
            let module = format!("{}_{}", group, wiggle_generate::names::module(&nt.name));
            let constants = record.members.iter().map(|m| wiggle_generate::names::flag_member(&m.name).to_string()).collect::<Vec<_>>();
            let tokens = wiggle_generate::define_datatype(&nt, None);
            writeln!(generated, "pub mod {module} {{ use wiggle::GuestType; {tokens} }}").unwrap();
            writeln!(inventory, "{module}\t{name}\tu{bits}\t{}\t{}", constants.len(), constants.join(",")).unwrap();
        }
    }
    std::fs::write(out.join("flags.rs"), generated).unwrap();
    std::fs::write(out.join("inventory.tsv"), inventory).unwrap();
}
