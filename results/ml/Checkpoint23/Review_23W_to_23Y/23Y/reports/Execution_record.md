# Execution and verification

The approved local ceiling was eight hours including reporting. The campaign began at 13:36:42 CST on 15 December 2026. At this report snapshot the elapsed time was 85.0 min. The final verification receipt beside the ZIP records elapsed time through clean extraction and replay. All times in the JSON receipts use UTC. The measurements below are specific to this machine and workload.

## What ran

| Scope | Evidence |
|---|---|
| Planned loads | 657 completed out of 657, including 144 pilot, 432 reserved, 54 core size and 27 optional. There are no pending load IDs. |
| Primary refinements | 1,656 distinct solves over 309,793 recorded steps including steady solves. The fine row for each load accounts for 123,613 of these steps. |
| Primary event checks | 1,683/1,683 passed the scalar and field tests. 1,683 also passed the regional criteria at the specified states. |
| Additional conductance | 192 more 64³ solves on the original orientation assignments. These do not change the primary totals. |
| Numerical receipts | 1,999 complete solver jobs, 338,141 steps including early diagnostics and unbounded controls, 8,593 job outputs checked. |
| Negative controls | 18 raw diagnostic runs failed bound criteria. They remain outside the prediction and ranking sets. |
| Resource totals | 12.706 summed process CPU-hours for the numerical receipts, including host time for CUDA. The GPU event intervals sum to 0.420 hours. |
| Primary resources | 8.407 CPU-hours and 0.233 hours of CUDA event intervals. |
| Analytical tests | 18 separate oblique-diffusion runs, 41.62 additional CPU-seconds. |
| High-water measurements | Maximum single-process working set 5371 MB. Maximum recorded device allocation 929 MB. Minimum sampled available RAM 5.42 GiB. Maximum sampled GPU temperature 86 °C. |
| Runtime guards | All 85 periodic samples on AC power. Guarded high-memory starts. Approximate free-volume change 17.51 GiB through this snapshot. |

The receipt sum excludes the separate analytical tests, data wrangling, preflight, figures, reporting, waits and clean replay. CPU and device times overlap. CUDA events include solver-loop synchronization. Do not add the two or treat their sum as elapsed time. Working sets use the per-process lifetime high-water mark and may carry over between jobs. Sampling cannot rule out brief excursions between readings. See [per-job results](../data/solver_receipts.csv) and [cost breakdown](../data/solver_cost.csv).

The host used Python 3.13.5 with NumPy 2.1.3, SciPy 1.15.3 and scikit-learn 1.6.1. The large aligned checks used an existing isolated PyTorch 2.15.0+cu132 installation and the RTX 5080 Laptop GPU in double precision. The separate host and device checks use the same master geometry. No driver installation or environment rebuild was performed.

## Integrity and qualification

The preflight and final audits agree on 40,869 protected path hashes. The Git branch is main at 33cc58912ee826a71eff970a8995e92d24bee163. Tracked status was clean. The entire porcelain listing including previously untracked material and the new run directory is unchanged from the preflight snapshot taken after directory creation. No commit, push or external message was made. [Preflight](../logs/pre_history.json) · [Postflight](../logs/post_history.json) · [Solver audit](../logs/audit.json)

The direct step audit found primary state extremes of -4.713e-10 and 1. Maximum inventory, step or global imbalance was 1.070e-11. Maximum applied local or constitutive residual was 1.082e-10. The largest reported defect against the original unrepaired law was 9.283e-01. The latter quantifies operator change, so it must not be relabeled as a residual of the repaired operator. Early vector fields were tested separately. [Direct checks](../data/primary_step_checks.csv)

The prediction ledger verifies the primary model inputs and timestamps before fine and doubled-step labels. The extension verifies both its own training hashes and its new forecast cutoffs. The four field exports were independently tested for signed face balance, wall and sheet laws, vector recovery, magnitude, half uptake and bath flow from the NPZ values. [Field checks](../data/field_independent.csv) · [Detailed numerical receipt](../logs/detail.json)

## Exceptions and limits

- During development the geometry array broadcasting and repeated nuisance inputs were corrected before the affected forecasts were sealed. The Chien replay needed a historical path correction, separately logged in [the amendment](../locks/regression_amendment.json). No Cell 2 recalibration followed.
- The 23Y case generator and seed check validate the plan, not physics. Only the generated O/S inputs are new. Control masks, literature figure trends and the two Chien cells were previously seen.
- The first raw ZIP range pass missed 16 directories. Bounded retries completed the listing, including a repository download endpoint for the final HTTP 500. No usable per-pulse Raju table was recovered. Access limitations and the supplied Fig. 2 byte-string array preclude stronger inferences.
- The frozen optical sign failed. Printed axes, reduced traces and the later sign diagnostic remain separate. The optical archive has no verified current-to-frame mapping, independent registered orientation map or normal interfacial current.
- Coarse startup vector failure, unresolved numerical margins, held-out ML interval undercoverage and the larger-size peak-transfer failure remain in the record. No threshold was relaxed to recover a result. The resistance, external ML, general 3D field and electrode-level claims still need measurements.
- The review ZIP excludes original third-party deposits and the large working histories. The standalone checker verifies the included inputs, fitted-model predictions, scores, margin tests, four fields and three recomputed CPU jobs. It is a bounded reproduction check. The hash and verification receipt are written next to the ZIP to avoid a circular checksum.
