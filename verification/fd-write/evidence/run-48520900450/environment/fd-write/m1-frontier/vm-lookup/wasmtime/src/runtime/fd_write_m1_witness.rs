
/// Verification-only comparison of the two original VM length lookup paths.
#[cfg_attr(flux, flux::sig(fn(&MemoryRanges) -> bool[true]))]
pub fn fd_write_m1_lookup_witness(memory: &MemoryRanges<'_>) -> bool {
    let expected = memory.len();
    let definition = memory.store[memory.memory.instance].memory(memory.memory.index);
    expected == definition.current_length()
}
