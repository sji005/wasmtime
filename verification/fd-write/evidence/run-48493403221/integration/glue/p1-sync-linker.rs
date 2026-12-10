            linker.func_wrap("wasi_snapshot_preview1", "fd_write",
                    move
                        |mut caller: wiggle::wasmtime_crate::Caller<'_, T>,
                        arg0: i32, arg1: i32, arg2: i32, arg3: i32|
                        -> wiggle::error::Result<i32>
                        {
                            let result =
                                async {
                                    let export = caller.get_export("memory");
                                    let fuel =
                                        wiggle::wasmtime_crate::AsContextMut::as_context_mut(&mut caller).hostcall_fuel();
                                    let (mut mem, ctx) =
                                        match &export {
                                            Some(wiggle::wasmtime_crate::Extern::Memory(m)) => {
                                                let (mem, ctx) =
                                                    m.data_ranges_and_store_data_mut(&mut caller);
                                                let ctx = get_cx(ctx);
                                                ctx.set_hostcall_fuel(fuel);
                                                (wiggle::GuestMemory::Ranges(mem), ctx)
                                            }
                                            Some(wiggle::wasmtime_crate::Extern::SharedMemory(m)) => {
                                                let ctx = get_cx(caller.data_mut());
                                                ctx.set_hostcall_fuel(fuel);
                                                (wiggle::GuestMemory::Shared(m.data()), ctx)
                                            }
                                            _ => {
                                                return ::wasmtime_internal_core::error::macros::Err(::wasmtime_internal_core::error::Error::from_format_args(format_args!("missing required memory export")));
                                            }
                                        };
                                    Ok(<i32>::from(super::wasi_snapshot_preview1::fd_write(ctx,
                                                        &mut mem, arg0, arg1, arg2, arg3).await?))
                                };
                            in_tokio(result)?
                        })?;
