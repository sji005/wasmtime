# fd_write execution checkpoint

## December 9, 2026: initial runner checkpoint prepared

Branch `codex/fd-write-memory-isolation` starts at fd_read checkpoint
`25eeac815c`. The fd_read experiment and its evidence are retained unchanged.
No new production body, attribute, primitive specification, checker patch,
proof flag or trust-boundary expansion is introduced by this checkpoint.

Prepared: source/coverage manifests, annotation registry, preservation guard,
fresh fd_write ABI capture, original-binding boundary regressions, and a
dedicated two-job Actions workflow. See [PLAN.md](PLAN.md) for milestones.

| Milestone | Status |
| --- | --- |
| M0: source freeze and runner controls | Prepared; remote result pending |
| M1: selected memory, metadata and output store | Open |
| M2: direct immutable file input and append | Open |
| M3: owned worker and stdout/stderr chunking | Open |
| M4: full ABI/error/alias composition | Open |
| M5: shared memory, Windows, 32-bit hosts | Excluded initially |

Local compilation, tests and solvers have not been run. The first remote
checkpoint must report each environment, compilation, runtime and expansion
result separately. Inherited fd_read results do not establish fd_write safety.

The known fd_read gaps include selected VM base/extent forwarding, pointer
reconstruction, raw-slice length, generic GuestPtr representation, exact Option
success and async composition. These remain visible; no workaround is adopted.
