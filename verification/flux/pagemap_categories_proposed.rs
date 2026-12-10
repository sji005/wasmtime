// COMPARISON SOURCE. Matches the concrete Categories implementation in pagemap.rs.
/// Categories that can be filtered with [`PageMapScan`].
#[derive(Copy, Clone, PartialEq, Eq)]
#[repr(transparent)]
pub struct Categories(u64);

impl Categories {
    /// The page has asynchronous write-protection enabled.
    pub const WPALLOWED: Self = Self(1 << 0);
    /// The page has been written to from the time it was write protected.
    pub const WRITTEN: Self = Self(1 << 1);
    /// The page is file backed.
    pub const FILE: Self = Self(1 << 2);
    /// The page is present in the memory.
    pub const PRESENT: Self = Self(1 << 3);
    /// The page is swapped.
    pub const SWAPPED: Self = Self(1 << 4);
    /// The page has zero PFN.
    pub const PFNZERO: Self = Self(1 << 5);
    /// The page is THP or Hugetlb backed.
    pub const HUGE: Self = Self(1 << 6);
    // NB: I don't know what this is and I can't find documentation for
    // it, it's just included here for complete-ness with the API that
    // `PAGEMAP_SCAN` provides.
    pub const SOFT_DIRTY: Self = Self(1 << 7);

    /// Return an empty set of categories.
    #[inline]
    pub const fn empty() -> Self {
        Self(0)
    }

    /// Return all known categories.
    #[inline]
    pub const fn all() -> Self {
        Self(
            Self::WPALLOWED.0
                | Self::WRITTEN.0
                | Self::FILE.0
                | Self::PRESENT.0
                | Self::SWAPPED.0
                | Self::PFNZERO.0
                | Self::HUGE.0
                | Self::SOFT_DIRTY.0,
        )
    }

    /// Return the bits, including any unknown bits.
    #[inline]
    pub const fn bits(&self) -> u64 {
        self.0
    }

    /// Return None if any unknown bits are set.
    #[inline]
    pub const fn from_bits(bits: u64) -> Option<Self> {
        if bits & !Self::all().0 == 0 {
            Some(Self(bits))
        } else {
            None
        }
    }

    /// Remove unknown bits.
    #[inline]
    pub const fn from_bits_truncate(bits: u64) -> Self {
        Self(bits & Self::all().0)
    }

    /// Preserve all bits, including unknown bits.
    #[inline]
    pub const fn from_bits_retain(bits: u64) -> Self {
        Self(bits)
    }

    /// Look up a category by its exact flag name.
    #[inline]
    pub fn from_name(name: &str) -> Option<Self> {
        match name {
            "WPALLOWED" => Some(Self::WPALLOWED),
            "WRITTEN" => Some(Self::WRITTEN),
            "FILE" => Some(Self::FILE),
            "PRESENT" => Some(Self::PRESENT),
            "SWAPPED" => Some(Self::SWAPPED),
            "PFNZERO" => Some(Self::PFNZERO),
            "HUGE" => Some(Self::HUGE),
            "SOFT_DIRTY" => Some(Self::SOFT_DIRTY),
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

    /// Complement only the known categories.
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

impl bitflags::Flags for Categories {
    const FLAGS: &'static [bitflags::Flag<Self>] = &[
        bitflags::Flag::new("WPALLOWED", Self::WPALLOWED),
        bitflags::Flag::new("WRITTEN", Self::WRITTEN),
        bitflags::Flag::new("FILE", Self::FILE),
        bitflags::Flag::new("PRESENT", Self::PRESENT),
        bitflags::Flag::new("SWAPPED", Self::SWAPPED),
        bitflags::Flag::new("PFNZERO", Self::PFNZERO),
        bitflags::Flag::new("HUGE", Self::HUGE),
        bitflags::Flag::new("SOFT_DIRTY", Self::SOFT_DIRTY),
    ];
    type Bits = u64;
    fn bits(&self) -> u64 {
        self.0
    }
    fn from_bits_retain(bits: u64) -> Self {
        Self(bits)
    }
}

impl std::fmt::Binary for Categories {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::Binary::fmt(&self.0, f)
    }
}
impl std::fmt::Octal for Categories {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::Octal::fmt(&self.0, f)
    }
}
impl std::fmt::LowerHex for Categories {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::LowerHex::fmt(&self.0, f)
    }
}
impl std::fmt::UpperHex for Categories {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        std::fmt::UpperHex::fmt(&self.0, f)
    }
}
impl std::ops::BitOr for Categories {
    type Output = Self;
    #[inline]
    fn bitor(self, other: Self) -> Self {
        self.union(other)
    }
}
impl std::ops::BitOrAssign for Categories {
    #[inline]
    fn bitor_assign(&mut self, other: Self) {
        self.insert(other);
    }
}
impl std::ops::BitXor for Categories {
    type Output = Self;
    #[inline]
    fn bitxor(self, other: Self) -> Self {
        self.symmetric_difference(other)
    }
}
impl std::ops::BitXorAssign for Categories {
    #[inline]
    fn bitxor_assign(&mut self, other: Self) {
        self.toggle(other);
    }
}
impl std::ops::BitAnd for Categories {
    type Output = Self;
    #[inline]
    fn bitand(self, other: Self) -> Self {
        self.intersection(other)
    }
}
impl std::ops::BitAndAssign for Categories {
    #[inline]
    fn bitand_assign(&mut self, other: Self) {
        *self = self.intersection(other);
    }
}
impl std::ops::Sub for Categories {
    type Output = Self;
    #[inline]
    fn sub(self, other: Self) -> Self {
        self.difference(other)
    }
}
impl std::ops::SubAssign for Categories {
    #[inline]
    fn sub_assign(&mut self, other: Self) {
        self.remove(other);
    }
}
impl std::ops::Not for Categories {
    type Output = Self;
    #[inline]
    fn not(self) -> Self {
        self.complement()
    }
}
impl Extend<Self> for Categories {
    fn extend<T: IntoIterator<Item = Self>>(&mut self, iterator: T) {
        for item in iterator {
            self.insert(item);
        }
    }
}
impl FromIterator<Self> for Categories {
    fn from_iter<T: IntoIterator<Item = Self>>(iterator: T) -> Self {
        let mut result = Self::empty();
        result.extend(iterator);
        result
    }
}
impl IntoIterator for Categories {
    type Item = Self;
    type IntoIter = bitflags::iter::Iter<Self>;
    fn into_iter(self) -> Self::IntoIter {
        self.iter()
    }
}
