# Checkpoint 22C — Spatial heterogeneity and representativeness

## One image, eight spatial blocks

The eight largest cubes are spatial subvolumes of a single acquired specimen, not eight independent electrode specimens. Their separate solves impose independent reservoir boundaries. They tile100% of the 252³ voxel image. Tiling the image does not make their responses equivalent to a full-image coupled transport solve.

## Descriptive distribution at 126³

| Direction | Mean | Median | SD | CV | Minimum | Maximum | Relative range | Accepted |
|---|---|---|---|---|---|---|---|---|
| z | 0.270 | 0.270 | 0.019 | 6.9% | 0.244 | 0.293 | 16.9% | 8/8 |
| y | 0.267 | 0.265 | 0.016 | 6.1% | 0.243 | 0.294 | 17.2% | 8/8 |
| x | 0.255 | 0.251 | 0.017 | 6.7% | 0.229 | 0.274 | 16.4% | 8/8 |

SD and CV describe heterogeneity within the sampled image. No inferential confidence intervals, t-tests or assumptions of independent experimental replication are used. The location gate requires all eight accepted values and(max−min)/max<=5% in each direction. Missing/rejected records invalidate promotion rather than being dropped.

## Has larger sampling reduced the 22B variation?

| axis | CP22B_72vox_three_location_relative_range | CP22C_96vox_eight_octant_relative_range | CP22C_largest_eight_octant_relative_range | matched_CP22C_relative_range_reduction |
|---|---|---|---|---|
| z | 23.8% | 22.6% | 16.9% | 25.1% |
| y | 25.6% | 27.0% | 17.2% | 36.5% |
| x | 24.6% | 23.7% | 16.4% | 30.6% |

Only the 22C size comparison uses the same eight octant centers. The 22B 72³ result sampled three different locations; its24–26% range is historical context, not a matched control or an independent statistical benchmark. Positive within 22C reduction indicates less spread at the larger size; negative values indicate greater spread. Neither by itself satisfies the strict 5% location criterion.

## Physical scope

The 100.296 µm imaged through-thickness span is 62.7% of the nominal160 µm coating thickness. Its precise position relative to the coating surfaces is not newly established. A single image cannot demonstrate whole-coating gradients, between-specimen variability, wetting/saturation or experimental rate performance.

The scientific distinction between parameter-level representativity and electrochemical-response representativity is consistent with [Usseglio-Viretta et al.2025](https://doi.org/10.1149/1945-7111/adee50). That study's sizes/rate-dependent thresholds are not imported as criteria or labels here. This checkpoint uses the pre-registered 5% project rule and the available source geometry only.

If spatial convergence fails, the correct outcome is a set of numerically accepted local responses plus quantified heterogeneity. A single mean must not be promoted as a representative training label or electrode material property.
