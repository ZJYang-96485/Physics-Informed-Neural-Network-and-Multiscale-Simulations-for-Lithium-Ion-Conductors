# Execution and preservation

The scientific run started at 16:43:19 Central time on 16 December 2026. The [timing snapshot](../results/Runtime.json) at 18:06:17 includes 82.97 minutes of elapsed time through analysis, figures and browser checks, including the temperature hold. Final archive verification, review edits and the separate reproduction test follow that snapshot. The original run records their completion separately in logs/Completion.json.

## What ran

* The [56 monitored command receipts](../results/Commands.csv) cover 7,571.5 sampled process-tree CPU seconds (2.10 CPU hours). This is a lower bound. Sampling misses short processes and excludes separate file checks and reporting commands. The highest observed working set of a single monitored job was 1,827 MB. Simultaneous job times overlap.
* [CUDA timings](../results/Cuda_timers.csv) sum to 1,958.95 s (32.65 minutes) inside completed calculations. They cover 330 steady calculations, 97 particle response kernels, nine controls and 36 direct transient solves. Device time excludes untimed setup and interrupted work. These counts describe calculations on reused structures.
* The [582 full trajectories](../results/Cases.csv) include 319 locked runs, 190 exploratory refinement and current probes, 44 additional rate tests, 11 pilot or regression runs and 18 explicit retries. The initial 18 electrode-current residual violations remain visible. [Tighter tolerances](../results/Retries.csv) resolved all 18 under the original acceptance rules. The largest absolute changes were 0.0000204 percentage points of SOC or less and 0.000345 s or less to 80%.
* The matched-time analysis used 304 records, including 40 exact configuration reuses and 264 additional solves. All [232 comparisons](../results/Clock_comparison.csv) passed. Maximum changes were 3.879 mV, 0.0856 percentage points of SOC, 2.594 s to voltage control and 2.121 s to 80% (rounded up for the last three). The [numerical report](Numerics.md) separates those checks from physical validity. The [field report](Fields.md) retains six failed initial mesh comparisons.
* [Figure checks](../results/Figure_checks.csv) accompany fourteen figures. Rendered pages, maps, plots, the cover and contact sheets were reviewed. The offline viewer was exercised in headless Chrome with 30 field records and seven views. The local browser receipt is logs/viewer_validation.json.

## Interruptions and changes

| Job | What happened | Recovery |
| --- | --- | --- |
| initial | Process monitoring dependency missing in the selected environment | Ran the monitor from the base Python installation. |
| gcases | The campaign queue module masked the Python queue module | The launcher imports the standard module first. |
| known | Duplicate PyArrow extension registration | Repeated the forecast in an isolated process. |
| gcases2 | The guard stopped the job when the GPU reached 84 °C at approximately 16:54 | Preserved completed cases and deferred GPU work. At 17:25 the device had cooled to 67 °C at 13% utilization. Resumed the remaining work without changing any device settings. |
| celltest | An internal SOC initialization solve returned no full experiment cycles | Captured full experiment steps only from a completed experiment. |
| cpu_pilot0 | The internal subsolver had no experiment attribute | Scoped adaptive output handling to the outer experiment and repeated the pilot. |

The transverse steady calculation also required bypassing a lookup for unused wall weights. The transient wall model was retained. The [numerical report](Numerics.md) explains the distinction. No failure changed a numerical acceptance threshold. The original 24C relaxation failure, strict discrepancies and optical sign discrepancy remain recorded.

## Scope and reproducibility

The study used existing environments and local public downloads. [Environment versions](../locks/Environment.json), [acquisition records](../results/Acquisition.csv) and the [frozen protocol](../Protocol.md) identify the inputs. The empirical forecast and physics model have different physical support. There was no independent full-cell measurement with registered wall access and known usable loading. The sensitivity study therefore kept extrapolation separate from qualification. Follow-up current tests and the direct-ratio model are exploratory. No prior particle was relabeled as a new test network.

The [preservation record](../results/Preservation.json) compares 81,921 available historical files before and after the calculations, including the prior protected list and the two 24C runs outside their environments. All SHA-256 values agreed. The seven stage records were rechecked. Git references, index bytes, tracked state, staged and working differences and file lists outside the new run agreed. No commit, push, publishing step or hardware adjustment was made.

The [review check](../README.md) verifies published hashes and recalculates selected results from tables. The local reproduction archive passed the separate solver replay for one sphere and seven coupled cases with stored particle responses. Its 439 entries were checked after extraction. Verification ended after 89.2 minutes including the original analysis and packaging. GPU kernels were reused for this test. The public command table uses analysis, electrochemistry and CUDA labels in place of executable paths. The environment excerpt lists relevant package versions.
