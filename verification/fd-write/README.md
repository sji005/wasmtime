# Original fd_write memory-isolation investigation

Branch: `flux/fd-write-memory-isolation`, created from fd_read checkpoint
`25eeac815c` on December 9, 2026. The production baseline and inherited fd_read
verification files remain frozen. One explicitly approved production accessor
refactor is applied, with its exact runtime diff and three registered fd_write
annotations. Its identity gate is stopped on the diagnostic below. No fd_write
proof is claimed.

Continuation rule: never modify Flux; historical modified-compiler results are
invalid proof evidence. Keep annotations first. Stop unexpected Flux failures,
show exact diagnostics and review a behavior-preserving production workaround
before applying it. Never relax restrictions, weaken contracts or broaden trust.
M1's concrete accessor patch in [M1_REVIEW.md](M1_REVIEW.md) is user-approved
and applied with an exact identity annotation and source-guard registration.
Its ordinary compilation and 33 runtime scenarios passed in run 48636919385,
but the identity annotation hit an abstract-sort diagnostic before body checking.
The attempt stopped; [the next production candidate](M1_REPRESENTATION_REVIEW.md)
is unapplied and awaits separate review.

M1 now has 33 passing original-binding scenarios and an isolated original-text
fuel subtraction check with a genuine missing-guard arithmetic rejection.
The constructor and matching VM lookup diagnostics expose separate exact-
extent gaps; generic pointer sorts and generated access composition remain
open. See [STATUS.md](STATUS.md) and [M1_EXTENT.md](M1_EXTENT.md). A narrow
immutable primitive proposal is documented in
[IMMUTABLE_SLICE_CONTRACT_REVIEW.md](IMMUTABLE_SLICE_CONTRACT_REVIEW.md)
and is now user-authorized and implemented in isolated acceptance probes.
All 22 isolated controls passed in run 48626134548, including exact borrowed
reconstruction and its wrong-length rejection. Run 48627875894 repeated those
controls and applied the hash-matched primitive to exact original data() text;
its VM-derived pointer/extent caller premises failed normally. The separate
VM equality, generic pointer and generated-access obligations remain open.

The [immutable-only continuation](https://github.com/sji005/wasmtime/actions/runs/48513013948)
successfully isolated len/data using stock file globs and exact-text runner
snapshots. Each accessor completed its limited check; the explicit caller
postcondition `data().len() == len()` remains unproved. No crash occurred,
and binding integration passed. See [M1_IMMUTABLE.md](M1_IMMUTABLE.md) and
[STATUS.md](STATUS.md) for the evidence and remaining contract gap.

The [first Actions run](https://github.com/sji005/wasmtime/actions/runs/48479901236)
passed M0: source preservation, checker controls, package compilation, three
runtime tests covering 19 scenarios, and fresh ABI capture. Production proof
milestones remain open. Digest-verified artifacts and analysis are recorded in
[STATUS.md](STATUS.md).

The [first completed M1 probe](https://github.com/sji005/wasmtime/actions/runs/48493403221)
reached original bodies but stopped on stock Flux's associated-pointer crash
in as_slice. Ordinary compilation and binding integration passed. No M1
contract group or mutation gate passed; M1 remains open. See
[M1_REVIEW.md](M1_REVIEW.md) before adopting a workaround.

Read [PLAN.md](PLAN.md) for the theorem and milestones,
[COMPONENTS.md](COMPONENTS.md) for the actual dependency path,
[TRUST.md](TRUST.md) for assumptions, [STATUS.md](STATUS.md) for results, and
[RUNNERS.md](RUNNERS.md) for execution and evidence rules.

The initial target is WASI Preview 1 (`p1`, which enables `p2`), unshared
memory, x86-64 Linux. Metadata reads, payload reads and the generated four-byte
`nwritten` store all belong to the theorem. The implementation selects only
the first nonempty ciovec. Files support direct and owned-buffer worker paths,
including append; stdout/stderr use owned chunks of at most 4096 bytes.

The dedicated [Actions workflow](../../.github/workflows/flux-fd-write.yml)
runs on the personal fork, on pushes to this branch and manual dispatch.
Compilation, tests, Flux checks and ABI expansion run on Ubuntu Actions
runners. Local work is limited to source inspection, editing, Git operations
and collecting remote evidence. No local compiler/solver installation is
required. No upstream PR, issue or comment is part of this workflow.

## Reuse from fd_read

The existing [tool pins](../flux/pins.json), installer, solver build receipt
checks and three positive/negative smoke controls are reused without changes.
The separate patched compatibility driver is not used. M0 output is saved
under `artifacts/fd-write/`; the shared solver installer also writes bootstrap
receipts under `artifacts/fd-read/`. Both are uploaded by the new workflow.
The reused smoke report retains historical fd_read labels and baseline hashes;
the new fd_write manifest records the current inputs separately.

Historical fd_read results remain in [../flux/STATUS.md](../flux/STATUS.md).
They are evidence about specific bodies/configurations, not an fd_write proof.
The new source manifest freezes the annotated parent checkpoint, while the
old manifest retains the original pre-annotation baseline. The new guard also
freezes inherited verification tooling and checks registered additions against
the parent Git objects. New attributes are registered in annotations.json.

## Current gates

| Gate | What a pass establishes |
| --- | --- |
| Source scope | Frozen parent inputs and registered production attributes match |
| Checker controls | Unmodified pinned Flux accepts three good functions and rejects three Rust-compilable mutations |
| Ordinary compilation | Wiggle and WASI P1 compile for the chosen configuration |
| ABI capture | Fresh P1 fd_write wrapper, Ciovec reader and both linker closures are preserved with source hashes |
| Boundary regressions | Concrete original-binding effects agree with expected memory/output bytes |

None of these gates establishes a production fd_write contract. All entries
in the initial [coverage ledger](coverage.json) remain open or excluded.
