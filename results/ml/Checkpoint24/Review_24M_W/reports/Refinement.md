# Do the results survive a finer reference?

**Yes for the calibrated mean lag under the two tested commands.** A second reference confirmed the main decisions. The geometry and orientation ridge still missed the two D121 open R cases. Two D123 texture signs remained indeterminate at 900 s. Errors generally changed, even for passing models.

[Figure](../figures/Refinement.pdf) · [Every change](../results/resolution_changes.csv) · [Sign changes](../results/sign_changes.csv) · [All additional scores](../results/fresh64_scores.csv)

After primary scoring we kept the 24³ predictions, ridge coefficients, calibrations and every baseline frozen. We added 192 fresh-network runs at nominal 64³ and half steps at 48³ across all 6 × 4 × 2 × 2 combinations. Each used the original 48³ nominal trajectory for the lower comparison. This is a numerical sensitivity on the existing six networks. No test cohort was added or substituted.

| Model | Raw mean, 48³ → 64³ | Maximum adjusted, 48³ → 64³ | Complete passes, 48³ → 64³ |
|---|---:|---:|---:|
| Area only | 11.38% → 11.58% | 27.48% → 27.54% | 22 → 22 |
| Inherited | 7.88% → 7.72% | 15.95% → 15.72% | 24 → 32 |
| Orientation ridge | 3.61% → 3.97% | 11.08% → 10.43% | 46 → 46 |
| 16³ calibrated | 5.13% → 5.71% | 9.97% → 9.37% | 48 → 48 |
| 16³ with ridge | 2.93% → 3.47% | 6.93% → 6.42% | 48 → 48 |
| 24³ calibrated | 2.44% → 2.99% | 6.13% → 5.52% | 48 → 48 |

Reduced mesh movement can lower the guarded ratio even while the raw mean error increases. The 24³ model illustrates both effects. Its worst guarded endpoint fell from 273.26 to 210.27 mol/m³. The inherited comparator gained eight passes. These numerical decisions cannot be generalized to a new wall law or continuous geometry.

At 900 s, the orientation ridge still predicts positive F minus R for both D120 open cases. The 64³ reference gives −28.56 and −9.66 mol/m³ for interrupted and ramped extraction. The D123 ramp remains unresolved at both wall settings. Across the modeled time span, two D120 open-wall means became distinguishable from zero. Their numerical intervals are [−36.37, −8.36] and [−29.57, −6.71] mol/m³. The primary 48³ table retains the original unresolved calls.

**Separate D48 check.** The 32³ models in the development handoff were also evaluated at 64³ with a 48³ half-step control. All 16 B/O placement, command and arm combinations passed. Mean raw error was 2.01%, worst guarded error 3.70% and worst guarded endpoint 204.94 mol/m³. The [scores](../results/held64_scores.csv) are conditional on that family and keep the exploratory P control out of the handoff.
