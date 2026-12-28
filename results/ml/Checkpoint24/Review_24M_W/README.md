# 24M-W · Can a coarse particle model predict lithium transport?

**A calibrated model predicted the average lithium deficit at the wetted surface. Local flux directions remain uncertain.** The two results answer different questions. The surface model averages over exposed faces, while the local test must preserve the signed vector field as the mesh changes.

[Executive review · 3 pages](START_HERE.pdf) · [Figure atlas · 17 pages](figures/Atlas.pdf) · [Contact sheet](figures/Contact_sheet.png) · [Physics and equations](reports/Methods.md) · [What changed since 24L](reports/Failures.md)

## 1. Predicting the response of a new particle

Six simulated grain networks (D119–D124) each contributed two textures, two wall conditions and two withheld current waveforms. Each of the 48 comparisons required both mesh placements to pass. The independent sample size is **six networks**. The calibrated models used three additional coarse histories on each new particle. Their performance depends on access to that calibration.

| Inputs | Mean error vs. 48³ | Passes | Mean error vs. 64³ | Passes |
|---|---:|---:|---:|---:|
| Area alone | 11.38% | 22/48 | 11.58% | 22/48 |
| Orientation and geometry ridge | 3.61% | 46/48 | 3.97% | 46/48 |
| 16³ calibration with ridge | 2.93% | 48/48 | 3.47% | 48/48 |
| **24³ particle calibration** | **2.44%** | **48/48** | **2.99%** | **48/48** |

Error is the time-weighted RMSE of surface lag divided by the reference RMS lag. Passes include numerical allowances and a separate endpoint test. The 24³ calibration reduced error by **8.94 percentage points** versus area alone (paired 95% bootstrap interval across networks, 5.32–13.09). The finer reference repeats the same comparisons. At 900 s the model recovered all 22 resolved texture signs. Two D123 ramp contrasts remained unresolved.

[Study design and baselines](reports/Transfer.md) · [Reference sensitivity](reports/Refinement.md) · [Scores](results/fresh_scores.csv) · [Paired decisions](results/paired_decisions.csv) · [Network intervals](results/paired_bootstrap.csv) · [Texture signs](results/fresh_signs.csv)

![Model errors on the six held networks](figures/Transfer.png)

The [forecast record](results/fresh_lock.json) contains the split, input descriptors, fitted coefficients and checksum of the [frozen predictions](results/fresh_predictions.csv).

## 2. Where spatial averaging hides error

On development particle D48, only **4 of 16** native 128³–160³ comparisons passed at 900 s. Averaging the fine field onto coarser cells yielded 16 of 16. The signed wall-by-history interaction had a median error of 4.37% before numerical allowances and 10.96% after them. Only one of eight adjusted errors fell below 10%. The native reference failed qualification, so the viewer is diagnostic. These results cannot support design ranking or an experimental charging claim.

[Local field analysis](reports/Fields.md) · [Mesh tests](results/admission.csv) · [Interaction tests](results/H_decisions.csv) · [Geometry](geometry_audit/Report.md) · [Grain contacts](gb_sensitivity/Report.md) · [Earlier evidence](history/Historical_reassessment.md)

![Comparison of native and averaged mesh checks](figures/Admission.png)

## 3. Inspect the particle and plan the next measurement

- For an interactive view, download [D48_fields.html](viewer/D48_fields.html) using **Download raw file**, save it with the `.html` extension and open it locally in a desktop browser. The [viewer guide](viewer/README.md) and [static sections](viewer/D48_sections.pdf) explain the fields.
- The [imaging study](imaging/README.md) tests how registration and path length affect a projected concentration signal. Use repeated same-state scans with fixed fiducials before interpreting small changes in wall access.
- The [D48 development archive](W_to_I.zip) contains four 32³ calibrations and replay code for one exposed particle. Read the [scope and units](W_to_I/REPORT.md) first. This packet is separate from the six-network 24³ test. No cell-to-particle assignment was performed.

[How to check this review](reports/Reproduction.md) · [Campaign verification](reports/Verification.md) · [Source hashes](Provenance.csv) · [Review checksums](SHA256SUMS.txt)

The archive retains the full run locally. This review includes selected tables, figures, protocols and reports. References to omitted run files in the reports describe the original local analysis.
