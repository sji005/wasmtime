

/// Verification-only caller with a checked true-result obligation.
/// Invokes the unchanged production methods on the same borrowed receiver.
#[cfg(fd_write_m1_witness)]
#[cfg_attr(flux, flux::sig(fn(&MemoryRanges) -> bool[true]))]
pub fn fd_write_m1_extent_witness(memory: &MemoryRanges<'_>) -> bool {
    let expected = memory.len();
    let bytes = memory.data();
    bytes.len() == expected
}
