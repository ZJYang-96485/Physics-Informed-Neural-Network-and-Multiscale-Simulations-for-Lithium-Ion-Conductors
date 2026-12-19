# Does excluding early open-wall cases change the result?

This sensitivity analysis keeps the forecasts fixed. Each initially accepted reference stays at 128³. The others enter only after both finer checks pass and then use 160³. This deliberately mixes resolutions. It tests selection sensitivity and does not replace the original score. The all-depth analysis followed inspection of the primary test. Only the original middle-depth forecasts were frozen prospectively. The reconstituted middle-depth values agree with all 72 earlier coarse and ridge records to within 10⁻⁵ µmol m⁻² s⁻¹.

Each value is an equal-weight mean of the two network MAEs in µmol m⁻² s⁻¹. Ranges in parentheses are the two network results. Counts are matched comparisons per model. For the two contrasts, subtract predictions within each network and depth before scoring. Each comparison uses one time and charge. Wall means open minus blocked. Texture means F minus R. The 0.4 Ah observation occurs at 144 s.

| Quantity | Clock | Original → updated / total | Coarse | Ridge |
|---|---|---:|---:|---:|
| RMS | 100 s | 29 → 36 / 36 | 0.1405 (0.1336–0.1474) | 0.0826 (0.0777–0.0874) |
| RMS | 0.4 Ah | 34 → 36 / 36 | 0.1397 (0.1330–0.1463) | 0.3444 (0.3429–0.3459) |
| RMS | 900 s | 36 → 36 / 36 | 0.1548 (0.1540–0.1555) | 5.1587 (5.1266–5.1908) |
| Wall | 100 s | 5 → 12 / 12 | 0.0179 (0.0099–0.0259) | 0.0204 (0.0142–0.0266) |
| Wall | 0.4 Ah | 10 → 12 / 12 | 0.0181 (0.0105–0.0256) | 0.0233 (0.0179–0.0286) |
| Wall | 900 s | 12 → 12 / 12 | 0.0265 (0.0229–0.0300) | 0.6219 (0.6206–0.6233) |
| Texture | 100 s | 13 → 18 / 18 | 0.0512 (0.0168–0.0856) | 0.0781 (0.0285–0.1277) |
| Texture | 0.4 Ah | 16 → 18 / 18 | 0.0477 (0.0100–0.0854) | 0.0984 (0.0506–0.1463) |
| Texture | 900 s | 18 → 18 / 18 | 0.0376 (0.0142–0.0610) | 0.3523 (0.3480–0.3565) |

The sign test is stricter for this mixed-resolution sensitivity analysis. The contrast must exceed the sum of absolute mesh and step changes in each arm. Neither the range nor this deterministic band is a confidence interval. [Field references](../results/Secondary_fields.csv) · [Matched contrasts](../results/Secondary_contrasts.csv) · [Bias, directions and counts](../results/Secondary_by_clock.csv) · [First-pass results](Coverage.md)
