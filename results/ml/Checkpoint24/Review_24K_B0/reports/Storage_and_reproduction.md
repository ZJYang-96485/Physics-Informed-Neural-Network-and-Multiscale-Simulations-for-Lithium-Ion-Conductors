# Storage, resource measurements and local reproduction

## Decision for 24K-B

Keep the full simulation campaign on hold. Even the selective plan needs **5.95 GiB free** before accounting for any new persistent face data beyond the allowance below. The available working space at assessment fell below the launch threshold. The forecast applies to a single working volume.

Use a separate nonsynced SSD with **at least 10 GiB available** for the pilot. This is a planning recommendation. Recompute capacity after measuring the actual face, sheet, temporary array, log, packaging and replay costs. The final launch decision must still preserve the 3 GiB reserve on C and D and the working drive. Nothing here authorizes a simulation run.

| Conditional plan | Peak incremental GiB | Extra margin GiB | Required free GiB including 3 GiB reserve |
|---|---:|---:|---:|
| 48 arms with all 64³ snapshots | 2.82 | 0.50 | 6.32 |
| 96 arms with all 64³ snapshots | 3.24 | 0.50 | 6.74 |
| 96 arms with six retained 64³ witnesses | 2.45 | 0.50 | 5.95 |

An arm here is a single combination of parent, orientation, drive and wall. Three retained events are counted per arm. With $s_n$ active voxels, a single compact NPY state is $B_n=128+16s_n$ bytes for four float32 columns and an assumed header. [Measured solid counts](../results/retention.csv) use the D48F geometry. Only the 64³ count is estimated, as $8\times24{,}736=197{,}888$. A naive 96-arm plan keeping five states per event at 96, 96, 128, 128 and 160 per edge would require 35,267,678,208 bytes (32.85 GiB) just for these states.

The [component table](../results/storage_budget.csv) and planner (`planning.py`) use the 24J5 audited 24J footprint. The estimate holds the common costs constant across the scenarios. Rounded to MiB these include reporting and runtime 139.5, public receipts 75.6, solver records 55.4, cuts and projections 340.6, historical forecast allowance 187.2, a 192³ quartet 328.7, temporary burst 289.4, caches 256, final bundle 367.6 and a separate clean replay 413.3. The burst uses the observed 136.03 MiB D45R witness and trace allowance scaled by $(192/160)^3$ plus 18 simultaneous 64³ states. Add $3B_{64}$ per retained arm. Add the larger of 15% of peak or 512 MiB for contingency. No savings from compression are assumed. The forecast excludes the Mac campaign. Different rosters, storage order, new face data and concurrent jobs can change it materially.

For a pilot, first reserve room for the solver, its largest write burst, one verification copy, operating-system activity and the safety floor. Measure the first and largest blocks. Retain full fields on predeclared witnesses and failures. For the others, stream the signed differences, concentrations, vector moments, weighted errors, cross terms, occupancy bounds and conservation defects to compact tables before releasing temporary buffers. Preserve enough data to recompute each acceptance decision. Save exact axes, mask and face ordering with units and checksums. Never discard an existing historical file to satisfy this budget.

## Measurements

A single CPU process performed each reduction with numerical libraries limited to one thread. The historical inputs were read in place. No GPU computation or new transient simulation was required.

### One-plane reduction

The streaming reducer (`stream.py`) maps the original float32 NPY files read-only. It subtracts corresponding signed Cartesian states in double precision in solid-index order. One x plane of mask and vectors is expanded at a time. Two 1D sparse contractions handle y and z. Incoming x contributions are accumulated only for overlapping destination planes. A completed plane contributes its volume, counts and squared weighted mean to the running totals and is then released. The full mask remains resident. The 160-to-64 one-dimensional CSR map uses 192 nonzeros and 2,564 bytes. The dense 3D Kronecker matrix is never constructed, even in the full-array control.

We reduced four D33R states at 160³ to 32, 48, 64 and 80 cells per edge in a fresh CPU process for each method.

| Method | Wall time in seconds | Peak process working set in MiB |
|---|---:|---:|
| [Full arrays](../results/dense_memory.json) | 0.694 | 580.2 |
| [Streaming](../results/slab_memory.json) | 0.937 | 301.5 |

The four relative errors agree to less than $10^{-10}$. The working set fell by 48%. One trial per method cannot establish a speed ranking. Process memory includes mapped pages, geometry and interpreter state. The [traced allocations](../results/streaming.csv) measure a smaller scope during a single reduction. The working set is RAM, separate from disk consumption.

### Lossless compression

[Codec trials](../results/codecs.csv) tested D33R at 128³ and 160³ and D45R at 160³ for M with blocked walls. Each 1 MiB chunk includes the original file bytes in disk order. One variant XORs each little-endian 32-bit word with the preceding word, restarting at each chunk. It groups the four byte lanes, applies DEFLATE level 6 and budgets eight framing bytes per chunk. Inversion restores the entire original file, including its header and layout. All 15 round trips reproduced their SHA-256. The mean stored fraction was 62.98% versus 88.60% for plain level 6. The test stayed in memory. This three-file result is a planning observation. It is not a general guarantee for face currents, geometry or other times.

## Verifying this review

Run `python -B check_review.py` from the review directory. The [review checker](../check_review.py) verifies file digests and recomputes comparisons from the published tables. The [original test results](../results/verification.csv) summarize the numerical tests. The source arrays required for fresh solves and full model training remain in the research archive.
