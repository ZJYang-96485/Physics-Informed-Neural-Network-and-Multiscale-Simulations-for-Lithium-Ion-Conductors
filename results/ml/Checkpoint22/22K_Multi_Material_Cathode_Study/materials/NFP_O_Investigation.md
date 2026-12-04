# NaFePO₄ (olivine) — comparative material investigation

**Role:** comparative member. Na olivine counterpart enables a controlled cross-ion question; ion-exchange synthesis and maricite competition make phase identity essential.

Local source coverage: 1 literature scalar paths; 0 LiTraj DFT profile paths; 0 exact original paired BVSE inputs. Coordinate blocks by source: `{"Devi2025_literature": 1}`. These are configuration/parent blocks, not an independently certified material count. Formula-only MP/BVEL context remains separate.

| Investigation                        | Finding and qualification                                                                                                                                                                                                    |
|:-------------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Crystal structure and phase identity | The olivine/triphylite source must be distinguished from maricite NaFePO4. Matching formula and space-group number does not distinguish reversed cation ordering.                                                            |
| Mechanism and dimensionality         | One-dimensional olivine channels make Na-site occupancy, antisites and channel length relevant. The Li-to-Na change is a family-controlled question, not a universal atomic-radius rule.                                     |
| Available DFT pathways               | One source path, Devi2025:218, is in the unchanged Task A cohort. It supplies one observation and one material configuration; three hypothetical held-out folds cannot create extra independent Na olivine evidence.         |
| BVSE coverage and linkage            | There is no Na path in the current LiTraj paired or optimized BVSE source. A lithium olivine BVEL value is not a Na feature and is not substituted.                                                                          |
| Experimental diffusion/conductivity  | A common-precursor carbon-coated Li/Na olivine study identifies GITT/EIS/CV diffusion and contact effects. Absolute SOC-resolved curves were not digitized; experimental evidence remains separate from the local DFT label. |
| Stability, synthesis and defects     | Olivine NaFePO4 is an ion-exchange/metastable-phase case. Conventional stability and processing differ from maricite; amorphous activation is a distinct state, not evidence for rapid pristine-maricite transport.          |
| Computational protocol consistency   | The source tag is GGA, while the cited comparative study includes DFT+U and other methods. The exact original run, filling and target convention need reconciliation before a common-protocol Li/Na evaluation.              |
| Particle/electrode integration       | The common-precursor experiment offers a stronger controlled chemical comparison than unrelated Li/Na electrodes. No local 3D particle, porosity, boundary or coating map is matched to the source path.                     |
| Next evidence and reproducibility    | Recover more independent olivine Na structures and paths with verified occupations and processing. Preserve maricite as a separate phase control rather than augmenting the olivine label set with it.                       |

## Experimental quantities

Primary experimental transport studies are identified, but no absolute SOC-resolved curve was digitized. See experimental_evidence_gaps.csv.

Reported ranges are not confidence intervals. Local-jump, tracer and chemical diffusion, ionic conductivity, and activation enthalpy are different quantities. No row is admitted as a new ML target or tied to a local atomic specimen.

## Local path/protocol context

| source_record_id   | actual_source_formula   | original_XC   |   target_eV_unchanged | target_definition                                             |   nominal_mobile_occupancy_ratio |
|:-------------------|:------------------------|:--------------|----------------------:|:--------------------------------------------------------------|---------------------------------:|
| Devi2025:218       | Na31 Fe32 P32 O128      | GGA           |                  0.35 | reported migration Em; directional/KRA convention not encoded |                           0.9688 |

The nominal occupancy ratio is a **conditional atom-count normalization** against the named reference compound. It is not measured SOC, charge state or equilibrium vacancy concentration. Per-record source energies/forces, Hubbard/spin choices and convergence evidence are not reconstructed from a title or scalar tag.

## Published computational context

The source-linked scalar paths above retain their original reported values. Original per-run conditions and directional conventions remain unverified; no additional numerical barrier is inferred from literature metadata.

Published context is not a path match or an added training label. Compare phase, defect concentration, charge/electronic branch and computational treatment before comparing numbers. See [the computational evidence registry](../published_computational_transport_context.csv).

## Primary evidence and remaining source limits

- [Aksyonov2018](https://doi.org/10.1016/j.commatsci.2018.07.057) — publisher abstract and methods/results preview.
- [Zhu2013](https://doi.org/10.1039/C2NR32758A) — publisher abstract and author-hosted manuscript conclusions.
- [Ong2011](https://doi.org/10.1039/C1EE01782A) — author/laboratory publication page and primary manuscript.
- [Tealdi2016](https://doi.org/10.1039/C5TA09418F) — publisher indexed abstract.

Full notes and conditions are in [the literature registry](../literature_evidence_registry.csv). [Structural hashes](../structural_provenance_registry.csv), [path inventory](../DFT_LiNa_path_inventory.csv), [host-coordinate crosswalk](../BVEL_literature_host_crosswalk.csv), [feature coverage](../cross_material_representation_readiness.csv) and [microstructure evidence](../microstructure_integration_by_material.csv) provide the reproducible local analysis. No new relaxation, NEB, MD/KMC or model calculation is performed.
