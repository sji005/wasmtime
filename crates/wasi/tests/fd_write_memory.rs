//! Concrete boundary regressions through the original generated P1 binding.
//! These tests do not establish a universal fd_write memory-isolation proof.

#![cfg(feature = "p1")]

use wasmtime::{Engine, Linker, Module, Result, Store};
use wasmtime_wasi::p1::add_to_linker_sync;
use wasmtime_wasi::p2::pipe::MemoryOutputPipe;
use wasmtime_wasi::{FsPerms, WasiCtxBuilder};

const PAGE: usize = 65536;
const OUTPUT: usize = 16;
const SENTINEL: u8 = 0xa5;

fn fd_write_module(engine: &Engine) -> Result<Module> {
    Module::new(
        engine,
        r#"
        (module
            (import "wasi_snapshot_preview1" "fd_write"
                (func $fd_write (param i32 i32 i32 i32) (result i32)))
            (import "wasi_snapshot_preview1" "path_open"
                (func $path_open (param i32 i32 i32 i32 i32 i64 i64 i32 i32) (result i32)))
            (memory (export "memory") 1)
            (func (export "write") (param i32 i32 i32 i32) (result i32)
                local.get 0 local.get 1 local.get 2 local.get 3 call $fd_write)
            (func (export "open") (param i32 i32 i32 i32) (result i32)
                (call $path_open (i32.const 3) (i32.const 0) (local.get 0)
                    (local.get 1) (i32.const 0)
                    (i64.const 64) ;; rights::fd_write
                    (i64.const 0) (local.get 2) (local.get 3))))
        "#,
    )
}

fn ciovec(bytes: &mut [u8], at: usize, base: u32, len: u32) {
    bytes[at..at + 4].copy_from_slice(&base.to_le_bytes());
    bytes[at + 4..at + 8].copy_from_slice(&len.to_le_bytes());
}

#[test]
fn fd_write_stdio_metadata_payload_and_result_boundaries() -> Result<()> {
    let engine = Engine::default();
    let module = fd_write_module(&engine)?;
    let mut linker = Linker::new(&engine);
    add_to_linker_sync(&mut linker, |ctx| ctx)?;

    for fd in [1u32, 2] {
        for (name, array, count, output, bad_payload, trap, emitted) in [
            ("exact fit", 0, 2, OUTPUT, false, false, true),
            (
                "truncated metadata",
                PAGE - 4,
                1,
                OUTPUT,
                false,
                true,
                false,
            ),
            ("invalid payload", 0, 2, OUTPUT, true, true, false),
            ("invalid result after output", 0, 2, PAGE, false, true, true),
            ("result aliases payload", 0, 2, PAGE - 4, false, false, true),
            ("result aliases metadata", 0, 2, 0, false, false, true),
            ("all empty", 0, 1, OUTPUT, false, false, false),
        ] {
            let stdout = MemoryOutputPipe::new(PAGE);
            let stderr = MemoryOutputPipe::new(PAGE);
            let ctx = WasiCtxBuilder::new()
                .stdout(stdout.clone())
                .stderr(stderr.clone())
                .build_p1();
            let mut store = Store::new(&engine, ctx);
            let instance = linker.instantiate(&mut store, &module)?;
            let memory = instance.get_memory(&mut store, "memory").unwrap();
            let write =
                instance.get_typed_func::<(u32, u32, u32, u32), u32>(&mut store, "write")?;
            let mut expected = vec![SENTINEL; PAGE];
            // The first empty ciovec's unused payload lies beyond memory.
            ciovec(&mut expected, 0, (PAGE + 1) as u32, 0);
            let base = if bad_payload { PAGE - 1 } else { PAGE - 4 };
            ciovec(&mut expected, 8, base as u32, 4);
            expected[PAGE - 4..PAGE].copy_from_slice(b"wxyz");
            memory.write(&mut store, 0, &expected)?;
            let result = write.call(&mut store, (fd, array as u32, count, output as u32));
            if trap {
                assert!(result.is_err(), "fd {fd}, {name}: {result:?}");
            } else {
                assert_eq!(result?, 0, "fd {fd}, {name}");
                let n = if emitted { 4u32 } else { 0 };
                expected[output..output + 4].copy_from_slice(&n.to_le_bytes());
            }
            assert!(
                memory.data(&store) == expected.as_slice(),
                "fd {fd}, {name}: memory effects"
            );
            let sent = if emitted { &b"wxyz"[..] } else { &b""[..] };
            assert_eq!(stdout.contents().as_ref(), if fd == 1 { sent } else { b"" });
            assert_eq!(stderr.contents().as_ref(), if fd == 2 { sent } else { b"" });
        }
    }
    Ok(())
}

#[test]
fn fd_write_stdout_spans_multiple_chunks() -> Result<()> {
    let engine = Engine::default();
    let module = fd_write_module(&engine)?;
    let mut linker = Linker::new(&engine);
    add_to_linker_sync(&mut linker, |ctx| ctx)?;
    let stdout = MemoryOutputPipe::new(PAGE);
    let ctx = WasiCtxBuilder::new().stdout(stdout.clone()).build_p1();
    let mut store = Store::new(&engine, ctx);
    let instance = linker.instantiate(&mut store, &module)?;
    let memory = instance.get_memory(&mut store, "memory").unwrap();
    let write = instance.get_typed_func::<(u32, u32, u32, u32), u32>(&mut store, "write")?;
    let payload: Vec<u8> = (0..8193).map(|i| (i % 251) as u8).collect();
    let mut expected = vec![SENTINEL; PAGE];
    ciovec(&mut expected, 0, 32, payload.len() as u32);
    expected[32..32 + payload.len()].copy_from_slice(&payload);
    memory.write(&mut store, 0, &expected)?;
    assert_eq!(write.call(&mut store, (1, 0, 1, OUTPUT as u32))?, 0);
    expected[OUTPUT..OUTPUT + 4].copy_from_slice(&(payload.len() as u32).to_le_bytes());
    assert!(memory.data(&store) == expected.as_slice());
    assert_eq!(stdout.contents().as_ref(), payload.as_slice());
    Ok(())
}

#[test]
fn fd_write_direct_worker_and_append_boundaries() -> Result<()> {
    let engine = Engine::default();
    let module = fd_write_module(&engine)?;
    let mut linker = Linker::new(&engine);
    add_to_linker_sync(&mut linker, |ctx| ctx)?;
    for allow_blocking in [true, false] {
        for append in [false, true] {
            for (name, output, bad_payload, trap, emitted) in [
                ("normal", OUTPUT, false, false, true),
                ("result aliases payload", PAGE - 4, false, false, true),
                ("invalid result after output", PAGE, false, true, true),
                ("invalid payload", OUTPUT, true, true, false),
            ] {
                let temp = tempfile::tempdir()?;
                let file = "payload";
                std::fs::write(temp.path().join(file), b"old")?;
                let ctx = WasiCtxBuilder::new()
                    .allow_blocking_current_thread(allow_blocking)
                    .preopened_dir(temp.path(), ".", FsPerms::ReadWrite)?
                    .build_p1();
                let mut store = Store::new(&engine, ctx);
                let instance = linker.instantiate(&mut store, &module)?;
                let memory = instance.get_memory(&mut store, "memory").unwrap();
                let open =
                    instance.get_typed_func::<(u32, u32, u32, u32), u32>(&mut store, "open")?;
                let write =
                    instance.get_typed_func::<(u32, u32, u32, u32), u32>(&mut store, "write")?;
                let mut expected = vec![SENTINEL; PAGE];
                expected[32..32 + file.len()].copy_from_slice(file.as_bytes());
                let base = if bad_payload { PAGE - 1 } else { PAGE - 4 };
                ciovec(&mut expected, 0, base as u32, 4);
                expected[PAGE - 4..PAGE].copy_from_slice(b"wxyz");
                memory.write(&mut store, 0, &expected)?;
                let flags = if append { 1 } else { 0 }; // fdflags::APPEND
                assert_eq!(
                    open.call(&mut store, (32, file.len() as u32, flags, OUTPUT as u32))?,
                    0
                );
                let fd =
                    u32::from_le_bytes(memory.data(&store)[OUTPUT..OUTPUT + 4].try_into().unwrap());
                expected[OUTPUT..OUTPUT + 4].copy_from_slice(&fd.to_le_bytes());
                let result = write.call(&mut store, (fd, 0, 1, output as u32));
                if trap {
                    assert!(
                        result.is_err(),
                        "allow_blocking={allow_blocking}, append={append}, {name}: {result:?}"
                    );
                } else {
                    assert_eq!(
                        result?, 0,
                        "allow_blocking={allow_blocking}, append={append}, {name}"
                    );
                    expected[output..output + 4].copy_from_slice(&4u32.to_le_bytes());
                }
                assert!(
                    memory.data(&store) == expected.as_slice(),
                    "allow_blocking={allow_blocking}, append={append}, {name}"
                );
                assert_eq!(
                    std::fs::read(temp.path().join(file))?,
                    if !emitted {
                        &b"old"[..]
                    } else if append {
                        &b"oldwxyz"[..]
                    } else {
                        &b"wxyz"[..]
                    },
                    "allow_blocking={allow_blocking}, append={append}, {name}"
                );
            }
        }
    }
    Ok(())
}

#[test]
fn fd_write_m1_metadata_fuel_and_result_ordering() -> Result<()> {
    // Errno discriminants from witx/p1/typenames.witx.
    const BADF: u32 = 8;
    const NOMEM: u32 = 48;
    let engine = Engine::default();
    let module = fd_write_module(&engine)?;
    let mut linker = Linker::new(&engine);
    add_to_linker_sync(&mut linker, |ctx| ctx)?;

    // None means a trap; Some is the returned errno. Each case gets fresh
    // memory and pipes. Whole-memory comparisons include the result sentinel.
    for (name, fd, array, count, output, fuel, first_len, errno, emitted) in [
        (
            "misaligned metadata",
            1,
            1,
            1,
            16,
            usize::MAX,
            4,
            None,
            false,
        ),
        (
            "metadata near address limit",
            1,
            u32::MAX - 3,
            2,
            16,
            usize::MAX,
            4,
            None,
            false,
        ),
        (
            "zero count skips metadata",
            1,
            u32::MAX,
            0,
            16,
            usize::MAX,
            4,
            Some(0),
            false,
        ),
        (
            "zero count still validates result",
            1,
            u32::MAX,
            0,
            PAGE as u32,
            usize::MAX,
            4,
            None,
            false,
        ),
        (
            "result exact fit",
            1,
            0,
            1,
            (PAGE - 4) as u32,
            usize::MAX,
            4,
            Some(0),
            true,
        ),
        (
            "misaligned result follows output",
            1,
            0,
            1,
            17,
            usize::MAX,
            4,
            None,
            true,
        ),
        (
            "first nonempty skips later metadata",
            1,
            (PAGE - 8) as u32,
            2,
            16,
            usize::MAX,
            4,
            Some(0),
            true,
        ),
        (
            "empty entry reaches later metadata",
            1,
            (PAGE - 8) as u32,
            2,
            16,
            usize::MAX,
            0,
            None,
            false,
        ),
        (
            "bad fd precedes payload validation",
            99,
            0,
            1,
            16,
            usize::MAX,
            4,
            Some(BADF),
            false,
        ),
        (
            "metadata precedes bad fd",
            99,
            (PAGE - 4) as u32,
            1,
            16,
            usize::MAX,
            4,
            None,
            false,
        ),
        (
            "metadata fuel precedes pointers",
            1,
            u32::MAX,
            1,
            PAGE as u32,
            7,
            4,
            Some(NOMEM),
            false,
        ),
        (
            "payload fuel precedes output pointer",
            1,
            0,
            1,
            PAGE as u32,
            8,
            4,
            Some(NOMEM),
            false,
        ),
        (
            "exact metadata and payload fuel",
            1,
            0,
            1,
            16,
            12,
            4,
            Some(0),
            true,
        ),
        (
            "bad fd skips invalid result store",
            99,
            0,
            1,
            PAGE as u32,
            usize::MAX,
            4,
            Some(BADF),
            false,
        ),
    ] {
        let stdout = MemoryOutputPipe::new(PAGE);
        let ctx = WasiCtxBuilder::new().stdout(stdout.clone()).build_p1();
        let mut store = Store::new(&engine, ctx);
        store.set_hostcall_fuel(fuel);
        let instance = linker.instantiate(&mut store, &module)?;
        let memory = instance.get_memory(&mut store, "memory").unwrap();
        let write = instance.get_typed_func::<(u32, u32, u32, u32), u32>(&mut store, "write")?;
        let mut expected = vec![SENTINEL; PAGE];
        let metadata = if array == (PAGE - 8) as u32 {
            PAGE - 8
        } else {
            0
        };
        let payload = if fd == 99 { (PAGE + 1) as u32 } else { 64 };
        ciovec(&mut expected, metadata, payload, first_len);
        expected[64..68].copy_from_slice(b"m1ok");
        memory.write(&mut store, 0, &expected)?;
        let result = write.call(&mut store, (fd, array, count, output));
        match errno {
            None => assert!(result.is_err(), "{name}: {result:?}"),
            Some(errno) => {
                assert_eq!(result?, errno, "{name}");
                if errno == 0 {
                    let written = if emitted { 4u32 } else { 0 };
                    expected[output as usize..output as usize + 4]
                        .copy_from_slice(&written.to_le_bytes());
                }
            }
        }
        assert!(
            memory.data(&store) == expected.as_slice(),
            "{name}: memory effects"
        );
        assert_eq!(
            stdout.contents().as_ref(),
            if emitted { &b"m1ok"[..] } else { b"" },
            "{name}"
        );
    }
    Ok(())
}
