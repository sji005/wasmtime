// UNAPPLIED REVIEW SOURCE. Replaces only the PathFlags macro in filesystem.rs.
/// Flags determining the method of how paths are resolved.
#[derive(Copy, Clone, PartialEq, Eq)]
pub(crate) struct PathFlags(usize);

impl PathFlags {
    /// This directory can be read, for example its entries can be iterated
    /// over and files can be opened.
    pub const SYMLINK_FOLLOW: Self = Self(0b1);

    /// Return an empty set of path flags.
    #[inline]
    pub const fn empty() -> Self {
        Self(0)
    }

    /// Return all known path flags.
    #[inline]
    pub const fn all() -> Self {
        Self(Self::SYMLINK_FOLLOW.0)
    }

    /// Return the bits, including any unknown bits.
    #[inline]
    pub const fn bits(&self) -> usize {
        self.0
    }

    /// Return None if any unknown bits are set.
    #[inline]
    pub const fn from_bits(bits: usize) -> Option<Self> {
        if bits & !Self::all().0 == 0 {
            Some(Self(bits))
        } else {
            None
        }
    }

    /// Remove unknown bits.
    #[inline]
    pub const fn from_bits_truncate(bits: usize) -> Self {
        Self(bits & Self::all().0)
    }

    /// Preserve all bits, including unknown bits.
    #[inline]
    pub const fn from_bits_retain(bits: usize) -> Self {
        Self(bits)
    }

    /// Look up a path flag by its exact flag name.
    #[inline]
    pub fn from_name(name: &str) -> Option<Self> {
        match name {
            "SYMLINK_FOLLOW" => Some(Self::SYMLINK_FOLLOW),
            _ => None,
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

    /// Complement only the known path flags.
    #[inline]
    #[must_use]
    pub const fn complement(self) -> Self {
        Self::from_bits_truncate(!self.0)
    }

    /// Yield named flags in definition order, then any remaining unknown bits.
    #[inline]
    pub const fn iter(&self) -> bitflags::iter::Iter<Self> {
        bitflags::iter::Iter::__private_const_new(<Self as bitflags::Flags>::FLAGS, *self, *self)
    }

    /// Yield contained named flags in definition order.
    #[inline]
    pub const fn iter_names(&self) -> bitflags::iter::IterNames<Self> {
        bitflags::iter::IterNames::__private_const_new(
            <Self as bitflags::Flags>::FLAGS,
            *self,
            *self,
        )
    }
}

impl bitflags::Flags for PathFlags {
    const FLAGS: &'static [bitflags::Flag<Self>] =
        &[bitflags::Flag::new("SYMLINK_FOLLOW", Self::SYMLINK_FOLLOW)];
    type Bits = usize;
    fn bits(&self) -> usize {
        self.0
    }
    fn from_bits_retain(bits: usize) -> Self {
        Self(bits)
    }
}

impl std::fmt::Debug for PathFlags {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        // Preserve the macro's tuple Debug, including alternate formatting.
        struct FlagsDebug(PathFlags);
        impl std::fmt::Debug for FlagsDebug {
            fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
                if self.0.is_empty() {
                    write!(f, "{:#x}", 0usize)
                } else {
                    bitflags::parser::to_writer(&self.0, f)
                }
            }
        }
        f.debug_tuple("PathFlags")
            .field(&FlagsDebug(*self))
            .finish()
    }
}

impl std::fmt::Binary for PathFlags {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::Binary::fmt(&self.0, f)
    }
}
impl std::fmt::Octal for PathFlags {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::Octal::fmt(&self.0, f)
    }
}
impl std::fmt::LowerHex for PathFlags {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::LowerHex::fmt(&self.0, f)
    }
}
impl std::fmt::UpperHex for PathFlags {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::UpperHex::fmt(&self.0, f)
    }
}
impl std::ops::BitOr for PathFlags {
    type Output = Self;
    #[inline]
    fn bitor(self, other: Self) -> Self {
        self.union(other)
    }
}
impl std::ops::BitOrAssign for PathFlags {
    #[inline]
    fn bitor_assign(&mut self, other: Self) {
        self.insert(other);
    }
}
impl std::ops::BitXor for PathFlags {
    type Output = Self;
    #[inline]
    fn bitxor(self, other: Self) -> Self {
        self.symmetric_difference(other)
    }
}
impl std::ops::BitXorAssign for PathFlags {
    #[inline]
    fn bitxor_assign(&mut self, other: Self) {
        self.toggle(other);
    }
}
impl std::ops::BitAnd for PathFlags {
    type Output = Self;
    #[inline]
    fn bitand(self, other: Self) -> Self {
        self.intersection(other)
    }
}
impl std::ops::BitAndAssign for PathFlags {
    #[inline]
    fn bitand_assign(&mut self, other: Self) {
        *self = self.intersection(other);
    }
}
impl std::ops::Sub for PathFlags {
    type Output = Self;
    #[inline]
    fn sub(self, other: Self) -> Self {
        self.difference(other)
    }
}
impl std::ops::SubAssign for PathFlags {
    #[inline]
    fn sub_assign(&mut self, other: Self) {
        self.remove(other);
    }
}
impl std::ops::Not for PathFlags {
    type Output = Self;
    #[inline]
    fn not(self) -> Self {
        self.complement()
    }
}
impl Extend<Self> for PathFlags {
    fn extend<T: IntoIterator<Item = Self>>(&mut self, iterator: T) {
        for item in iterator {
            self.insert(item);
        }
    }
}
impl FromIterator<Self> for PathFlags {
    fn from_iter<T: IntoIterator<Item = Self>>(iterator: T) -> Self {
        let mut result = Self::empty();
        result.extend(iterator);
        result
    }
}
impl IntoIterator for PathFlags {
    type Item = Self;
    type IntoIter = bitflags::iter::Iter<Self>;
    fn into_iter(self) -> Self::IntoIter {
        self.iter()
    }
}
