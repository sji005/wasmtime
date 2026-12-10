# Standing user constraints for fd_read verification

- Never change the Flux compiler, including isolated candidates, compatibility
  patches, or compiler changes presented as checker fixes. Use the unmodified
  pinned compiler. Historical compiler experiments are not authorization.
- Keep verification restrictions and the accepted trust boundary unchanged.
  Do not weaken contracts, add trusted local wrappers, or relax proof flags
  to make a check pass.
- Address Flux limitations through Wasmtime production code and annotations.
  Prefer annotations first. Record the exact compiler diagnostic and proposed
  production workaround; report substantive runtime changes before applying.
- Keep COMPONENTS.md and STATUS.md current. Distinguish original production
  checks from models, copied-source experiments and unsupported capabilities.

The user explicitly reaffirmed these constraints after the tuple compiler
experiment. That experiment was reverted and its candidate results are not
accepted verification evidence.
