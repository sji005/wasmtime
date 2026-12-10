# fd_write source map and proof obligations

Parent checkpoint: `25eeac815c`; all production runtime bodies are unchanged.
This map is an inspected starting inventory, not graph completeness evidence.
Every initial obligation is open unless explicitly excluded in coverage.json.

| IDs | Source / component | Access or contract to establish |
| --- | --- | --- |
| W01 | [wasmtime generator](../../crates/wiggle/generate/src/wasmtime.rs) | Select caller export memory, distinguish shared/unshared and retain store/memory identity. Capture actual sync/async expansion. |
| W02 | [MemoryRanges and Memory](../../crates/wasmtime/src/runtime/memory.rs) | Forward store/instance/index to matching VM base and full logical length. data() constructs an immutable whole-memory slice; mutable typed result stores use a different path. |
| W03 | [VM provenance](../../crates/wasmtime/src/runtime/vm/provenance.rs), [instance](../../crates/wasmtime/src/runtime/vm/instance.rs), [vmcontext](../../crates/wasmtime/src/runtime/vm/vmcontext.rs) | Preserve selected allocation extent through definition lookup and exposed-address pointer reconstruction. fd_read left these refinements open. |
| W04 | [ABI generator](../../crates/wiggle/generate/src/funcs.rs) | Construct Ciovec array pointer, dispatch fd_write, and store Size through separate guest output pointer. Preserve result/error ordering and aliases in fresh expansion. |
| W05 | [first_non_empty_ciovec](../../crates/wasi/src/p1.rs) | Fuel, ordered metadata reads, skip empty payloads and return first nonempty buffer; all-empty gives (0,0). Unused empty payload addresses need not be read. |
| W06 | [GuestPtr](../../crates/wiggle/src/lib.rs), [record generator](../../crates/wiggle/generate/src/types/record.rs) | Checked stride/addition, actual generated Ciovec field widths/offsets, complete typed reads/alignment and error propagation. Do not infer generic iteration from specialized arithmetic controls. |
| W07 | [as_cow/as_slice/validate_range](../../crates/wiggle/src/lib.rs) | Prove immutable source bounds against the selected memory. Ranges uses memory.data()[range]; slice-backed helper proofs alone do not cover it. |
| W08 | [fd_write_impl](../../crates/wasi/src/p1.rs), [Unix adapters](../../crates/wasi/src/filesystem/unix.rs) | Direct file forwards bounded &[u8] to positioned or append write. Check IoSlice, pwritev2 and fallback branches; count plus external read-confinement contract. |
| W09 | [to_vec](../../crates/wiggle/src/lib.rs) | Complete source byte range, layout/alignment, source/destination capacity, raw copy and initialized set_len before owned capture. |
| W10 | [filesystem worker](../../crates/wasi/src/filesystem.rs), [task runtime](../../crates/wasi/src/runtime.rs) | Host Vec capture and callback count; T-TASK covers plumbing only. No borrowed guest pointer may escape into worker execution. |
| W11 | [BlockingMode::write](../../crates/wasi/src/p1.rs), [stream host](../../crates/wasi-io/src/impls.rs) | Borrowed/owned source via as_cow, bounded split_at chunks <=4096, Vec::from, await and loop/total invariants. Inspect external stream effects separately. |
| W12 | [fd_write_impl bookkeeping](../../crates/wasi/src/p1.rs) | Descriptor errors, append stat, position checked_add, result conversion and effects before failure. Only AtCur mode is reachable from fd_write. |
| W13 | [guest scalar types](../../crates/wiggle/src/guest_type.rs), [typed writes](../../crates/wiggle/src/lib.rs) | Generated nwritten Size=u32 store validates all four bytes and alignment before typed/atomic store; aliases and invalid-output traps remain obligations. |
| W14 | Shared alternatives and other targets | Shared-memory metadata/payload mutation, raw-copy concurrency, Windows and 32-bit hosts are excluded initially; no inherited proof. |

## Inherited limitations to check before expanding scope

Read [fd_read limitations](../flux/COMPONENTS.md). The original generic
associated pointer representation, Option exact-success propagation, VM
capacity/provenance, raw-slice length and async input-dependent relationships
were not closed there. A model or modified snapshot that passes cannot be
reported as a checked production body. Immutable fd_write input slices also
need a constructor contract; the proposed mutable constructor specification
does not automatically cover them.

Report a newly reached limitation with exact source, command, configuration,
driver/solver identities and full diagnostics in STATUS.md and evidence.

## First fresh fd_write expansion

[Run 48479901236](https://github.com/sji005/wasmtime/actions/runs/48479901236)
captured the actual P1 [ABI wrapper](evidence/run-48479901236/integration/glue/fd-write-glue.rs),
[Ciovec implementation](evidence/run-48479901236/integration/glue/p1-ciovec-guest-type.rs),
and [sync](evidence/run-48479901236/integration/glue/p1-sync-linker.rs)/
[async](evidence/run-48479901236/integration/glue/p1-async-linker.rs) linker
closures. Ciovec has stride 8/alignment 4, with two u32 reads at offsets 0/4.
Both linkers use the selected caller memory and the unshared Ranges variant.
Only the ABI Ok branch writes Size through arg3, after awaiting the hostcall;
the Err branch does not store that result. These are inspected source facts.
All production proof obligations above remain open.

## First M1 original-body diagnostics

[Run 48493403221](https://github.com/sji005/wasmtime/actions/runs/48493403221)
reached stock Flux on the annotated original bodies after ordinary Rust
compilation passed. The MemoryRanges selector included the whole small impl;
its mutable sibling into_range_mut still failed pointer-add capacity and
slice-length obligations. This is not an isolated result for immutable data.
The Wiggle group crashed at original as_slice on the associated tuple pointer
representation, fold_unfold.rs:567:26. No positive group or mutation passed.
See [STATUS.md](STATUS.md) for exact locations and [M1_REVIEW.md](M1_REVIEW.md)
for unimplemented next-step proposals. M1 remains open; integration passed.

Run 48513013948 isolated len/data via stock file globs on exact-text included
snapshot methods, leaving mutable methods present and excluded. Each accessor
completed its limited check; the corrected caller's bool[true] postcondition
for data().len() == len() failed with E0999. No crash or new mutation occurred.
This pinpoints the missing extent relationship without proving VM identity,
constructor safety or the full production path. See M1_IMMUTABLE.md.

## M1 per-access metadata and result ordering

Run 48520900450 adds 14 original-binding cases, giving 33 passing scenarios.
The first nonempty entry stops further metadata reads: count can include an
entry beyond memory if it is never visited. An empty entry instead continues
and exposes that invalid next entry. Array fuel is still charged up front;
selected payload fuel precedes its access. Bad-descriptor and fuel errno
branches skip even an invalid result pointer, while a successful stream write
can precede a result-alignment trap. Whole-memory and output comparisons check
those concrete effects. Model visited field ranges and the actual branch
ordering, not an invented full-array validation or all-or-nothing output rule.
