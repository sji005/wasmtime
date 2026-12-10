        impl wiggle::GuestType for Ciovec {
            #[inline]
            fn guest_size() -> u32 { 8u32 }
            #[inline]
            fn guest_align() -> usize { 4usize }
            fn read(mem: &wiggle::GuestMemory,
                location: wiggle::GuestPtr<Self>)
                -> Result<Self, wiggle::GuestError> {
                let buf =
                    <wiggle::GuestPtr<u8> as
                                wiggle::GuestType>::read(mem,
                            location.cast::<u8>().add(0u32)?.cast())?;
                let buf_len =
                    <Size as
                                wiggle::GuestType>::read(mem,
                            location.cast::<u8>().add(4u32)?.cast())?;
                Ok(Ciovec { buf, buf_len })
            }
            fn write(mem: &mut wiggle::GuestMemory,
                location: wiggle::GuestPtr<Self>, val: Self)
                -> Result<(), wiggle::GuestError> {
                wiggle::GuestType::write(mem,
                        location.cast::<u8>().add(0u32)?.cast(), val.buf)?;
                wiggle::GuestType::write(mem,
                        location.cast::<u8>().add(4u32)?.cast(), val.buf_len)?;
                Ok(())
            }
        }
