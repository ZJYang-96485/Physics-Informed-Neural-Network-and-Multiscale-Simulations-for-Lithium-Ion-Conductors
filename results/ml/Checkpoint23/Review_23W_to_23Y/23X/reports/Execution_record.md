# Execution and integrity record

The local clock started at 2026-12-15T09:29:38Z. Its eight-hour deadline was 2026-12-15T17:29:38Z. At 2026-12-15T10:45:46.912907+00:00, the elapsed time through analysis and history verification was 76.15 minutes. The adjacent final bundle receipt gives packaging and clean-run timing. Summing worker durations double counts overlapping work.

## Measured costs

| Scope | Job | Runs | Passed in-run checks | CPU hours | Summed elapsed seconds |
|---|---|---|---|---|---|
| FV | FV | 6 | 6 | 0.4818 | 1749.3 |
| alignment | bath | 18 | 18 | 0.1102 | 399.9 |
| alignment | cap | 6 | 6 | 0.0410 | 148.3 |
| main | bath | 435 | 435 | 5.5977 | 20345.0 |
| main | cap | 161 | 161 | 0.8850 | 3212.9 |
| main | old | 36 | 0 | 0.4665 | 1696.7 |

The 662 unique production and comparison jobs consumed 7.5822 measured CPU hours, including the deliberate uncorrected failures. The total excludes duplicate cache returns, preparation, control demonstrations, plotting, hash scans and the later clean reproduction. This is a measured subtotal, not process-wide power consumption. A within-run pass does not imply all later mesh and time tests passed. data/qualification.csv reports those separately.

The local CPU ran the sparse systems and small GP and regression calculations. No GPU computation was submitted. Device-wide NVIDIA utilization sampled on the machine had median 15% and maximum 63%. It cannot be attributed to this study. External power was present on 75/75 monitor samples. Minimum sampled available memory was 7.64 GiB and minimum free disk 211.71 GiB. Individual queues used one to four workers. The time series and case costs are in logs/progress.jsonl and data/job_costs.csv.

## Audit

- Before and after SHA-256 verification covered 9,905 protected files and 25,639 additional tracked-by-manifest or archived paths. The two sets need not be disjoint. Differences from expectations before and after were 0/0 for the first set and 0/0 for the second. Changed paths across checks numbered 0.
- HEAD remained 33cc58912ee826a71eff970a8995e92d24bee163 on main. Tracked status was unchanged. New untracked status lines were []. Removed status lines were []. Full snapshots include the pre-existing untracked files. No commit, branch operation, push or historical cleanup was made.
- The 21 supplied kit entries remain byte-identical. The Cell 1 receipt covers 19 locked files. The supplied scorer ran once. Six reported metrics matched by branch, scope and model after the row-order issue. A second rebuild used the per-pulse outputs, without fitting or opening a new test.
- Verified 2,081 output hashes for 656 main and common-axis jobs. Independently reconstructed global and step balances over 178,141 time levels and the saved vectors, half-jumps, exchanges, sheets and face sums at 238 full transient snapshots. The six independent finite-volume runs have a separate input, code, output and field check. Pending IDs were []. Unexpected within-run rejections were []. The intentionally rejected histories remain in runs and in the original denominator.
- Logs keep expected and observed progress. A duplicate primary request for each of the three initial corrected cases reused a completed receipt. A clean table check and one full representative solve do not constitute a complete campaign rerun.

## Incidents retained

The first archive check used the wrong base for part of the earlier manifest and was rerun against the correct roots. Initial helper generation matched a method of the same name as the graph Laplacian and failed to import. The vendor extraction was corrected before solving. A positional scorer post-check, a carriage-return parsing issue, a pandas column-access error and a mask assertion were fixed at the verification or analysis layer. The optical mask test now checks constancy of the full nonzero mask and applies the originally locked largest component. The original ranking utility underflowed. Its result and the stable pre-outcome check are both retained. No numerical threshold was relaxed.

## Reproduction

The external bundle JSON records the actual result of a clean extraction, checksum verification, core table rebuild, pair-decision consistency check and one R00 V9430 32³ bath trajectory. Use README.md for the commands. The portable subset omits the separately licensed bulk raw observations and most intermediate arrays. It includes the frozen comparisons, processed observations, hashes and source links. No fresh label gathering, retuning or new historical scoring is part of that command.
