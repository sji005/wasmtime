# Standing user constraints for fd_read verification

- Never change the Flux compiler, including isolated candidates, compatibility
  patches, or compiler changes presented as checker fixes. Use the unmodified
  pinned compiler. Historical compiler experiments are not authorization.
- Keep verification restrictions and the accepted trust boundary unchanged.
  Do not weaken contracts, add trusted local wrappers, or relax proof flags
  to make a check pass.
- Address Flux limitations through Wasmtime production code and annotations.
  Prefer annotations first. Record the exact compiler diagnostic and proposed
  production workaround. On every Flux failure, stop dependent proof work,
  prompt the user with the exact diagnostic, explain whether the cause is a
  failed proof obligation or compiler limitation, and present a concrete
  behavior-preserving production workaround before applying it. Never infer
  approval from elapsed time or a previous approval of a different workaround.
- Keep COMPONENTS.md and STATUS.md current. Distinguish original production
  checks from models, copied-source experiments and unsupported capabilities.

The user explicitly reaffirmed these constraints after the tuple compiler
experiment. That experiment was reverted and its candidate results are not
accepted verification evidence.
