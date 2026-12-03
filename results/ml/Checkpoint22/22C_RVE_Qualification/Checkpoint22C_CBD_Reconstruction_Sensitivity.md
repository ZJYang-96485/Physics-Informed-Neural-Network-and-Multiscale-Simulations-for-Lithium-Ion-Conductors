# Checkpoint 22C — Paired reconstruction, BC and segmentation sensitivity

## Paired CBD reconstructions

Each largest-size omega = 0.99 ROI is compared with its exact omega = 0.01 counterpart: same octant, origin, side length, axis, BC and AM mask. Original source hashes and verified voxel registration are retained. These are paired **computational reconstruction** scenarios, not independent measured CBD microstructures.

| Direction | Accepted_pairs | Median_signed_change | Minimum_signed_change | Maximum_signed_change | Maximum_symmetric_difference | Pairs_over5pct |
|---|---|---|---|---|---|---|
| z | 8/8 | -15.2% | -18.9% | -13.3% | 18.9% | 8 |
| y | 8/8 | -14.4% | -16.5% | -12.8% | 16.5% | 8 |
| x | 8/8 | -13.9% | -17.8% | -12.5% | 17.8% | 8 |

The signed change uses(f_omega = 0.99/f_omega = 0.01−1). The 5% robustness decision usesabs(difference)/max(abs factors). Original pore and CBD fractions for both members are in every paired row. The reconstructions change both spatial arrangement and slightly the phase volume fraction; the entire response difference cannot be attributed to placement alone. No reconstructions are averaged into a preferred answer.

`CBD_spatial_sensitivity_summary.csv` reports mean, median, SD and min/max of the paired sensitivity across spatial blocks. This describes reconstruction sensitivity within one image; it is not a probabilistic uncertainty interval or a claim that either reconstruction is physically correct. [Source/physical context](https://doi.org/10.1149/2.0731814jes).

## Boundary conditions

At the largest size, omega = 0.01 is solved again with transverse-periodic faces and unchanged normal reservoirs. These are finite-domain BC comparisons, not a full-periodic homogenization corrector.

| Direction | Accepted_pairs | Median_symmetric_difference | Maximum_symmetric_difference | Pairs_over5pct |
|---|---|---|---|---|
| z | 8/8 | 2.9% | 4.6% | 0 |
| y | 8/8 | 3.1% | 4.1% | 0 |
| x | 8/8 | 3.2% | 4.6% | 0 |

All 24exact BC pairs remain visible. If any symmetric difference exceeds 5%, a unique boundary-independent response is not promoted. Signed changes relative to insulating faces are also stored to distinguish the size of the response change from the symmetric decision metric.

## Segmentation stress

The preselected opposing octants areO000 andO111. One-voxel occlusion uses CP22B's6-neighbor erosion with open ROI cuts; dilation is restricted to non-AM voxels. Every worker verifies that no original AM voxel becomes accessible. Native voxel thickness is 398 nm; original images remain unchanged.

Execution gate:`permitted_primary_passed_and_budget_remaining`. Attempted segmentation cases: 12 of 12. For attempted cases, the reference and scenario factors, accessible fraction, signed/symmetric changes and numerical status are in `segmentation_sensitivity_results.csv`. Unattempted cases remain marked, not silently inferred from 22B.

Signed changes relative to each unperturbed block are summarized below. Each scenario has six direction/block responses from two spatial blocks, not six independent specimens. Both stresses have substantial effects even at the largest ROI.

| scenario | min | median | max |
|---|---|---|---|
| dilate_pore_into_CBD | 39.9% | 45.2% | 48.0% |
| occluded_one_voxel | -38.7% | -38.1% | -33.7% |

These are deterministic segmentation stress scenarios. They are not calibrated error bars, not independent image specimens, and not proof that the true pore boundary lies within one voxel. Unresolved subvoxel pores, CBD permeability and saturation remain physical uncertainties after any geometric sampling success.
