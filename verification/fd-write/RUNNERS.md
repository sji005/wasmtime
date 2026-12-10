# Actions execution and evidence

All compiler, test, expansion and Flux work runs in the personal fork's
`Original fd_write memory isolation` workflow on Ubuntu 24.04 x86-64.
Push the branch `codex/fd-write-memory-isolation` to `sji005/wasmtime`; its
push trigger starts the workflow. Manual dispatch can also select this branch.
Do not open upstream PRs or publish reviews/issues/comments.

## Independent jobs

`environment` checks frozen sources and Python syntax, restores or builds
the unchanged pinned Flux/solver installation, verifies the build receipt,
records driver identity, and runs the existing three positive/negative smoke
controls. It uploads diagnostics even on failure. It never builds or selects
the historical patched compatibility driver.

`integration` separately checks the source manifest, installs matching Rust
and Wasm targets, compiles Wiggle/WASI P1, executes the new original-binding
fd_write regressions, and captures fresh expanded ABI code. Independent jobs
let runtime evidence survive an unrelated solver bootstrap failure.

The toolchain cache key exactly matches the inherited baseline workflow's
inputs. GitHub's branch/default-branch cache access rules may prevent reuse
across branches; a cache miss uses the same pinned source bootstrap. Never
substitute the current nightly asset or disable a digest check to save time.

## Artifacts and acceptance

Upload the complete `artifacts/fd-write` tree plus any shared installer output
under `artifacts/fd-read/bootstrap`. Each run must identify its Git SHA,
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
