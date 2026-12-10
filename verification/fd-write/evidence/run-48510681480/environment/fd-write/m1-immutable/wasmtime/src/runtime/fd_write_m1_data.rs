impl<'a> MemoryRanges<'a> {
    /// All of the memory, for reading.
    #[cfg_attr(flux, flux::sig(fn(&MemoryRanges) -> &[u8]{n: n <= isize::MAX}))]
    pub fn data(&self) -> &[u8] {
        let definition = self.store[self.memory.instance].memory(self.memory.index);
        // SAFETY: the store owns this non-shared memory, and this borrow of
        // `self` excludes modification through it.
        unsafe { slice::from_raw_parts(definition.base.as_ptr(), definition.current_length()) }
    }

}
