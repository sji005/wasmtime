# Recovery of the pinned Fixpoint solver

Status: source-build recovery approved by the user on December 9, 2026, in
response to the proposal below. The rebuild and controls passed in
[run 48263914611](https://github.com/sji005/wasmtime/actions/runs/48263914611).
The historical archive
pin is retained. Flux, Rust, Z3, proof flags and production bodies are unchanged.

The builder uses Stack 3.7.1 from its official release, with executable SHA-256
`c9ba670e7efd3f3807528e60ad09667dd37eba3d941c7edf6ab09d938abc70a8`.
It verifies the historical source tree and configuration blobs, uses
`--lock-file=error-on-write`, and rejects tracked source changes. Its build
receipt records the executable SHA-256, GHC identity, dependency list and
commands. The environment gate matches the executable to that receipt and
still requires every existing positive/negative control. Cached toolchains
retain the receipt and build log and must pass the same identity gate.

The accepted build used GHC 9.10.1 and produced executable SHA-256
`36b3a477f009b065eba550c1298871b8c757a0362bb9d61b8294eb53710af1bb`.
The unchanged Flux driver has the same hash as the historical baseline.
All three checker negative controls passed, along with the component controls;
the workflow later failed on the previously open Wasmtime slice/expect contract.
See [the archived receipt](evidence/run-48263914611/bootstrap/fixpoint/receipt.json)
and [the gate report](evidence/run-48263914611/environment-baseline/environment.json).
The receipt retains its build-stage `built-controls-required` label; the separate
gate report records that the controls subsequently passed.

## Failure observed after Actions was re-enabled

[Run 48262377587](https://github.com/sji005/wasmtime/actions/runs/48262377587)
used source `335e6a55b5b21cbb72ff44b13e6c4b6fd19e95c1`. Source/syntax checks,
the pinned Rust install and formatting passed. The original cache was absent.
Bootstrap downloaded Z3 with the correct checksum, then stopped at Fixpoint:

```text
sha256sum: WARNING: 1 computed checksum did NOT match
/tmp/tmp.tEHLYN6qSq/fixpoint.tar.gz: FAILED
Process completed with exit code 1.
```

This is a distribution/provenance failure before any Flux invocation, not a
compiler diagnostic or a failed memory-safety proof. [Full job log and receipt](evidence/run-48262377587/).

The installer uses a moving `nightly` download URL while requiring archive
SHA-256 `7f23b085b848d42ce91618c722cf867ca16e2b570d5d2427138ed80a99d80f9a`.
The original release asset ID `648710606` now returns HTTP 404. The current
nightly release, published December 7, advertises asset `845142538` with
SHA-256 `994f878255afe651a7ffa7339f262d623f95f6ef3a2423468cd52fd63fb561ff`.
That advertised digest is metadata, not an independently measured digest of
the failed download. Substituting it would change the pinned solver artifact.

## Proposed smallest source-preserving recovery

Historical `version-fixpoint.log` records version `0.9.6.3.8` at revision
`0b924442ce26a8f270bffac18ba6295bc7411646`. That upstream commit still exists.
Build that exact source instead of adopting a newer nightly solver:

1. Fetch the exact historical Git commit. Verify its tree is
   `abb042f646e463088093342e0be091699fde7f71`.
2. Use its checked-in Stack resolver `nightly-2025-03-20` and unchanged
   `stack.yaml.lock`. The lock pins the snapshot by SHA-256 and its extra
   package revisions by Hackage/Pantry hashes. Record and pin the build tool
   version and flags; do not silently regenerate dependencies or change resolver.
3. Retain the historical archive digest as historical provenance. Identify the
   rebuilt executable separately and record its SHA-256, compiler/dependency
   provenance and build log. A source rebuild is not the original binary and
   does not establish binary equivalence.
4. Keep Flux revision, Rust revision, Z3 digest, reviewed specifications,
   strict-overflow checks and raw-dereference restrictions unchanged.
5. Rerun the existing environment positive/negative controls and component
   mutations before accepting any result from this newly built artifact.

Exact source files available upstream:

| File | Git blob |
| --- | --- |
| stack.yaml | f6ea86fa1849bb84478f666ead104098745a2aff |
| stack.yaml.lock | 19bdddd82389a2dbabbe084229556f089ee9c44f |
| cabal.project | 64ae3d9a2dc971467c60bc811a54f1500e5f1c12 |

The user approved replacing the unavailable prebuilt solver artifact with a
controlled source build of the same recorded revision. That decision changed
bootstrap provenance and was discussed before implementation under the user's
December 9 continuation rule. The recovery did not loosen
the memory-isolation theorem, assuming unchecked helpers safe, disabling
checksums, or patching the Flux checker.
