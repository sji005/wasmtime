/// The `ResourceTable` type maps a `Resource<T>` to its `T`.
pub struct ResourceTable<D: DeleteWithTombstone = DefaultTombstone> {
    entries: Vec<Entry>,
    free_head: Option<usize>,
    // Number of reusable slots on the free list, excluding debug tombstones.
    free_count: usize,
    max_capacity: usize,
    live: usize,
    _tombstone: PhantomData<D>,
}
