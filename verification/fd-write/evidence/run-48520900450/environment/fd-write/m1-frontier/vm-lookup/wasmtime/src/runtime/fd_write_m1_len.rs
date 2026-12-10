impl<'a> MemoryRanges<'a> {
    /// The length of the memory, in bytes.
    pub fn len(&self) -> usize {
        self.memory.internal_data_size(self.store)
    }

}
