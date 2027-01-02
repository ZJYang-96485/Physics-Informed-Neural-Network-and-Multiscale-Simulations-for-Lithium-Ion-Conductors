# 24R Windows · Which transport differences survive a cheaper calculation?

**Retrospective review of 24Q.** A ridge correction estimated the voltage change from moving reactive area more closely than a constant correction on all eight historical grain networks. The same approach made average peak-current error worse. The original 24R run stayed on storage hold. This review rechecks archived fields, tables and pilot calculations. Fresh grain networks, 3D field predictions by ML and independent experimental validation remain open.

[Decision and limitations](DECISION.md) · [Exact starting conditions](STARTS.md) · [Reproduce the tables](REPRODUCE.md) · [Two example curves](data/two_traces.csv) · [All 192 case summaries](data/cases.csv)

![A matched example of surface lithium lag during a pulse and rest, followed by the per-network change in voltage and peak-current errors.](review.svg)

**a** In the same simulated D48 particle, moving 14.978 µm² of reactive area to the slot reduces the gap between bulk and surface Li at the end of charging from 40.78 to 30.66 mol m⁻³. Each curve connects 75 archived samples, including both sides of the interruption at 240 s. Gray shading marks zero applied current. **b–c** Each row is a grain network. Positive values mean lower mean absolute error (MAE) with ridge than with a constant correction. Grid 0 and grid 1 use the same physical geometry at two fine-grid placements. Pointwise peak changes are in percentage points (pp). The two placements are numerical checks on the same eight networks.

## Where the shortcut helped

The input is a 32³ calculation. The reference is a 64³ calculation. Each test fold holds out a whole network across both histories, both textures and both access masks. The primary placement has 32 contrasts per output, four per network.

| 240 s comparison | Raw MAE | Constant correction MAE | Ridge MAE | Networks where ridge beats constant |
|---|---:|---:|---:|---:|
| Blocked minus area swap, potential (µV) | 4.713 | 1.833 | **1.284** | 8/8 |
| Blocked minus area swap, surface lag (mol m⁻³) | 0.298 | 0.116 | **0.081** | 8/8 |
| Area swap versus blocked, change in peak current density (pp) | 2.325 | **2.004** | 2.178 | 5/8 |
| Texture F minus R, potential (µV) | 1.938 | 1.676 | **1.006** | 6/8 |

The voltage gain of 0.549 µV is smaller than the 1.721 µV mean absolute change between reference placements. Raw predictions already got the sign right for every area swap. The model mainly improves magnitude here. The results support further tests on unseen networks with realistic grains. They do not establish reliable rankings.

[Both placements](data/metrics.csv) · [Held-network results and coefficients](data/parents.csv) · [Predictions](data/predictions.csv) · [Paired solver timings](data/timing.csv)

## What still limits the engineering claim

- **Grain size.** At 50 nm sampling, the nine-grain particle gives a median section diameter of 1.448 µm. The measured NMC811 Site 5 median is 0.370 µm. The exposed 800-site control reaches 0.361 µm but misses the measured 90th percentile by 22%. [Section data](data/sections.csv)
- **Flux.** Across 32 conditions from one EBSD map, the largest loaded vector discrepancy on refinement is 3.84%. The largest relative discrepancy for the small through-thickness component reaches 38.61%. [Mesh checks](data/mesh.csv)
- **Charging.** Under the 10 A ceiling, the separate 5.1532 Ah M50 reference reaches at most 58.51% from 10% in 900 s. The archived voltage-limited simulation reaches 57.64%. The target remains 80%. [M50 cases](data/m50.csv)

**Decision for 24S.** Verify the weakest signed component on matched, independently mapped structures before using a surrogate to rank candidate designs. A separate engineering decision is required on the charge budget.
