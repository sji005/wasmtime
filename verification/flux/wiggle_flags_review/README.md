# Ordinary-Rust Wiggle generator comparison

This harness is review evidence for an **unapplied** production patch. It
does not invoke Flux or establish a hostcall proof.

The review archive contains output of the real original and copied candidate
generators for P0/P1, existing tests and boundary fixtures. To rerun the
comparison on Linux with nightly-2026-10-22:

1. Extract ../evidence/wiggle-flags-generator-review/complete-review.zip to a
   separate writable directory, preserving generated-original/flags.rs and
   generated-candidate/flags.rs.
2. Set WIGGLE_REVIEW_GENERATED_ROOT to that absolute extraction directory and
   CARGO_TARGET_DIR to a separate target directory.
3. From the Wasmtime root run:

```sh
cargo +nightly-2026-10-22 run --locked \
  --manifest-path verification/flux/wiggle_flags_review/Cargo.toml \
  --bin compare
```

No candidate generator override is needed for comparing the captured emitted
definitions: candidate source is included directly beside the original output.
The original output still expands the unmodified bitflags macro. Both use the
real Wiggle runtime.

emit.rs uses the real public wiggle_generate::define_datatype function and
witx::load. Its CLI is: emit OUTPUT_DIR GROUP WITX_PATH [GROUP WITX_PATH ...].
The recorded groups are p0, p1, testtypes, testflags and boundary. Candidate
emission was obtained by copying only wiggle-generate/src and replacing
types/flags.rs with ../wiggle_flags_generator_proposed.rs (without its first
review-only comment). rustc_wrapper.py redirected only wiggle_generate's lib
root to that copy. The archive includes both emitted outputs and compilation
logs; adjacent invocation JSON files record the exact copied source and hash.

To reproduce that override, mark rustc_wrapper.py executable and set
RUSTC_WRAPPER plus WIGGLE_REVIEW_ORIGINAL_LIB, WIGGLE_REVIEW_CANDIDATE_LIB and
WIGGLE_REVIEW_INVOCATION to the original lib.rs, copied lib.rs and output JSON
paths respectively. Use distinct Cargo target directories for original and
candidate builds. Production sources are never overwritten.

The actual WASI check used the same copied-generator wrapper with:

```sh
cargo +nightly-2026-10-22 check --locked --target x86_64-unknown-linux-gnu \
  -p wasmtime-wasi --no-default-features --features p1 --lib
```

checks.rs covers const API, traits, arithmetic/bit operations, parsers,
formatting, signed conversions and real guest reads/writes. Shared-memory
cases are single-threaded. Harness unsafe code only constructs aligned,
initialized test-owned byte/cell views; the proposed production generator
adds no unsafe code.
