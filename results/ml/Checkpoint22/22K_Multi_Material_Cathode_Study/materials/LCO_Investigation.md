# LiCoO₂ — comparative material investigation

**Role:** comparative member. Layered-oxide contrast with vacancy-concentration dependence and strong orientation effects; existing source structures and experimental tracer evidence.

Local source coverage: 2 literature scalar paths; 0 LiTraj DFT profile paths; 0 exact original paired BVSE inputs. Coordinate blocks by source: `{"Devi2025_literature": 1}`. These are configuration/parent blocks, not an independently certified material count. Formula-only MP/BVEL context remains separate.

| Investigation                        | Finding and qualification                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|:-------------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Crystal structure and phase identity | Both source paths are declared layered R-3m and share one host-coordinate group. They contain Li16Co18O36 or Li17Co18O36: different Li populations in the same structural family.                                                                                                                                                                                                                                                                                                              |
| Mechanism and dimensionality         | Vacancy/divacancy arrangements and layer spacing affect in-plane migration. Orientation is essential; an average local coordination scalar does not represent a crystallographic diffusion tensor.                                                                                                                                                                                                                                                                                             |
| Available DFT pathways               | Two GGA-tagged literature scalar records and independent endpoint reconstructions are local. They are absent from the frozen cathode cohort and the current LiTraj DFT subset; no original target intermediates are present. The existing strict audit finds 70/71 changed positions and no unique migrating atom. Endpoint alignment/site correspondence must be resolved before mover-specific coordination or path admission; no collective mechanism is inferred from this representation. |
| BVSE coverage and linkage            | Host-coordinate comparisons point to mp-22526. The original vacancy populations, endpoint ordering and periodic edge are still unmatched, so no paired low-fidelity feature is admitted.                                                                                                                                                                                                                                                                                                       |
| Experimental diffusion/conductivity  | Operando jump-model and high-temperature isotope-tracer studies provide complementary evidence. Their SOC, specimen and temperature differences prevent a single pooled diffusion label.                                                                                                                                                                                                                                                                                                       |
| Stability, synthesis and defects     | Track Li concentration, phase/stacking changes, oxygen/electronic state and interfaces at elevated charge. The current dataset does not establish a safe high-voltage or thermal operating window.                                                                                                                                                                                                                                                                                             |
| Computational protocol consistency   | The cited XC benchmark deliberately compares several functionals. Retain each scalar’s original GGA metadata and require original run/SI mapping; do not replace it with an HSE or Hubbard-corrected value.                                                                                                                                                                                                                                                                                    |
| Particle/electrode integration       | Use the direct ab/c tracer contrast and LCO imaging leads to design an orientation-sensitive comparison. One catalogue electrode is an LCO/LCBO solid-state composite and is not the liquid-composite NLR geometry.                                                                                                                                                                                                                                                                            |
| Next evidence and reproducibility    | Qualify the two source configurations and prospective endpoint inputs, then identify a common temperature/SOC range and a resolved microstructure specimen for separate testing.                                                                                                                                                                                                                                                                                                               |

## Experimental quantities

| reference_id   | quantity                               |   value_low |   value_high | units   | temperature_evidence   |
|:---------------|:---------------------------------------|------------:|-------------:|:--------|:-----------------------|
| Ohishi2022     | local jump-model diffusivity from muSR |       1e-12 |        1e-11 | cm2/s   | explicit 300 K         |
| Uxa2023        | tracer-diffusion activation enthalpy   |       0.75  |        0.75  | eV      | 200-700 degrees C      |
| Uxa2023        | tracer-diffusion activation enthalpy   |       0.94  |        0.94  | eV      | 200-700 degrees C      |

Reported ranges are not confidence intervals. Local-jump, tracer and chemical diffusion, ionic conductivity, and activation enthalpy are different quantities. No row is admitted as a new ML target or tied to a local atomic specimen.

## Local path/protocol context

| source_record_id   | actual_source_formula   | original_XC   |   target_eV_unchanged | target_definition                                             |   nominal_mobile_occupancy_ratio |
|:-------------------|:------------------------|:--------------|----------------------:|:--------------------------------------------------------------|---------------------------------:|
| Devi2025:104       | Li16 Co18 O36           | GGA           |                 0.3   | reported migration Em; directional/KRA convention not encoded |                           0.8889 |
| Devi2025:520       | Li17 Co18 O36           | GGA           |                 0.672 | reported migration Em; directional/KRA convention not encoded |                           0.9444 |

The nominal occupancy ratio is a **conditional atom-count normalization** against the named reference compound. It is not measured SOC, charge state or equilibrium vacancy concentration. Per-record source energies/forces, Hubbard/spin choices and convergence evidence are not reconstructed from a title or scalar tag.

## Published computational context

The source-linked scalar paths above retain their original reported values. Original per-run conditions and directional conventions remain unverified; no additional numerical barrier is inferred from literature metadata.

Published context is not a path match or an added training label. Compare phase, defect concentration, charge/electronic branch and computational treatment before comparing numbers. See [the computational evidence registry](../published_computational_transport_context.csv).

## Primary evidence and remaining source limits

- [VanDerVen2001](https://doi.org/10.1016/S0378-7753(01)00638-3) — author-hosted primary manuscript.
- [Devi2022](https://doi.org/10.1038/s41524-022-00837-0) — publisher indexed methods/results.
- [Ohishi2022](https://doi.org/10.1021/acsaem.2c02175) — publisher abstract and experimental context.
- [Uxa2023](https://doi.org/10.1021/acs.chemmater.3c00359) — publisher abstract/results and institutional author manuscript.

Full notes and conditions are in [the literature registry](../literature_evidence_registry.csv). [Structural hashes](../structural_provenance_registry.csv), [path inventory](../DFT_LiNa_path_inventory.csv), [host-coordinate crosswalk](../BVEL_literature_host_crosswalk.csv), [feature coverage](../cross_material_representation_readiness.csv) and [microstructure evidence](../microstructure_integration_by_material.csv) provide the reproducible local analysis. No new relaxation, NEB, MD/KMC or model calculation is performed.
