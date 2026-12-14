# Does Bayesian acquisition improve the shortlist?

**GO for a closed feedback experiment. NO-GO for a Bayesian advantage.** The full protocol used four fresh pools of 50 parents each. Each policy knew the same low-cost screen and six starting labels, then paid for ten more attempts. The 4 μm search excludes generated cracks and varies texture, grain shape, grain count and pores. This restricted, finite search cannot identify a global optimum.

A batch of six policy choices was frozen before each round. Each model saw only its own previous labels. If another policy already paid for the same deterministic calculation, the implementation reused that result and charged its observed duration to both ledgers. This creates 384 policy-level label exposures and 126 distinct references. All 126 passed the scalar and time screens. Search qualification is narrower than the subsequent spatial and transient checks.

The [registered utility](../logs/Search_Registration.json) balances nominal through-flow, through-flow at triple resistance, uptake time, peak heterogeneity and solid fraction. The five-objective front includes 22 of the 126 referenced candidates. It is conditional on the observed subset. The two-dimensional dominated area instead integrates stressed G versus negative uptake time from reference (0, −0.6). It is a separate diagnostic.

| Policy | Mean best score | Mean area | Mean charged seconds |
|---|---:|---:|---:|
| Direct expected improvement | 0.35854 | 0.16269 | 49.16 |
| Hybrid expected improvement | 0.35854 | 0.16348 | 49.23 |
| Coarse physical screen | 0.35854 | 0.16159 | 48.69 |
| Physics heuristic | 0.35854 | 0.16151 | 49.32 |
| Maximin | 0.35206 | 0.16340 | 49.28 |
| Random | 0.33503 | 0.15450 | 48.90 |

The simple heuristic favors the directional Voigt estimate and spanning paths and penalizes x-normal boundary area and orientation changes. Direct expected improvement fits the score. Hybrid expected improvement fits the correction to the low-cost score. Acquisition uses a Matérn 5/2 kernel on standardized candidate features. [The forecast ledger](../data/Bayesian_Optimization_History.csv) retains known IDs, proposal hashes, costs, predictions and incumbents. Heuristic and random forecast columns record the available screen and carry zero model uncertainty by convention.

The four leading policies converged to V9313, V9430, V9548 and V9618 in the respective pools. Coarse screening reached mean best 0.358 after one proposal, versus 0.333 for direct expected improvement. Tiny area differences across four paired pools are inconclusive. Keep coarse screening as the default. Use GP correction to prioritize close calls and assign fresh high-resolution checks.

[Independent confirmation](../data/Independent_Selection.csv) · [Observed Pareto set](../data/Candidate_Pareto_Front.csv) · [Final response update](../data/Feedback_Audit.csv)
