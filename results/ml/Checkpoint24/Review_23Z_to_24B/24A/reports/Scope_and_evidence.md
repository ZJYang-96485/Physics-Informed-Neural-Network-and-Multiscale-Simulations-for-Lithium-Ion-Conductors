# What can the measurements establish?

**The search found no independent batch with measured axial transport and a registered three-dimensional lithium field for the proposed NMC811 designs.** A single-crystal component test favored geometry for predicting a fitted interfacial resistance. A second experiment exposed a failure to transfer an optical relaxation model between rates.

The original team presentation links material data, machine learning, GP selection and DFT, MD and phase-field feedback. The 24A specification (local) calls for 80% full-cell state of charge within 900 s. The particle screen addresses only part of this question. Starting SOC, capacity convention, temperature, applied current profile, voltage cutoff, taper and electrode balance remain unspecified for the target cell.

The [protocol](../locks/Protocol.md) and hashes (local) preceded analysis of the new outcomes. The named studies and broad published trends were known. The alias check covered 59,255 local files from 23S–Z with 34,772 text scans. Ten hits included prior Li study context. This search cannot prove absence of exposure under unrelated names. Hits (local), retrieval attempts (local), archive members (local), provider files (local) and the [evidence ledger](../results/Evidence.csv) distinguish observations from metadata. Repeated acquisitions and all descendants stay with the specimen.

## Single-particle impedance

[Li et al., Nature Communications (2025)](https://doi.org/10.1038/s41467-025-65068-5) measured individual NMC811 crystals. The [article and supplements](https://pmc.ncbi.nlm.nih.gov/articles/PMC12635391/) describe lithium counter/reference, 1 M LiPF₆ in EC/EMC (1:1 by weight), OCV–4.0 V pretreatment and a 0.1 nA step to 3.5 V. Open-circuit potential drift had to fall below 10 mV over 30 min. Temperature was 20 ± 1 °C. The measured spectra were fitted with series resistance, interfacial resistance and constant-phase response, and a Warburg term. The endpoint is the fitted total particle charge-transfer resistance in Ω.

The primary labels come from Supplementary Table 2 in MΩ, multiplied by 10⁶. As a check, RT/(F Rct) at 293.15 K gives approximately 5.92 and 7.52 × 10⁻⁷ mA for I and II. Exchange velocity would also require true active area, a concentration basis and a potential–composition relation. The workbook comparison labels are ambiguous. The three fitted values in Table 2 numerically match the column headed calculated in BQ. Table 2 provides the circuit entries and fit uncertainties independently. Neither BQ nor the area-normalized comparison entries BS/BT enter training.

- Use the Fig. 2e census on the first workbook sheet, AK–BH rows 3–10, for I–VI. Map facet IDs by color. Use surface area as primary and projected area as sensitivity. Keep the workbook value for the projection discrepancy on I.
- Match the Fig. 2g particle outlines to Supplementary Figs. 4, 5 and 3 for VII, VIII and IX, respectively. Panel b supports this visual assignment. Panel e gives areas. See the transcription (local) and assignment (local). The resistance table was visible during the source audit. Predictions (local) were frozen before separate scoring. This is retrospective within-study transfer.
- Recover the six families (003), (201), (104), (113), (102), (101). Only complete censuses allow absent-family zeros. No fitted facet coefficient, resistance, residual or particle label enters the geometry features. Centered fractions have rank five with six training observations. All three comparison areas (local) exceed the 48.47–126.80 µm² development range.

| Particle | Area, µm² | Fit, MΩ | Area model, MΩ | Facet model, MΩ | Facet / fit | Absolute error reduction, dex |
|---|---:|---:|---:|---:|---:|---:|
| VII | 396.11 | 9.048 | 12.256 | 12.178 | 1.346 | 0.003 |
| VIII | 312.05 | 11.310 | 15.557 | 12.888 | 1.139 | 0.082 |
| IX | 145.29 | 54.630 | 33.413 | 45.083 | 0.825 | 0.130 |

[Particle-level errors](../results/EIS.csv) retain full precision. Constant, area and facet MAEs were 0.4692, 0.1613 and 0.0897 dex. Most of the gain came from VIII and IX. Using projected areas gave 0.1287 and 0.0538 dex for the last two models. The [joint stress range](../results/facet_sensitivity.csv) of 0.052–0.092 dex for the gain measures sensitivity to input perturbations. Three related particles cannot support population confidence intervals or held-batch coverage.

## Electrode relaxation

[Pujari et al.](https://doi.org/10.1039/D6EE00376A) and the [Cambridge data record](https://doi.org/10.17863/CAM.129500) provide another observable. The archive contains 694,130,865 bytes. The provider digest was verified. Only the nested Fig. 5 directory supplies the paired spectrum archive and drive text used here. Analysis used 6,899 ordered spectra and 12,951 drive records. Select 500.038 nm, with nonlinearity correction enabled and 240 scans averaged. The selected values passed the finite and 0–100 file-range screen. Raw ADC saturation and an independent dark/reference normalization could not be verified. Increased reported signal is positive. No future extrema set the scale.

[Electrical segments](../results/drive.csv) separate positive-current charge to 4.30 V, negative-current discharge to 3.00 V and zero-current rest. Discharge at −0.257 and −1.713 mA gives the expected rate ratio. The zero-current legs lasted 17,999.97 and 21,204.54 s. Both comparisons use the first five hours. Optical dates span Oct 27–28, 2024. Electrical dates span Oct 29–30. The start offset (local) is 185,174.13 s and durations differ by 14.03 s. Align elapsed origins only for a conditional shape comparison.

| Discharge | First post-stop sample, s | Nearest 1 h / 5 h offset, s | Change to 1 h | Change 1–5 h | Windowed late change |
|---|---:|---:|---:|---:|---:|
| 0.15C | 7.96 | −6.04 / −8.04 | +0.86 | +0.18 | +0.196 |
| 1C | 12.51 | −1.49 / −4.49 | +1.40 | −0.14 | −0.073 |

Values are in file units. The windowed difference uses 17700–18000 s minus 3450–3750 s. The [frozen predictions](../results/optical_replay.csv) at 1C gave MAEs of 1.326 for persistence, 0.382 for a simple exponential and 3.478 for the forced diffusion slab. The slab predicted +0.238 late. All 18 [diagnostic variants](../results/optical_diagnostics.csv) using start, end or linearly corrected clocks, 10/40/120 modes and left/right current sampling retained the late sign failure. Adjacent channels and small onset shifts are also tabulated. One repeated sequence gives no independent cell statistics. A changing optical response, spatially varying state or interparticle redistribution could contribute. This test cannot separate their effects.

## Unregistered evidence

[Trevisanello et al.](https://doi.org/10.1002/aenm.202003400), Figs. 1, 4 and 6, relate morphology, area, impedance and apparent diffusion. The paper states that research data were not shared. Dry BET area cannot establish liquid contact. [Šedajová et al.](https://doi.org/10.1021/jacs.5c15171) studied a related 0.84/0.07/0.09 composition. Their [supporting PDF](https://doi.org/10.1021/jacs.5c15171.s001) contains microscopy, optical and model comparisons. No paired numeric calibration for the proposed slot was available there.

[DFXM](https://zenodo.org/records/18348960) measures lattice tilt and mosaicity, [EBSD](https://zenodo.org/records/18037703) gives orientations and [crack tomography](https://doi.org/10.5522/04/25102538) supplies geometry. Joining these particles by chemistry would lose specimen identity. [Solid-state imaging](https://zenodo.org/records/19866288) has different interfaces. [Pristine CT](https://zenodo.org/records/18602388) and [F/Li intensity](https://zenodo.org/records/20929465) lack the required matched time series. Metadata-only records are flagged. Chien, Pandya, Raju and Site 5 remain previously seen. The failed Pandya sign test stays failed. See the [23Z assessment](../../23Z/reports/Measurement.md) in the project.

## Rights

The Li article carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). The Pujari data and additional ACS supplement use [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Figures are original analytical graphics. Source panels, raw files and the private team deck stay outside the portable reproduction archive. Consult primary terms before redistribution. Local access receipts are in input/sources.
