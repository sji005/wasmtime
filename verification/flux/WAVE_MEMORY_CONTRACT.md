# WAVE memory-isolation contract and current proof target

The user reaffirmed that WAVE's memory-isolation contract is the reference.
The task covers the full fd_read path, not independent functional correctness.
Local bounds checks alone do not establish this contract.

## Reference and provenance

- Paper: [WAVE, section 4.1](https://cseweb.ucsd.edu/~dstefan/pubs/johnson:2023:wave.pdf), with the hostcall trace-preservation argument in section 3/Figure 6.
- Reference revision: `PLSysSec/wave@ed984ed87571b985cab0afdb9a2960c7f9474b7c`.
- [Policy source](https://github.com/PLSysSec/wave/blob/ed984ed87571b985cab0afdb9a2960c7f9474b7c/src/tcb/verifier/spec.rs), fetched Git blob `148327cd00b90e71f3375dac06d75006042a7340`.
- [Effects/trace source](https://github.com/PLSysSec/wave/blob/ed984ed87571b985cab0afdb9a2960c7f9474b7c/src/tcb/verifier/trace.rs), fetched Git blob `758f2184debd2a5d820dbdd490473f4ab151961f`.
- The existing branch records the supplied predicate and Wasmtime endpoint convention in PLAN.md section 3. Earlier workspace WAVE reports document that convention as an adaptation, not identical acceptance of inputs.

For each reference ReadMem/WriteMem event `(address, count)`, let `B` be the
calling sandbox's actual linear-memory base and `L` its matching length. The
supplied predicate requires:

```text
valid_linmem(B)
address >= B
address + count < B + L
B <= B + L
address <= address + count
```

The last two clauses prevent machine-address wraparound. The allocation must
belong to the calling guest: an arbitrary valid host buffer or another guest's
allocation cannot substitute for it. Counts include the complete typed width.

The hostcall obligation is preservation of a safe, append-only effects history
for arbitrary guest arguments. Each newly possible effect must satisfy policy;
an error or cancellation cannot erase effects that already happened. The OS
contract must describe its possible memory footprint on every outcome. A bound
on the successful return count alone is insufficient.

## Recorded Wasmtime endpoint distinction

PLAN.md uses the exclusive endpoint `address + count <= B + L`, preserving
Wasmtime's existing exact-fit accesses. The paper/reference code uses strict
`<`. These are different predicates and must remain separately named. Current
component checks establish the recorded half-open bounds profile. They are not
a literal proof of the stricter reference formula. For example, the existing
four-byte result store at offset `L - 4` is an exact-fit access.

Host-owned temporary arrays/Vecs are also tracked separately from guest linear
memory. Their ownership, initialization, capacity, lifetime and effect confinement
must be justified under the existing Rust/Vec/OS boundaries. They do not authorize
the host heap wholesale or discharge a guest-address effect. A complete policy
correspondence must explain these staging operations; no new blanket allowance
is introduced by this document.

## Completion correspondence

| WAVE obligation | Current encoding/evidence | Still required for the complete call |
| --- | --- | --- |
| Correct valid guest allocation | Existing T-LINMEM producer premise; instance/index/borrow-generation lookup; four explicitly trusted observations; checked VM forwarding | Preserve this same identity through actual ABI/caller/borrow flow; no free numeric owner labels |
| Start and complete width within that allocation | Checked range validator, typed read/copy helpers, pointer capacity predicates and exact slice lengths | Cover every metadata/payload/result effect and actual caller preconditions |
| No address wraparound | Strict overflow flags, checked offsets/widths, valid-allocation extent invariant | Retain this at all remaining sinks; do not substitute wrapping arithmetic |
| External effect footprint | Existing T-FILE/T-CORE confinement and framing assumptions, independently of successful return counts | Connect the actual operation's pointer/count to the checked region, including errors |
| Safe private staging buffers | Owned Vec/local arrays and existing T-RUST/T-VEC; actual worker helper length check | Captures, lifetime/cancellation, copy-back and policy correspondence; no blanket host-heap permission |
| Safe whole effects history | Compositional per-operation argument is intended; historical abstract trace models are not production evidence | Complete coverage and an explicit trace-preservation or justified equivalent argument over the actual code path |

Scheduling is trusted only within the existing T-TASK boundary. Actual callback
work and guest effects remain checked obligations. Fuel/cursor/file-content/
filesystem-authorization/termination proofs are not separate objectives.

The complete WAVE-derived fd_read claim remains open. Do not convert a green
component pipeline, an abstract effect model or a runtime regression into that
claim. Flux, proof restrictions and accepted trust remain unchanged.
