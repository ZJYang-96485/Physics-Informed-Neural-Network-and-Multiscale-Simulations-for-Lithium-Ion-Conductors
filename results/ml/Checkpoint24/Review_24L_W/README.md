# 24L-W | Can we predict how a slot redirects lithium flow?

**Keep microstructure selection on hold.** On six new networks the 64³ solver met the signed-flux target only when its reference used the same frozen voxel geometry. The original model, which redraws the particle at each mesh, failed on all six networks. The concentration pattern is a better candidate for imaging than local flux, provided the two images can be registered accurately.

[One-page decision](START_HERE.pdf) · [Ten figures](figures/Contact_sheets.pdf) · [Results by parent](parent_decisions.csv) · [Results by texture](decision_summary.csv) · [Methods and equations](reports/Methods.md) · [Detailed findings](reports/Findings.md) · [Figure guide](reports/Figure_guide.md)

## What changed the verdict

Each of D113–D118 contributed two texture assignments. Each must pass the full-particle and near-slot tests. The following percentages are medians of the 24 individual conservative bounds at 900 s. The two textures and two regions are paired within each of six networks.

| 64³ prediction | Reference at finer meshes | Median bound | Both regions passed | Both textures passed |
|---|---|---:|---:|---:|
| Original raster | Original raster | 13.28% | 0/12 | 0/6 |
| Original raster | Fixed geometry | 17.06% | 0/12 | 0/6 |
| Fixed geometry | Original raster | 20.91% | 0/12 | 0/6 |
| Fixed geometry | Fixed geometry | **7.36%** | **12/12** | **6/6** |

The fixed model repeats 32³ grain, solid and slot labels at every resolution. Its worst selected bound was 8.85%. This secondary test was locked before the new references were opened. It establishes discretization accuracy on that specific geometry. It leaves physical shape error unresolved. A separate coupled solve failed to preserve the original face totals. Its current reconstruction and any learned replacement remain unqualified.

[![Maximum conservative bound across both regions for the two geometry assumptions](figures/08_replication.png)](figures/08_replication.pdf)

## Where the interaction occurs

The signed vector measures how opening the slot changes the difference in lithium flux between two extraction histories. The sections below show D113F at 900 s. The last column tests whether the local signal leaves room for a forecast error after accounting for numerical uncertainty.

[![Three orthogonal sections through simulated D113F](figures/04_sections.png)](figures/04_sections.pdf)

## What an image could test

With 100 nm blur and independent shifts through ±25 nm, **11 of 12** new texture cases retained a positive 900 s concentration margin. D116R switched sign under opposite shifts. For the tested offsets through ±10 nm all 12 stayed positive. The weakest margin of 37.39 mol/m³ gives a provisional combined-contrast standard error goal of 12.46 mol/m³. This is a simulated imaging sensitivity, without detector or experimental validation. [Spatial exchange table](spatial_contrast.csv) · [Offset sensitivity](results/fresh_offsets.csv)

[![Sensitivity to image registration, including D116R](figures/07_alignment.png)](figures/07_alignment.pdf)

**Next experiment.** Keep one continuous particle and slot description, conserve areas and partial volumes across meshes, and repeat the D48 outline control and D116R alignment test. Verify the measurement error of a repeated aligned image pair before comparing textures. No full-cell charging claim follows.

## Review the evidence

- [Four geometry combinations](results/nested.csv) and [original benchmark](results/benchmark.csv) give the numerical tests behind the decision. [D48](figures/09_outline.pdf) separates the effects of the grain map and particle outline on one exposed network.
- [Frozen forecasts](protocol/all_forecasts.json) record the prospective cases and file digests. [Failures](reports/Failures.md) and [tighter grain checks](results/grain_retests.csv) preserve adverse outcomes.
- [Verification instructions](reports/Verification.md) cover the CPU replay, ten reproducible plots and [SHA-256 checksums](INDEX.sha256). [Simulation accounting](results/verification.json) covers 980 trajectories and 232,820 implicit steps, including controls.

This review contains simulated particle results. It cannot establish experimental performance, whole-cell charging behavior or a preferred texture.
