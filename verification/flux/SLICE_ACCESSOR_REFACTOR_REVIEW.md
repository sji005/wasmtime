# Approved concrete byte-pointer tuple accessor

Status: user approved; the exact runtime refactor is applied. Actual production
bounds checks and two Rust-valid mutations passed in run 48452374872: three
Wiggle bodies, 12 constraints, including expect. The helper is not trusted.
The attempted stronger tuple identity/count contract hit the pinned whole-tuple
sort limitation and remains open in pointer_identity.rs; see POINTER_IDENTITY_REVIEW.md.

Before this refactor, as_slice_mut read ptr.pointer.0 and ptr.pointer.1 through the
Pointee::Pointer associated type. The recorded stock-Flux failure is in
fold_unfold.rs:567:26; see COMPONENTS.md L04 and
[the original diagnostic](evidence/run-44396215837/payload-flux.log).
The newly approved VM allocation contract closes the independent range/Ok
forwarding gap, but does not change that associated-type representation.

[SLICE_ACCESSOR_REFACTOR_REVIEW.patch](SLICE_ACCESSOR_REFACTOR_REVIEW.patch)
is the exact existing source-snapshot workaround: a private method on
GuestPtr<[u8]> returns the whole concrete (u32, u32) tuple, and as_slice_mut
destructures it before calling the unchanged validator. No guest checks,
error order or VM lookup are changed. No trusted helper annotation is proposed.

The exact patched snapshot checked in
[run 48447833151](https://github.com/sji005/wasmtime/actions/runs/48447833151):
three Wiggle bodies, 12 constraints, 100 excluded/trusted and zero ignored,
with the four original Wasmtime forwarding bodies also checked. The previous
expect obligation now passes. The source and snapshot hashes are recorded in
[the result](evidence/run-48447833151/slice-accessor-wasmtime/result.json).

This establishes the experiment's bounds/result contract. It does not prove
an exact GuestPtr-to-returned-allocation identity theorem or whole fd_read
effects. The configuration excludes Wasmtime std for the separately recorded
pagemap compiler crash. Those remain independent open obligations.

The separate user approval permits this one production refactor. Its exact
edits and runtime-source digest are registered in runtime_changes.json; all
other bodies remain frozen. The earlier snapshot result above is historical.
The independent production run now passed using the actual crate root;
see [the result](evidence/run-48452374872/slice-accessor-wasmtime/result.json).
