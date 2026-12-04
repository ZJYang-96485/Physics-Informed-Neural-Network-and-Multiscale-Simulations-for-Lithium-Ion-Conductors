# Li₂MnSiO₄ — comparative material investigation

**Role:** existing pilot. Retain the experimentally linked Pmn21 pilot and its two archived paths; other LMSO polymorphs remain distinct.

Local source coverage: 6 literature scalar paths; 4 LiTraj DFT profile paths; 4 exact original paired BVSE inputs. Coordinate blocks by source: `{"Devi2025_literature": 2, "LiTraj_DFT": 3}`. These are configuration/parent blocks, not an independently certified material count. Formula-only MP/BVEL context remains separate.

| Investigation                        | Finding and qualification                                                                                                                                                                                                                                                       |
|:-------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Crystal structure and phase identity | Keep the experimentally linked Pmn2₁ mp-559240 parent as the pilot. The other two LiTraj parents are P-1 and P2₁/c. The literature collection declares Pmn21 or Pc; a Pn title may reflect another setting and must be reconciled by coordinates, not relabeled from its title. |
| Mechanism and dimensionality         | The Pmn2₁ literature describes vacancy-mediated curved paths with direction-dependent barriers. Low-energy transport dimensionality requires rates: CP22J’s ideal unweighted graph can wind in three directions without proving fast 3D diffusion.                              |
| Available DFT pathways               | The ten rows span two literature papers and the LiTraj source, with different structures and target definitions. Only two of the four LiTraj paths belong to the current Pmn2₁ pilot. The four CP22J proposed paths are geometric inputs and add zero DFT labels.               |
| BVSE coverage and linkage            | Four original DFT/preconditioner pairs exist across three LiTraj parents. Additional formula leads and host-coordinate comparisons do not certify additional paired DFT paths.                                                                                                  |
| Experimental diffusion/conductivity  | Use the EIS study as composite/phase evidence with a method-dependent apparent diffusivity. Its two stated temperatures differ; no intrinsic ionic-conductivity or same-SOC mobility label follows.                                                                             |
| Stability, synthesis and defects     | Separate reversible disorder from oxygen-loss degradation at high delithiation. Parent synthesis and crystallographic matching do not qualify cycled vacancy basins or a stable operating window.                                                                               |
| Computational protocol consistency   | LiTraj uses nonspin PBE and an original profile range. The literature records preserve GGA metadata; complete per-run U, magnetic, charge and NEB convergence correspondence is unavailable.                                                                                    |
| Particle/electrode integration       | Retain coating, particle size, phase fraction, antisites and orientation as separate future variables. No local electrode image or experimental transport specimen is linked to mp-559240.                                                                                      |
| Next evidence and reproducibility    | Preserve both CP22J priority assumptions. Qualify the parent/electronic protocol and defect basins under separate authorization before new barrier or mobility calculations.                                                                                                    |

## Experimental quantities

| reference_id   | quantity                                  |   value_low |   value_high | units   | temperature_evidence                           |
|:---------------|:------------------------------------------|------------:|-------------:|:--------|:-----------------------------------------------|
| Liu2018        | EIS/Warburg apparent chemical diffusivity |    7.84e-17 |     7.84e-17 | cm2/s   | equation states 298.15 K; cells state 293.15 K |
| Liu2018        | EIS/Warburg apparent chemical diffusivity |    3.67e-16 |     3.67e-16 | cm2/s   | equation states 298.15 K; cells state 293.15 K |

Reported ranges are not confidence intervals. Local-jump, tracer and chemical diffusion, ionic conductivity, and activation enthalpy are different quantities. No row is admitted as a new ML target or tied to a local atomic specimen.

## Local path/protocol context

| source_record_id              | actual_source_formula   | original_XC                 |   target_eV_unchanged | target_definition                                              |   nominal_mobile_occupancy_ratio |
|:------------------------------|:------------------------|:----------------------------|----------------------:|:---------------------------------------------------------------|---------------------------------:|
| Devi2025:118                  | Li31 Mn16 Si16 O64      | GGA                         |                0.8    | reported migration Em; directional/KRA convention not encoded  |                           0.9688 |
| Devi2025:224                  | Li255 Mn128 Si128 O512  | GGA                         |                0.8    | reported migration Em; directional/KRA convention not encoded  |                           0.9961 |
| Devi2025:256                  | Li255 Mn128 Si128 O512  | GGA                         |                0.8    | reported migration Em; directional/KRA convention not encoded  |                           0.9961 |
| Devi2025:281                  | Li31 Mn16 Si16 O64      | GGA                         |                0.87   | reported migration Em; directional/KRA convention not encoded  |                           0.9688 |
| Devi2025:515                  | Li255 Mn128 Si128 O512  | GGA                         |                0.54   | reported migration Em; directional/KRA convention not encoded  |                           0.9961 |
| Devi2025:593                  | Li255 Mn128 Si128 O512  | GGA                         |                1.06   | reported migration Em; directional/KRA convention not encoded  |                           0.9961 |
| LiTrajDFT:mp-559240_3_5_0_0_0 | Li31 Mn16 Si16 O64      | PBE nonspin source protocol |                0.4973 | original max(all stored DFT images)-min(all stored DFT images) |                           0.9688 |
| LiTrajDFT:mp-559240_4_6_0_0_0 | Li31 Mn16 Si16 O64      | PBE nonspin source protocol |                0.7505 | original max(all stored DFT images)-min(all stored DFT images) |                           0.9688 |
| LiTrajDFT:mp-759726_4_2_1_0_0 | Li31 Mn16 Si16 O64      | PBE nonspin source protocol |                0.3864 | original max(all stored DFT images)-min(all stored DFT images) |                           0.9688 |
| LiTrajDFT:mp-850798_6_1_1_1_1 | Li31 Mn16 Si16 O64      | PBE nonspin source protocol |                0.1259 | original max(all stored DFT images)-min(all stored DFT images) |                           0.9688 |

The nominal occupancy ratio is a **conditional atom-count normalization** against the named reference compound. It is not measured SOC, charge state or equilibrium vacancy concentration. Per-record source energies/forces, Hubbard/spin choices and convergence evidence are not reconstructed from a title or scalar tag.

## Published computational context

| reference_id   | method       | quantity                                  | values_eV           | conditions                                                                              |
|:---------------|:-------------|:------------------------------------------|:--------------------|:----------------------------------------------------------------------------------------|
| Jia2017        | PBE+U CI-NEB | published directional migration-path step | 0.77;0.88;0.78;1.90 | unstrained source configuration; 31 Li plus vacancy; distinct paths, not a distribution |

Published context is not a path match or an added training label. Compare phase, defect concentration, charge/electronic branch and computational treatment before comparing numbers. See [the computational evidence registry](../published_computational_transport_context.csv).

## Primary evidence and remaining source limits

- [Sato2012](https://doi.org/10.1107/S1600536812035040) — publisher full crystallographic article.
- [Chen2017](https://doi.org/10.1039/C7TA03049E) — publisher abstract and author-hosted manuscript lead.
- [Zhang2015](https://doi.org/10.1039/C4CE02462A) — publisher citation metadata verified; full original study not accessed.
- [Jia2017](https://doi.org/10.1039/C7RA03528D) — publisher indexed full-text sections.
- [Liu2018](https://doi.org/10.1039/C8RA00624E) — primary full text; Table 2 and sections 2.4/3.1/3.2.

Full notes and conditions are in [the literature registry](../literature_evidence_registry.csv). [Structural hashes](../structural_provenance_registry.csv), [path inventory](../DFT_LiNa_path_inventory.csv), [host-coordinate crosswalk](../BVEL_literature_host_crosswalk.csv), [feature coverage](../cross_material_representation_readiness.csv) and [microstructure evidence](../microstructure_integration_by_material.csv) provide the reproducible local analysis. No new relaxation, NEB, MD/KMC or model calculation is performed.
