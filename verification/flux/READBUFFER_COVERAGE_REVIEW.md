# ReadBuffer coverage accounting — stopped for review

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

## Proposed next step — unapplied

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
