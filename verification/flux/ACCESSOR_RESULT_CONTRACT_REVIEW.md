# Mutable-slice result contract failure — reviewed annotation applied

The user approved the exact annotation-only strengthening below. It is now
applied to the helper and its annotations.json entry. All prior guarantees,
runtime bodies, Flux, proof restrictions, trust and mutation tests remain
unchanged. Verification of the stronger contract is pending. The historical
failure and proposed reasoning below describe the pre-application checkpoint.

## Actual result

[Run 48564582171](https://github.com/sji005/wasmtime/actions/runs/48564582171)
tested dd72c4f13ad08cd5b147130a2f0801aeda3a337b with the approved exact-method
coverage harness. Flux and production code were unchanged. Source scope,
eight coverage regression tests, 12 pinned checker/standard artifact identities,
six guard controls and six production runtime tests passed.

The actual P1 ReadBuffer positive passed with exactly new/len/prefix checked
once each, zero ignored functions and tracing initializers accounted separately.
All five original semantic mutations compiled as ordinary Rust and were rejected
by E0999 refinement errors: swapped constructor, wrong length, changed prefix
base, wrong prefix length and missing prefix guard. This verifies those three
production methods against their registered contracts, relative to the existing
dependency specifications. It does not verify metadata-to-buffer selection,
typed copy-back, the original async caller or the whole fd_read hostcall.

The original VM forwarding/validator check and five mutations passed in the
existing no-std configuration under the approved VM boundary. The transformed
sequential worker and its extra-byte mutant passed/rejected as required.
The original Wiggle range positive, primitive controls and all three Rust-valid
range mutations also passed. These scopes retain their existing trust limits.

The slice-backed accessor positive compiled as ordinary Rust but Flux exited
101 with this single reported error:

```text
error[E0999]: refinement type error
   --> crates/wiggle/src/lib.rs:166:38
166 |         self.as_slice_mut_at(offset, len)
    |                                      ^^^ a postcondition cannot be proved
note: this is the condition that cannot be proved
   --> crates/wiggle/src/lib.rs:163:146
... {present: m.kind != 2 => present == (m.kind == 0)} ...
```

This is a failed contract-entailment obligation, not a compiler crash or an
established runtime bug. The four-body accessor invocation did not complete;
do not count its other selected bodies as a completed accessor proof.
Subsequent P1 iovec, allocation-extent, Wasmtime-enabled accessor and whole-tuple
capability steps were skipped. No implementation, annotation, contract, compiler,
trust, proof flag or harness change followed the failure; only diagnosis/docs
and retained evidence.

## Why the two contracts do not imply one another by themselves

GuestMemory uses the integer refinement kind: Unshared=0, Shared=1, Ranges=2.
The existing contracts describe the successful Option result using:

```text
as_slice_mut_at: present == (m.kind != 1)
as_slice_mut:    m.kind != 2 => present == (m.kind == 0)
```

For real Rust variants these agree:

| kind | Variant | Helper's present | Wrapper's requirement |
| --- | --- | --- | --- |
| 0 | Unshared | true | true |
| 1 | Shared | false | false |
| 2 | Ranges, when enabled | true | no result-discriminant requirement |

But the abstract contract index is int, without an explicit enum-wide kind
invariant. From only the helper formula, an arbitrary kind=3 permits present=true,
while the wrapper formula would require false. This is a logical counterexample
to implication of those two formulas, not a realizable Rust GuestMemory value.
The compiler log supplies no countermodel; loss of the finite-variant relation
at the modular call is the source-level diagnosis, not a claim about an emitted
solver model. Pattern matching exposes the actual variant indices in the helper.

## Preferred next change — do not apply without review

Strengthen only the scalar helper's result refinement by adding the wrapper's
existing relation as a conjunction:

```text
{present: present == (m.kind != 1)
          && (m.kind != 2 => present == (m.kind == 0))}
```

Retain the helper's existing returned-slice requirement
`n == len && n <= m.slice_len`. Retain the wrapper contract in full. The proposed
complete helper annotation is:

```rust
#[cfg_attr(flux, flux::sig(fn(&mut GuestMemory[@m], offset: u32, len: u32) -> Result<Option<&mut [u8]{n: n == len && n <= m.slice_len}>{present: present == (m.kind != 1) && (m.kind != 2 => present == (m.kind == 0))}, GuestError>))]
```

This adds a checked postcondition, without weakening either existing contract
or adding a precondition, trusted fact, ignore, primitive specification or
compiler modification. The helper body must prove both relations from its
existing match branches. It does not add a global enum invariant. Stock Flux
acceptance is untested and must not be presumed.

The production Rust bodies, public signatures, guest ABI, validation/error order,
empty/shared handling, lengths and memory accesses remain identical. Only the
Flux annotation and its exact annotations.json registry entry would change;
no such changes have been applied. The registered attribute count remains 59.
After separate approval, rerun the unchanged gates and retain all mutations.
Stop and explain any new failure before another change.

An alternative is a checked finite-kind enum invariant, but that affects more
contracts. A runtime branch refactor is not indicated while this annotation-only
strengthening remains available. No weakening of the wrapper promise is proposed.

## Evidence

Logs, ordinary/Flux compiler invocations, exact ReadBuffer timings/results,
five mutation logs, VM/worker/range results, baseline identity and full artifact
are in [evidence/run-48564582171](evidence/run-48564582171).
Job 149215743830, artifact 16414588039. Archive SHA-256:
`0bc84c60ccb1a78f5790db9f425c97d9cffe91ec3d30a1893a234bb00348b361`.
