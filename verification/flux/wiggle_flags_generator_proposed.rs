// UNAPPLIED REVIEW SOURCE. Replaces only generate/src/types/flags.rs.
use crate::names;

use proc_macro2::{Literal, TokenStream};
use quote::quote;

pub(super) fn define_flags(
    name: &witx::Id,
    repr: witx::IntRepr,
    record: &witx::RecordDatatype,
) -> TokenStream {
    let ident = names::type_(&name);
    let abi_repr = names::wasm_type(repr.into());
    let repr = super::int_repr_tokens(repr);

    let mut names_ = vec![];
    let mut values_ = vec![];
    for (i, member) in record.members.iter().enumerate() {
        let name = names::flag_member(&member.name);
        let value_token = Literal::usize_unsuffixed(1 << i);
        names_.push(name);
        values_.push(value_token);
    }

    quote! {
        #[derive(Copy, Clone, PartialEq, Eq)]
        pub struct #ident(#repr);

        impl #ident {
            #(pub const #names_: Self = Self(#values_);)*

            /// Return an empty set of flags.
            #[inline]
            pub const fn empty() -> Self {
                Self(0)
            }

            /// Return all known flags.
            #[inline]
            pub const fn all() -> Self {
                Self(0 #(| #values_)*)
            }

            /// Return the bits, including any unknown bits.
            #[inline]
            pub const fn bits(&self) -> #repr {
                self.0
            }

            /// Return None if any unknown bits are set.
            #[inline]
            pub const fn from_bits(bits: #repr) -> ::core::option::Option<Self> {
                if bits & !Self::all().0 == 0 {
                    ::core::option::Option::Some(Self(bits))
                } else {
                    ::core::option::Option::None
                }
            }

            /// Remove unknown bits.
            #[inline]
            pub const fn from_bits_truncate(bits: #repr) -> Self {
                Self(bits & Self::all().0)
            }

            /// Preserve all bits, including unknown bits.
            #[inline]
            pub const fn from_bits_retain(bits: #repr) -> Self {
                Self(bits)
            }

            /// Look up a flag by its exact flag name.
            #[inline]
            pub fn from_name(name: &str) -> ::core::option::Option<Self> {
                match name {
                    #(::core::stringify!(#names_) => ::core::option::Option::Some(Self::#names_),)*
                    _ => ::core::option::Option::None,
                }
            }

            #[inline]
            pub const fn is_empty(&self) -> bool {
                self.0 == 0
            }

            #[inline]
            pub const fn is_all(&self) -> bool {
                self.0 | Self::all().0 == self.0
            }

            #[inline]
            pub const fn intersects(&self, other: Self) -> bool {
                self.0 & other.0 != 0
            }

            #[inline]
            pub const fn contains(&self, other: Self) -> bool {
                self.0 & other.0 == other.0
            }

            #[inline]
            pub fn insert(&mut self, other: Self) {
                self.0 |= other.0;
            }

            #[inline]
            pub fn remove(&mut self, other: Self) {
                self.0 &= !other.0;
            }

            #[inline]
            pub fn toggle(&mut self, other: Self) {
                self.0 ^= other.0;
            }

            #[inline]
            pub fn set(&mut self, other: Self, value: bool) {
                if value {
                    self.insert(other);
                } else {
                    self.remove(other);
                }
            }

            #[inline]
            #[must_use]
            pub const fn intersection(self, other: Self) -> Self {
                Self(self.0 & other.0)
            }

            #[inline]
            #[must_use]
            pub const fn union(self, other: Self) -> Self {
                Self(self.0 | other.0)
            }

            /// Remove every bit in other, including its unknown bits.
            #[inline]
            #[must_use]
            pub const fn difference(self, other: Self) -> Self {
                Self(self.0 & !other.0)
            }

            #[inline]
            #[must_use]
            pub const fn symmetric_difference(self, other: Self) -> Self {
                Self(self.0 ^ other.0)
            }

            /// Complement only the known flags.
            #[inline]
            #[must_use]
            pub const fn complement(self) -> Self {
                Self::from_bits_truncate(!self.0)
            }

            /// Yield named flags in definition order, then any remaining unknown bits.
            #[inline]
            pub const fn iter(&self) -> wiggle::bitflags::iter::Iter<Self> {
                wiggle::bitflags::iter::Iter::__private_const_new(<Self as wiggle::bitflags::Flags>::FLAGS, *self, *self)
            }

            /// Yield contained named flags in definition order.
            #[inline]
            pub const fn iter_names(&self) -> wiggle::bitflags::iter::IterNames<Self> {
                wiggle::bitflags::iter::IterNames::__private_const_new(
                    <Self as wiggle::bitflags::Flags>::FLAGS,
                    *self,
                    *self,
                )
            }
        }

        impl wiggle::bitflags::Flags for #ident {
            const FLAGS: &'static [wiggle::bitflags::Flag<Self>] = &[
                #(wiggle::bitflags::Flag::new(::core::stringify!(#names_), Self::#names_),)*
            ];
            type Bits = #repr;
            fn bits(&self) -> #repr {
                self.0
            }
            fn from_bits_retain(bits: #repr) -> Self {
                Self(bits)
            }
        }

        impl ::core::fmt::Debug for #ident {
            fn fmt(&self, f: &mut ::core::fmt::Formatter<'_>) -> ::core::fmt::Result {
                // Preserve the macro's tuple Debug, including alternate formatting.
                struct __WiggleFlagsDebug(#ident);
                impl ::core::fmt::Debug for __WiggleFlagsDebug {
                    fn fmt(&self, f: &mut ::core::fmt::Formatter<'_>) -> ::core::fmt::Result {
                        if self.0.is_empty() {
                            f.write_str("0x0")
                        } else {
                            wiggle::bitflags::parser::to_writer(&self.0, f)
                        }
                    }
                }
                f.debug_tuple(::core::stringify!(#ident)).field(&__WiggleFlagsDebug(*self)).finish()
            }
        }

        impl ::core::fmt::Binary for #ident {
            fn fmt(&self, f: &mut ::core::fmt::Formatter<'_>) -> ::core::fmt::Result {
                ::core::fmt::Binary::fmt(&self.0, f)
            }
        }
        impl ::core::fmt::Octal for #ident {
            fn fmt(&self, f: &mut ::core::fmt::Formatter<'_>) -> ::core::fmt::Result {
                ::core::fmt::Octal::fmt(&self.0, f)
            }
        }
        impl ::core::fmt::LowerHex for #ident {
            fn fmt(&self, f: &mut ::core::fmt::Formatter<'_>) -> ::core::fmt::Result {
                ::core::fmt::LowerHex::fmt(&self.0, f)
            }
        }
        impl ::core::fmt::UpperHex for #ident {
            fn fmt(&self, f: &mut ::core::fmt::Formatter<'_>) -> ::core::fmt::Result {
                ::core::fmt::UpperHex::fmt(&self.0, f)
            }
        }
        impl ::core::ops::BitOr for #ident {
            type Output = Self;
            #[inline]
            fn bitor(self, other: Self) -> Self {
                self.union(other)
            }
        }
        impl ::core::ops::BitOrAssign for #ident {
            #[inline]
            fn bitor_assign(&mut self, other: Self) {
                self.insert(other);
            }
        }
        impl ::core::ops::BitXor for #ident {
            type Output = Self;
            #[inline]
            fn bitxor(self, other: Self) -> Self {
                self.symmetric_difference(other)
            }
        }
        impl ::core::ops::BitXorAssign for #ident {
            #[inline]
            fn bitxor_assign(&mut self, other: Self) {
                self.toggle(other);
            }
        }
        impl ::core::ops::BitAnd for #ident {
            type Output = Self;
            #[inline]
            fn bitand(self, other: Self) -> Self {
                self.intersection(other)
            }
        }
        impl ::core::ops::BitAndAssign for #ident {
            #[inline]
            fn bitand_assign(&mut self, other: Self) {
                *self = self.intersection(other);
            }
        }
        impl ::core::ops::Sub for #ident {
            type Output = Self;
            #[inline]
            fn sub(self, other: Self) -> Self {
                self.difference(other)
            }
        }
        impl ::core::ops::SubAssign for #ident {
            #[inline]
            fn sub_assign(&mut self, other: Self) {
                self.remove(other);
            }
        }
        impl ::core::ops::Not for #ident {
            type Output = Self;
            #[inline]
            fn not(self) -> Self {
                self.complement()
            }
        }
        impl ::core::iter::Extend<Self> for #ident {
            fn extend<T: ::core::iter::IntoIterator<Item = Self>>(&mut self, iterator: T) {
                for item in iterator {
                    self.insert(item);
                }
            }
        }
        impl ::core::iter::FromIterator<Self> for #ident {
            fn from_iter<T: ::core::iter::IntoIterator<Item = Self>>(iterator: T) -> Self {
                let mut result = Self::empty();
                result.extend(iterator);
                result
            }
        }
        impl ::core::iter::IntoIterator for #ident {
            type Item = Self;
            type IntoIter = wiggle::bitflags::iter::Iter<Self>;
            fn into_iter(self) -> Self::IntoIter {
                self.iter()
            }
        }

        impl ::std::fmt::Display for #ident {
            fn fmt(&self, f: &mut ::std::fmt::Formatter<'_>) -> ::std::fmt::Result {
                f.write_str(stringify!(#ident))?;
                f.write_str("(")?;
                ::std::fmt::Debug::fmt(self, f)?;
                f.write_str(" (0x")?;
                ::std::fmt::LowerHex::fmt(&self.bits(), f)?;
                f.write_str("))")?;
                Ok(())
            }
        }

        impl TryFrom<#repr> for #ident {
            type Error = wiggle::GuestError;
            #[inline]
            fn try_from(value: #repr) -> Result<Self, wiggle::GuestError> {
                #ident::from_bits(value)
                    .ok_or(wiggle::GuestError::InvalidFlagValue(stringify!(#ident)))
            }
        }

        impl TryFrom<#abi_repr> for #ident {
            type Error = wiggle::GuestError;
            #[inline]
            fn try_from(value: #abi_repr) -> Result<Self, wiggle::GuestError> {
                #ident::try_from(#repr::try_from(value)?)
            }
        }

        impl From<#ident> for #repr {
            #[inline]
            fn from(e: #ident) -> #repr {
                e.bits()
            }
        }

        impl wiggle::GuestType for #ident {
            #[inline]
            fn guest_size() -> u32 {
                #repr::guest_size()
            }

            #[inline]
            fn guest_align() -> usize {
                #repr::guest_align()
            }

            fn read(mem: &wiggle::GuestMemory, location: wiggle::GuestPtr<#ident>) -> Result<#ident, wiggle::GuestError> {
                use std::convert::TryFrom;
                let reprval = #repr::read(mem, location.cast())?;
                let value = #ident::try_from(reprval)?;
                Ok(value)
            }

            fn write(mem: &mut wiggle::GuestMemory, location: wiggle::GuestPtr<#ident>, val: Self) -> Result<(), wiggle::GuestError> {
                let val: #repr = #repr::from(val);
                #repr::write(mem, location.cast(), val)
            }
        }
    }
}
