# fd_read estimate under fixed compiler constraints

Planning estimate, December 9, 2026: **4–8 weeks of focused engineering work
(approximately 160–320 hours)**. This is conditional, not a completion promise.
User review pauses and CI availability add calendar time.

Scope: Linux x86-64, WASI Preview 1, unshared memory; direct file, worker and
stdin branches; metadata reads, payload writes, generated result stores,
errors and aliasing. Use the unmodified pinned Flux, strict overflow, no raw
dereference permission, and the currently approved external trust boundaries.
Shared memory, Windows, 32-bit targets and removing those trust assumptions
are additional projects and are not included in this estimate.

| Work remaining | Focused working days | Main uncertainty |
| --- | --- | --- |
| Prepare/review behavior-preserving production pointer/range changes; exact offset/count propagation | 2–5 | Pointee::Pointer tuple indexing is unsupported by the pinned checker |
| Generated iovec reads, typed widths/alignment, selection and metadata bounds | 3–5 | Preserve actual generated ABI behavior and success/error conditions |
| Compose selected memory, accessor and direct file branch | 3–5 | Prove callers establish the existing primitive preconditions |
| Original worker/stdin logic, owned captures, await and copy-back | 5–10 | Fixed Flux async/projection limitations; T-TASK is an assumption, not a completed forwarding proof |
| Generated result store, aliases, all error exits, full target configuration and final controls | 5–10 | Full-std checker crash, heap-effect expression and complete path composition |

The ranges overlap and include iteration; the overall estimate includes a
contingency margin. Passing standalone models or compilation is not completion.
Modified-compiler results, including the earlier adapter/async claims, do not
reduce the remaining estimate. See invalidated_compiler_results.json.

Stock-Flux production range forwarding and current bounds contracts have
independent baseline evidence. Exact original tuple/count identity, generated
metadata access and whole-hostcall composition remain open. No percentage of
completion is inferred from the number of checked functions.

There is no guaranteed finite completion time under a fixed compiler: some
required relation may be inexpressible without an unacceptable production
change. At every unexpected positive-check failure, retain the exact source,
command, diagnostic and compiler identity, stop dependent proof work, explain
the cause to the user, and present a behavior-preserving production workaround
for review. Preserve public API/ABI behavior, guest-visible reads/writes,
empty-range behavior, error order, alias behavior, lifetimes and cancellation.
Do not change Flux, weaken a contract, broaden trust or bypass a failed check.
