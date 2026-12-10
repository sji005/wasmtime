# Typed iovec reads: production map and open checks

This is an inspection map with component evidence, not a completed hostcall proof. The scope remains Linux
x86-64, unshared guest memory and the existing strict checker/trust boundaries.

| Component | What the original code does | Required evidence |
| --- | --- | --- |
| Array iterator | Computes each entry address using the generated Iovec guest size and checked multiplication/addition | Actual iterator/arithmetic bodies check; exact Iovec stride still needs a checked generated contract |
| GuestMemory::read | Forwards the same memory and pointer to the type's GuestType reader | Actual forwarding body checks with the unshared scope explicit |
| Generated Iovec reader | Reads the buffer pointer at byte offset 0, then the length at byte offset 4 | Actual P1 read/size/alignment check with exact three-method coverage; guest size 8/alignment 4 checked; address-composition strengthening remains open |
| GuestPtr<T> GuestType reader | Reads a u32 and constructs the scalar guest pointer | Actual u32 reader plus checked scalar identity/construction; no validity follows from constructing a pointer |
| u32 primitive reader | Copies validated/aligned unshared bytes into a local array and decodes little endian; retains shared atomics | Actual unshared reader/helper check; four spatial mutations rejected; shared concurrency outside current theorem |
| validate_size_align | Legacy typed/atomic path validates the byte range and aligns the selected subrange | No longer reached by unshared integer reads; generic/shared typed conversion remains open |
| align_cells | Splits into aligned elements and rejects a nonempty prefix or suffix | Relate guest/host widths and alignments; no generic transparent-type validity is assumed beyond its declared Rust boundary |
| VM read origin | New checked data_ptr accessor returns the same selected base/extent and derived non-nullness | Five VM accessor/forwarding methods check under unchanged trusted observations; failed immutable raw-slice proposal is not assumed |
| Selector | Charges fuel, reads entries in order, skips zero lengths, charges the first payload and returns ReadBuffer | Preserve first-match/empty behavior and fuel/error order; original context metadata integration remains open |

The original reader performs two separate field reads. A failure of the second
field may follow a successful first read. There is no replacement upfront
eight-byte validation, atomic pair load or reordered fuel charge. Any production
workaround must retain this ordering, the existing overflow/alignment errors,
little-endian values and the generated public/guest interfaces.

The generic pointer component now has exact 18-body coverage and seven semantic
mutation rejections. The typed-reader/helper checkpoint is recorded separately
from pointer and caller composition. Current runtime compatibility evidence checks
the actual Wiggle crate and old/new production pointer bodies.

The first selector integration retries needed emitted enum, pointer and sealed
trait metadata. A later ResourceTable declaration selection also selected its
methods because the stock name selector uses substring matching. That diagnostic
run reported an unsupported Box-to-trait-object unsize cast and table indexing,
counter and iterator obligations. It is retained at
`evidence/local-selector-resource-table-selection/`; no table body is claimed
verified. The typed-reader probe selects the generated Iovec implementation
directly so this independent work can proceed. Full context integration remains
an explicit task, with no new trust or relaxed proof flag.
