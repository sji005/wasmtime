# Standing user constraints for fd_read verification

Latest scope clarification: the user wants **memory isolation only** across
the full fd_read path. Prove complete-width reads/writes/copies stay in the
selected guest memory or valid owned host buffers, with valid origin, bounds,
overflow handling and the existing error/cancellation/framing conditions.
Do not pursue independent functional proofs of first-vector selection, payload
contents, file cursor updates, fuel accounting, filesystem/descriptor
authorization or termination.
Pointer/length relationships are required only to establish memory confinement.
Preserving runtime behavior remains a condition on every production refactor;
use source review and focused regressions for that condition. Previously proved
auxiliary guarantees and all existing controls remain retained.

WAVE is the required policy reference, not a newly invented generic bounds-only
goal. Read WAVE_MEMORY_CONTRACT.md and PLAN.md section 3 for the supplied
predicate and recorded half-open endpoint distinction. Full completion needs
correct calling-guest allocation identity and all actual memory/OS effects,
including errors, connected to trace safety or an explicit equivalent argument.
Host scratch buffers are not blanket authorization to access host memory.
Do not claim the literal strict WAVE predicate from the recorded <= adaptation.

Latest user continuation instruction (December 10, 2026): work autonomously
through the full fd_read path without repeated approval requests. Prefer
annotations, but minimal behavior-preserving runtime refactors (helpers,
accessors and representation changes) are now explicitly authorized. Review
the original code first; preserve public/guest interfaces and error/effect
ordering. Record diagnostics and before/after evidence while working through
failures. This supersedes the earlier per-failure approval requirement and the
temporary runtime freeze. Flux, strict proof restrictions and accepted trust
remain unchanged. Scheduling/result forwarding may use the existing T-TASK
boundary; verify actual worker bodies/captures and guest accesses. Never claim
an unchecked body or model as a completed production proof. If a constraint
makes completion impossible, report the precise open obligation honestly.

- Never change the Flux compiler, including isolated candidates, compatibility
  patches, or compiler changes presented as checker fixes. Use the unmodified
  pinned compiler. Historical compiler experiments are not authorization.
- Keep verification restrictions and the accepted trust boundary unchanged.
  Do not weaken contracts, add trusted local wrappers, or relax proof flags
  to make a check pass.
- Address Flux limitations through Wasmtime production code and annotations.
  Prefer annotations first. Record the exact compiler diagnostic and proposed
  production workaround. Classify each failure, retain its exact diagnostic,
  explain important findings in progress updates, and continue autonomously
  within the latest user-authorized scope above. Do not weaken a failed
  obligation or add trust to claim success.
- Keep COMPONENTS.md and STATUS.md current. Distinguish original production
  checks from models, copied-source experiments and unsupported capabilities.

The user explicitly reaffirmed these constraints after the tuple compiler
experiment. That experiment was reverted and its candidate results are not
accepted verification evidence.
