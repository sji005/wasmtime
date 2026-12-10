# Actions execution and evidence

The stock-only continuation rule in [../../AGENTS.md](../../AGENTS.md)
supersedes historical instructions below. Do not rerun the known checker
crash or execute the historical VM or Vec trusted-bridge experiments. Their
archives are retained as diagnostics, not expanded trust boundaries.
No new proof run is authorized by this rule change.

All compiler, test, expansion and Flux work runs in the personal fork's
`Original fd_write memory isolation` workflow on Ubuntu 24.04 x86-64.
Push either `flux/fd-write-memory-isolation` or
`flux/fd-write-memory-isolation-continuation` to `sji005/wasmtime`; their push
triggers start the workflow. Manual dispatch can also select either branch.
Do not open upstream PRs or publish reviews/issues/comments.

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

The user-approved `check_immutable_slice_specs.py` separately compiles the
trusted immutable raw-slice constructor specification and checks positive
and negative diagnostics. After its borrowed-slice controls pass,
`m1_immutable_spec_probe.py` separately loads it into an original-text
immutable accessor snapshot. The diagnostic records the trusted specification
and still does not establish Rust validity, VM identity or M1.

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

The approved production scalar-accessor workaround is checked by
m1_accessor_probe.py immediately before m1_frontier.py. Its runner-only crate
copy preserves the production `as_slice` and scalar accessor bodies and their
checked concrete identity contracts, removing only `as_slice_mut` to avoid
Flux's substring selector. Ordinary compilation precedes each stock-Flux
attempt. Wrong-offset and wrong-length controls are gated on a passing
identity witness; the accessor caller is checked only after those controls
pass. A crash or unexpected diagnostic stops the probe.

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
missing tools, runner restrictions and source-distribution failures. Stop a
crashing proof attempt, preserve diagnostics and discuss remedies before
changing machinery, production bodies, trust or strict verifier settings.
