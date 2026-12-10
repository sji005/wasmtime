# ReadBuffer coverage accounting — stopped for review

## Approved harness change

After reviewing the diagnostic, the user approved exact method coverage and
continued verification. check_read_buffer.py now requires exactly one timing
entry each for p1::ReadBuffer::{new,len,prefix}, with no other non-tracing body
paths. __CALLSITE/META entries are counted separately, retaining duplicate
display paths. It requires zero ignored functions, processed minus trusted =
three, and checked = all timing entries. A missing/malformed timing artifact
or ambiguous summary stops execution. Existing timing output is removed before
each Flux run to prevent stale positive evidence. All five semantic mutations
and their ordinary-Rust/refinement-rejection conditions remain unchanged.

test_read_buffer_coverage.py accepts the real captured stock result and rejects
missing methods (each of three), duplicates, unexpected bodies, inconsistent
checked/trusted/ignored counters, absent/duplicate summaries, absent timing
entries and unaccounted static entries. Eight local tests pass; CI runs the same
tests in its source/syntax step. Its path filter includes the regression file.
No production, Flux, contract, selector, proof flag, trust or source-registry
change. The next production/mutation run is pending; no proof claimed yet.

## Authorized timing retry result

The user approved a timing-only diagnostic. [Run 48561509878](https://github.com/sji005/wasmtime/actions/runs/48561509878)
tested 59a55cb2bd3d175c3b197e8b58aff291902b4b62. Its saved Flux argv is
exactly the previous production invocation plus `-Ftimings=on`, with no other
argument changes. Source guard, all 12 pinned identity files, guard controls,
four Wiggle and two generated P1 tests passed again. Ordinary Rust and Flux
both exited zero. The unchanged coverage guard rejected the same summary:

```text
3991 functions processed: 2525 checked; 3988 trusted; 0 ignored.
RuntimeError: Production positive proof/coverage failed; stop for user review
```

The stock wasmtime_wasi-timings.json contains 2525 CheckBody timing entries:

| Body name/category | Timing entries |
| --- | ---: |
| p1::ReadBuffer::new | 1 |
| p1::ReadBuffer::len | 1 |
| p1::ReadBuffer::prefix | 1 |
| Paths ending in ::__CALLSITE | 1261 |
| Paths ending in ::__CALLSITE::META | 1261 |
| Anything else | 0 |

The 2522 extra entries are tracing callsite/metadata static initializers.
The production lock pins tracing 0.1.41; its event/span macros define static
__CALLSITE, and callsite2! defines nested static META. The previously inspected
stock check_static path increments FnChecked, without incrementing the
function-only FnTotal/FnTrusted counters. This explains why the displayed
checked count cannot be used directly as the number of checked methods.
Generated source-position fallback explains why these macro statics can be
included despite the method-name selectors; exact source spans were not dumped.

The extras comprise 264 P0, 272 P1, 1876 P2 and 110 other-module entries.
There are 1218 distinct extra displayed def_path strings, because macro
expansions can share a displayed path. Preserve all 2522 timing entries; do
not deduplicate or claim the strings uniquely identify DefIds. Each of the
three ReadBuffer method paths occurs exactly once. The query timing list has
the nontrivial prefix body query; trivial new/len bodies still have individual
CheckBody entries. Zero milliseconds means rounded timing, not an absent check.

No refinement error or checker crash occurred. Nevertheless, the existing
coverage gate is still failed, all five mutations and later gates were skipped,
and no completed ReadBuffer gate or whole-hostcall proof is accepted.
Production code, Flux, contracts, trust, selectors, strict proof flags and
coverage logic remain unchanged. Only timing opt-in/report metadata and the
conditional diagnostic flag were added to the harness. Subsequent changes
are limited to retaining this evidence and documentation.

Evidence: [timings](evidence/run-48561509878/wasmtime_wasi-timings.json),
[analysis](evidence/run-48561509878/timing-analysis.json),
[receipt](evidence/run-48561509878/receipt.json), logs and full ZIP in the same
directory. Artifact 16413337366, job 149204813042. Archive SHA-256:
`c6f1c1f778a186ea240aa650c3ec20b2dd897071e2220002eef1f5cdba5764d6`.

The proposed next change, **not applied**, is to review a coverage check that
requires these exact three method entries once each, zero ignored functions,
and consistent function totals, while separately accounting for tracing static
entries. It must reject missing, repeated or unexpected method bodies and must
not simply accept a larger aggregate count. The semantic mutations must still
reject before any ReadBuffer gate is accepted. No production workaround is
indicated by this result. Report to the user before changing coverage logic.

## Original failed gate and initial diagnosis

Run [48559585070](https://github.com/sji005/wasmtime/actions/runs/48559585070)
tested a676f04b174d891ff87d6e71eca6ebe0c338d399 after applying both exact,
approved Wiggle generator patches and removing the approved hidden hooks.
Flux was the unchanged pinned b68c177c5ace7cb3644fdeea140dc5d18669c6cc;
all 12 driver/standard artifact hashes and six guard controls passed.

## What passed and where execution stopped

Source scope passed with 37 frozen inputs, 34 edges, 59 annotations and four
cumulative runtime source records. Formatting, M0, synchronous runtime and
constructor controls passed. Four production Wiggle and two generated P1
runtime tests passed. Actual P1 ordinary Rust compilation passed.

Flux itself exited zero, without the former generated Rights bounds error or
PublicFlags associated-type ICE. Its exact summary was:

```text
summary. 3991 functions processed: 2525 checked; 3988 trusted; 0 ignored. 2 constraints solved. Finished in 16.22s
positive/flux: exit 0
RuntimeError: Production positive proof/coverage failed; stop for user review
```

The last line is from check_read_buffer.py, not the Flux compiler. Its existing
positive guard requires `3 checked; ... trusted; 0 ignored.`. It correctly
stopped on a result outside that accepted shape. All five semantic mutations
and every later verification step were skipped. No accepted ReadBuffer proof
or whole-hostcall theorem is claimed. No implementation or gate change has
been made after this stop.

## Read-only diagnosis of the pinned compiler

The retained invocation has all six original ReadBuffer name selectors and
the unchanged strict overflow, raw-dereference, standard-spec and timeout flags.
There is no include-trusted override or source-copy replacement.

Reading the clean pinned source identifies a counter mismatch:

- flux-driver/src/callbacks.rs counts FnTotal/FnTrusted only for local free or
  associated functions with MIR bodies. It separately dispatches static
  initializers to refineck::check_static.
- flux-refineck/src/lib.rs increments FnChecked in both check_fn and
  check_static. Static initializers therefore contribute to the displayed
  checked count without contributing to functions processed or trusted.
- flux-middle/src/global_env.rs conservatively includes definitions whose
  source filename is not a real local path. Name selectors do not override
  that fallback, which can include generated static definitions.

3991 minus 3988 is three. The extra checked count is 2525 minus three = 2522.
The source makes extra static checks the leading explanation. The saved run
does not contain per-item timings, so the exact 2522 identities and exact
three function identities have not been independently enumerated. Do not
equate the aggregate summary with coverage of 2525 production functions.
No failed refinement obligation, ICE or runtime bug was reported in this run.

## Originally proposed diagnostic — now approved and completed above

Run the same production positive with the same compiler, source, selectors,
contracts, trust and proof restrictions, adding only the existing diagnostic
flag `-Ftimings=on`. The stock checker writes per-body def_path/time records
to timings.json in its existing log directory. Retain the current exact
three-checked guard so this diagnostic rerun still stops at the same mismatch;
do not proceed to semantic mutations or later gates during that rerun.

A narrowly scoped harness change could opt into this flag through
FD_READ_PROBE_TIMINGS=1 in check_read_buffer.py and a conditional append of
`-Ftimings=on` in probe_original.py. Neither change is applied. This is
diagnostic collection, not a compiler patch or a relaxation of proof flags.
First enumerate exact checked function/static identities. Then present any
proposed coverage accounting change for review, requiring exactly the three
ReadBuffer methods with no new ignored or trusted selected bodies. Do not
simply replace the expected count with 2525 or accept any nonzero count.

No production Wasmtime modification is warranted by the current diagnostic.
The generated flags implementation, supported API and guest ABI need no
additional change to address a summary-accounting mismatch.

## Evidence

Full artifact and extracted logs, invocation, identity, gate result and receipt
are in [evidence/run-48559585070](evidence/run-48559585070).
Artifact ID: 16412556559. Job ID: 149197980097. Archive SHA-256:
`ba1e1403888342039902f0fe92ef29349223f5b769c03446262a60bb0c508695`.
