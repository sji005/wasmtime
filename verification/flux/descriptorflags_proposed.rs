// UNAPPLIED REVIEW SOURCE. Replaces only the DescriptorFlags macro in filesystem.rs.
/// Descriptor flags.
///
/// Note: This was called `fdflags` in earlier versions of WASI.
#[derive(Copy, Clone, PartialEq, Eq)]
pub(crate) struct DescriptorFlags(usize);

impl DescriptorFlags {
    /// Read mode: Data can be read.
    pub const READ: Self = Self(0b1);
    /// Write mode: Data can be written to.
    pub const WRITE: Self = Self(0b10);
    /// Request that writes be performed according to synchronized I/O file
    /// integrity completion. The data stored in the file and the file's
    /// metadata are synchronized. This is similar to `O_SYNC` in POSIX.
    ///
    /// The precise semantics of this operation have not yet been defined for
    /// WASI. At this time, it should be interpreted as a request, and not a
    /// requirement.
    pub const FILE_INTEGRITY_SYNC: Self = Self(0b100);
    /// Request that writes be performed according to synchronized I/O data
    /// integrity completion. Only the data stored in the file is
    /// synchronized. This is similar to `O_DSYNC` in POSIX.
    ///
    /// The precise semantics of this operation have not yet been defined for
    /// WASI. At this time, it should be interpreted as a request, and not a
    /// requirement.
    pub const DATA_INTEGRITY_SYNC: Self = Self(0b1000);
    /// Requests that reads be performed at the same level of integrity
    /// requested for writes. This is similar to `O_RSYNC` in POSIX.
    ///
    /// The precise semantics of this operation have not yet been defined for
    /// WASI. At this time, it should be interpreted as a request, and not a
    /// requirement.
    pub const REQUESTED_WRITE_SYNC: Self = Self(0b10000);
    /// Mutating directories mode: Directory contents may be mutated.
    ///
    /// When this flag is unset on a descriptor, operations using the
    /// descriptor which would create, rename, delete, modify the data or
    /// metadata of filesystem objects, or obtain another handle which
    /// would permit any of those, shall fail with `error-code::read-only` if
    /// they would otherwise succeed.
    ///
    /// This may only be set on directories.
    pub const MUTATE_DIRECTORY: Self = Self(0b100000);

    /// Return an empty set of descriptor flags.
    #[inline]
    pub const fn empty() -> Self {
        Self(0)
    }

    /// Return all known descriptor flags.
    #[inline]
    pub const fn all() -> Self {
        Self(
            Self::READ.0
                | Self::WRITE.0
                | Self::FILE_INTEGRITY_SYNC.0
                | Self::DATA_INTEGRITY_SYNC.0
                | Self::REQUESTED_WRITE_SYNC.0
                | Self::MUTATE_DIRECTORY.0,
        )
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

    /// Look up a descriptor flag by its exact flag name.
    #[inline]
    pub fn from_name(name: &str) -> Option<Self> {
        match name {
            "READ" => Some(Self::READ),
            "WRITE" => Some(Self::WRITE),
            "FILE_INTEGRITY_SYNC" => Some(Self::FILE_INTEGRITY_SYNC),
            "DATA_INTEGRITY_SYNC" => Some(Self::DATA_INTEGRITY_SYNC),
            "REQUESTED_WRITE_SYNC" => Some(Self::REQUESTED_WRITE_SYNC),
            "MUTATE_DIRECTORY" => Some(Self::MUTATE_DIRECTORY),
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

    /// Complement only the known descriptor flags.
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

impl bitflags::Flags for DescriptorFlags {
    const FLAGS: &'static [bitflags::Flag<Self>] = &[
        bitflags::Flag::new("READ", Self::READ),
        bitflags::Flag::new("WRITE", Self::WRITE),
        bitflags::Flag::new("FILE_INTEGRITY_SYNC", Self::FILE_INTEGRITY_SYNC),
        bitflags::Flag::new("DATA_INTEGRITY_SYNC", Self::DATA_INTEGRITY_SYNC),
        bitflags::Flag::new("REQUESTED_WRITE_SYNC", Self::REQUESTED_WRITE_SYNC),
        bitflags::Flag::new("MUTATE_DIRECTORY", Self::MUTATE_DIRECTORY),
    ];
    type Bits = usize;
    fn bits(&self) -> usize {
        self.0
    }
    fn from_bits_retain(bits: usize) -> Self {
        Self(bits)
    }
}

impl std::fmt::Debug for DescriptorFlags {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        // Preserve the macro's tuple Debug, including alternate formatting.
        struct FlagsDebug(DescriptorFlags);
        impl std::fmt::Debug for FlagsDebug {
            fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
                if self.0.is_empty() {
                    write!(f, "{:#x}", 0usize)
                } else {
                    bitflags::parser::to_writer(&self.0, f)
                }
            }
        }
        f.debug_tuple("DescriptorFlags")
            .field(&FlagsDebug(*self))
            .finish()
    }
}

impl std::fmt::Binary for DescriptorFlags {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::Binary::fmt(&self.0, f)
    }
}
impl std::fmt::Octal for DescriptorFlags {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::Octal::fmt(&self.0, f)
    }
}
impl std::fmt::LowerHex for DescriptorFlags {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::LowerHex::fmt(&self.0, f)
    }
}
impl std::fmt::UpperHex for DescriptorFlags {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::UpperHex::fmt(&self.0, f)
    }
}
impl std::ops::BitOr for DescriptorFlags {
    type Output = Self;
    #[inline]
    fn bitor(self, other: Self) -> Self {
        self.union(other)
    }
}
impl std::ops::BitOrAssign for DescriptorFlags {
    #[inline]
    fn bitor_assign(&mut self, other: Self) {
        self.insert(other);
    }
}
impl std::ops::BitXor for DescriptorFlags {
    type Output = Self;
    #[inline]
    fn bitxor(self, other: Self) -> Self {
        self.symmetric_difference(other)
    }
}
impl std::ops::BitXorAssign for DescriptorFlags {
    #[inline]
    fn bitxor_assign(&mut self, other: Self) {
        self.toggle(other);
    }
}
impl std::ops::BitAnd for DescriptorFlags {
    type Output = Self;
    #[inline]
    fn bitand(self, other: Self) -> Self {
        self.intersection(other)
    }
}
impl std::ops::BitAndAssign for DescriptorFlags {
    #[inline]
    fn bitand_assign(&mut self, other: Self) {
        *self = self.intersection(other);
    }
}
impl std::ops::Sub for DescriptorFlags {
    type Output = Self;
    #[inline]
    fn sub(self, other: Self) -> Self {
        self.difference(other)
    }
}
impl std::ops::SubAssign for DescriptorFlags {
    #[inline]
    fn sub_assign(&mut self, other: Self) {
        self.remove(other);
    }
}
impl std::ops::Not for DescriptorFlags {
    type Output = Self;
    #[inline]
    fn not(self) -> Self {
        self.complement()
    }
}
impl Extend<Self> for DescriptorFlags {
    fn extend<T: IntoIterator<Item = Self>>(&mut self, iterator: T) {
        for item in iterator {
            self.insert(item);
        }
    }
}
impl FromIterator<Self> for DescriptorFlags {
    fn from_iter<T: IntoIterator<Item = Self>>(iterator: T) -> Self {
        let mut result = Self::empty();
        result.extend(iterator);
        result
    }
}
impl IntoIterator for DescriptorFlags {
    type Item = Self;
    type IntoIter = bitflags::iter::Iter<Self>;
    fn into_iter(self) -> Self::IntoIter {
        self.iter()
    }
}
