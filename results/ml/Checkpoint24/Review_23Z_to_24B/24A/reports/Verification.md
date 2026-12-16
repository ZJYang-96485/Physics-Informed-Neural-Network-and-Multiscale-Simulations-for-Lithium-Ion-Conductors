# Verification record

## Endpoints and runtime

The original UTC start was 2026-12-15T23:57:08.913174+00:00. The hard deadline was 2026-12-16T07:57:08.913174+00:00. The time zone was America/Chicago. The receipt scan ended at 2026-12-16T01:00:39.375098+00:00. Exact total elapsed time including packaging is in logs/Closeout.json beside the production bundle. The original clock was never restarted.

The four planned tiers completed with 45, 54, 36 and 126 primary conditions. Nine separate rate-adjusted mouth controls correct the quarter-area mismatch. The 3 × 3 design settings use three parents, and the fresh tests use six. Repeated conditions and verification grids do not add independent specimens. All 117 inherited loads have a history map. There are 351 linked historical trajectory records. The particle analysis includes new trajectories, direct checks of old own-filling events and separate cap solves. See mapping (local) and historical digests (local).

- Verification of job receipts (local) covered 1,995 jobs, 1,993 completed jobs, 2 rejected patch requests and 12,580 output hashes. Receipts link the physical specification, time, code, physical inputs, numerical thresholds and result files. Separate queue locks and prediction hashes define the experimental and model splits.
- Measured process CPU for the scientific solves and synchronized frame integration was 1.948 CPU h. CUDA event time was 2298.0 s. Solver worker wall seconds sum to 7948.2, with concurrency across workers. CUDA time overlaps CPU and wall time. CPU figures do not estimate uninstrumented rendering, downloading or other desktop processes. The two CPU replay runs are accounted for in the final local record.
- Grid and device [timings](../results/timing.csv) include assembly and failed attempts in the separate receipt table. AC was available at all sampled checkpoints = True. Sampled peak GPU temperature was 77 °C. Minimum available memory was 13.14 GiB. Software versions are in software.json (local).
- The training rule and assignment were preserved. The initial forecast froze at 2026-12-16T00:12:49.254672+00:00, before the first Tier 3 fine job at 2026-12-16T00:12:56.081046+00:00. The union finished at 2026-12-16T00:18:07.306418+00:00. The update froze at 2026-12-16T00:18:19.461731+00:00, before the first new-parent fine job at 2026-12-16T00:18:22.111623+00:00. The latter jobs ended at 2026-12-16T00:26:08.842006+00:00. On verification inputs the summed worker times were 62.10 s coarse, 1196.92 s fine and 626.74 s for time refinement. See [case costs](../results/verification_costs.csv) and [policy charges](../results/policy.csv).

## Diagnostics and exclusions

All completed solver jobs maintained concentration and wall extrema between 0.000000 and 1.000000. The maximum recorded step, cumulative and balance departures were 1.34e-14, 8.08e-13 and 1.77e-11. The maximum local residual was 2.86e-10. All original Tier 0–3 matched 80% event fields passed the local checks. The result does not admit the earlier 45 rejected startup maps.

**After scoring, did finer resolution change the close decisions?** For the 75% nominal mouth band at half exchange and β = 0.06, the first grid left all six narrow-to-intact comparisons unresolved. The 32³ → 64³ check at half the step with the same wall masks resolved all six. Narrow saved 1.94–2.66% (mean 2.38%). Wide was 4.26% slower on average. All six narrow-to-wide comparisons favored narrow. These follow-up conditions are a sensitivity of the existing six networks. The initial predictions (local) remain unchanged. The actual narrow and wide coverage was 75.2033% and 75.0000%. [Refined pairs](../results/solver_pairs.csv) include the sealed twins, and [Plate 15](../figures/15_Resolution.pdf) shows both grid levels.

The original full-wall grid had a sign reversal for S1 at β = 0.02 and relative rate 0.5. The additional switch sweep found a second reversal in S3 at β = 0.06 and relative rate 0.5625. For each, the fine time gap is intact minus wide. Compare it to the combined time and mesh movement in the same units.

| Parent | β | Rate | Grid | Gap | Allowance | Decision |
|---|---:|---:|---|---:|---:|---|
| S1 | 0.02 | 0.5000 | initial | +0.000831 | 0.008668 | flip |
| S1 | 0.02 | 0.5000 | recheck | +0.001215 | 0.003602 | unresolved |
| S3 | 0.06 | 0.5625 | initial | +0.000258 | 0.008709 | flip |
| S3 | 0.06 | 0.5625 | recheck | +0.000599 | 0.003639 | unresolved |

The original reversal remains in the score table. A follow-up gap within the combined allowance cannot support a preference. [Fields](../results/flip_tests_fields.csv) and [differences](../results/reversal_check.csv) retain both tests.

### Failures retained

1. The initial protected-data audit needed a missing Python zipfile import. It resumed against the original fingerprints. The prior 23Z zip matches 2,034 of 2,035 archived members. Its logs/final_git.json snapshot has the same HEAD but reports 11,210 untracked entries, versus 11,241 at 23Z final closeout. This is the sole pre-existing discrepancy. The 24A before/after discrepancy sets are identical. The live 23Z file digest agrees with its frozen pre-run value. No baseline was regenerated.
2. Several publisher endpoints failed. Retrieval records (local) retain HTTP status and fallback attempts. Alternate article content, source supplements and repository APIs supplied the core benchmarks. Restrictions on physical interpretation remain in [Scope and evidence](Scope_and_evidence.md).
3. Two S1M proposed strip masks had zero connected faces out of 468 selected. Both were rejected before integration. The alternate layout (local) prioritizes the opening rim and has a separate ID, hashes and connectivity test. It contributes only to the centered sensitivity. Two original transverse y cap masks exceeded the conductance change limit. The 32³ → 64³ checks passed. The original flags remain in anisotropy.csv.
4. The initial scoring script finished the forecast and group score files then requested a nonexistent ratio column when grouping the final rankings. The separate correction (local) checks both locked files and every scored forecast against the receipt truth. It pairs widths by registered layout and local rate because realized area fractions differ. No forecast, algorithm, acceptance rule or simulated outcome changed.
5. The first quarter-rate crosswalk used the first matching axial geometry and rate, which selected β = 0.02. Its discrepancy exposed a missing resistance key. The corrected crosswalk requires β = 0.06, checks the sealed comparator for every family and verifies all six axial reruns within 10⁻⁹ µm². This correction affects the provenance table only.
6. The first rendered guide required a corrected PDF link key. A math-text label in Plate 2 was simplified to avoid clipping in the SVG browser. The final pass rendered all 15 SVGs in offline Edge, checked every 600 dpi TIFF pixel against a fresh PDF raster, checked PNG dimensions and decoded 254 movie frames. Two encoded frames represent each of 127 qualified physical times. See media checks (local).

7. The first clean archive passed file hashes but a shared kit dependency, run24a.py, was missing at import. Its extraction and failure log were retained. The package now includes the helper, and the live verification record is the acceptance check for the replacement.

### Protected state

The initial (local) and post-run (local) hashes verify 51,989 protected files and 3,275 distinct additional fingerprints with zero mismatches. Git fingerprints (local) include branches, index, tracked, staged, unstaged, ignored and untracked state outside the Checkpoint24 output directory. The original state is preserved. No commits, pushes, publication or cleanup were performed.

No planned primary numerical tier remains pending. Independent matched NMC811 transport validation, calibrated kinetics, growing NMC microstructure and a defined full-cell charging experiment remain open scientific requirements.
