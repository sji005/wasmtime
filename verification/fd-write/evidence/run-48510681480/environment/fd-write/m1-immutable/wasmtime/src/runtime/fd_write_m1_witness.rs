

/// Verification-only caller; neither a model implementation nor a trusted body.
/// Invokes the unchanged production methods on the same borrowed receiver.
#[cfg(fd_write_m1_witness)]
pub fn fd_write_m1_extent_witness(memory: &MemoryRanges<'_>) {
    let expected = memory.len();
    let bytes = memory.data();
    assert!(bytes.len() == expected);
}
