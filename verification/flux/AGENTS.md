# Standing user constraints for fd_read verification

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
