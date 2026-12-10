# Actions execution and evidence

All compiler, test, expansion and Flux work runs in the personal fork's
`Original fd_write memory isolation` workflow on Ubuntu 24.04 x86-64.
Push the branch `flux/fd-write-memory-isolation` to `sji005/wasmtime`; its
push trigger starts the workflow. Manual dispatch can also select this branch.
Do not open upstream PRs or publish reviews/issues/comments.

The continuation rule in PLAN.md and the root AGENTS.md governs every run:
never modify Flux; all historical modified-compiler results are invalid proof
evidence. Keep annotations first. Stop on unexpected Flux failure, preserve and
show its exact diagnostic, and propose a behavior-preserving production-code
workaround for user review before implementation. Do not relax restrictions,
weaken contracts or broaden trust. Known checker failures are not retried while
their workaround review is pending. The user has now approved the byte-slice
accessor workaround was checked in run 48636919385 and stopped on a new exact
identity annotation sort error. No retry is authorized while the separate
M1_REPRESENTATION_REVIEW.md candidate awaits review. The unresolved generic add
checker failure also remains stopped and is not rerun.

AGENTS.md is explicitly allowed as a rules-document change by the source-scope
guard. The 29 frozen production inputs, 200 frozen inherited verification files
and exact production-annotation whitelist remain unchanged. This documentation
allowance authorizes no production patch. The separately approved accessor is
registered by baseline, exact unified runtime diff/hash, runtime result hash
and a separately validated checked identity annotation. Every other production
byte and all inherited verification files remain checked against the baseline.

The current focused environment sequence runs unchanged M0, fixed constructor
controls, inherited primitives/metadata and the original-text fuel guard, then
`m1_accessor_probe.py`. Its first check selects only def:slice_parts in the
actual approved production source arrangement. After that positive, full-crate
temporary wrong-offset/length copies must fail the exact postcondition. These
copies are compiled, never executed. The combined caller diagnostic relocates
byte-identical as_slice text only for file selection, retains every other
method, and selects the helper, range validator and caller. Its result remains
a snapshot result. Record complete counts and stop any unexpected failure;
do not treat a default-contract pass or an unselected body as identity proof.
The workflow no longer dispatches the old generic-add or original crash probes.

## Independent jobs

`environment` checks frozen sources and Python syntax, restores or builds
the unchanged pinned Flux/solver installation, verifies the build receipt,
records driver identity, and runs the existing three positive/negative smoke
controls. It uploads diagnostics even on failure. It never builds or selects
the historical patched compatibility driver.

The initial M1 job loaded the unchanged inherited File/Range specifications
and ran m1_probe.py. Real crate snapshots were compiled as ordinary Rust,
expanded to HIR for method-name discovery, and checked by stock Flux. The
Wasmtime snapshot appends an untrusted same-receiver length assertion; no
production method body is replaced. Each mode gets a distinct compiler cfg
so Cargo cannot reuse an ordinary result as a Flux result. Positive bodies
must check before temporary width mutations are attempted. Crashes stop the
attempt, and open obligations leave the job failed with artifacts retained.

The initial MemoryRanges probe uses a no-std diagnostic configuration to
avoid the inherited pagemap checker crash; it is not a proof of full P1.
The Wiggle probe enables Wasmtime/std. Source-position selection is avoided;
stock name selection also includes prefix siblings, which are recorded from
HIR alongside expected coverage. No broad dependency trust is inferred.

The environment job also reruns the unchanged inherited specialized iovec
arithmetic and its controls. The integration job checks the fresh generated
Ciovec stride, alignment and read-offset syntax. Matching these facts is
limited arithmetic/layout evidence, not a proof of the generic iterator,
generated reader, typed loads or their composition.

The next isolated probe runs m1_immutable_probe.py instead, retaining the
initial harness for reproducibility. It uses stock file globs on a full-crate
snapshot with byte-identical len/data methods relocated into included files.
Each accessor, the untrusted caller and the combined group run separately.
See [M1_IMMUTABLE.md](M1_IMMUTABLE.md) for provenance, exact expected body counts,
excluded/trusted dependencies, mutation gates and the snapshot-only claim.
It avoids re-running the known Wiggle crash and does not patch the checker.

The current continuation runs m1_frontier.py instead of repeating the known
failed equality. It separates the immutable constructor from original VM
extent forwarding and keeps both earlier harnesses reproducible. See
[M1_EXTENT.md](M1_EXTENT.md). A completed diagnostic collection leaves the
environment job failed while M1 remains open; individual results and logs
carry the actual positive/open/checker/infrastructure classifications.

The independent m1_fuel_probe.py checks the original consume_fuel method text
in a full WASI P1 snapshot, using the same stock file selection. A passing
default-contract body must count exactly one checked body and zero ignored,
then reject a Rust-compilable missing guard for unsigned underflow. It claims
only that arithmetic guard, not exact accounting or memory framing. No new
production annotation, primitive contract or trusted body is added.

`integration` separately checks the source manifest, installs matching Rust
and Wasm targets, compiles Wiggle/WASI P1, executes the new original-binding
fd_write regressions, and captures fresh expanded ABI code. Independent jobs
let runtime evidence survive an unrelated solver bootstrap failure.

The toolchain cache key exactly matches the inherited baseline workflow's
inputs. GitHub's branch/default-branch cache access rules may prevent reuse
across branches; a cache miss uses the same pinned source bootstrap. Never
substitute the current nightly asset or disable a digest check to save time.

## Artifacts and acceptance

The user-authorized immutable constructor continuation first runs
`check_immutable_slice_specs.py` after unchanged M0. It compiles the narrow
`immutable_slice_specs.rs` into a separate crate and force-loads it only in
its own acceptance controls. It records source/binary hashes, ordinary Rust
compilation, exact checked counts, generic byte-unit controls, omitted-premise
rejections and empty/ZST cases under `immutable-slice-spec/`. No generated
probe is executed. The first run exposed a redundant negative control: stock
raw-pointer invariants already bound address plus remaining capacity. The
retry checks that implication and rejects a false strict upper bound before
attempting borrowed reconstruction. No as_ptr extension is needed for this
fact. All later existing checks still load inherited specs only.

After complete constructor acceptance, `m1_constructor_callers.py` may load
the hash-matched accepted spec only into the selected Wasmtime invocation.
It checks byte-identical original `MemoryRanges::data` text relocated with
the existing `prepare` machinery, using normalized file selection and the
same strict flags. Ordinary compilation runs first. Record original caller
precondition failures at the constructor without assuming VM extent, base
capacity, initialization or permissions. No mutations run after a failed
positive. The full M1 and original source arrangement remain open.

Upload the complete `artifacts/fd-write` tree plus shared installer and
metadata arithmetic output under `artifacts/fd-read`. Each run must identify its Git SHA,
target, actual features, Rust/Flux/solver versions, driver hash, inputs and
commands. Full expanded ABI source is retained alongside extracted snippets.
The fd_write run manifest supplements the unchanged historical smoke report.

After a run, record URL, source SHA, job conclusions, checked/excluded/ignored
counts, exact failures and artifact digest in STATUS.md. Retain downloaded
evidence under `evidence/run-<id>/` with its digest receipt. Do not label a
queued, failed or unobserved run successful. Tests, expansion inspection and
smoke controls do not close a production proof milestone by themselves.

Keep proof failures distinct from unsupported constructs, solver timeouts,
missing tools, runner restrictions and source-distribution failures. Stop an
unexpected Flux failure, show the exact diagnostic and propose a
behavior-preserving production workaround for review. Do not modify Flux,
change strict verifier settings, weaken contracts or expand trust.
