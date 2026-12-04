# LiFePO₄ — comparative material investigation

**Role:** comparative member. Established olivine benchmark; distinguishes channel blocking, state of charge and particle-scale transport; supplies the Li counterpart to NaFePO4.

Local source coverage: 2 literature scalar paths; 0 LiTraj DFT profile paths; 0 exact original paired BVSE inputs. Coordinate blocks by source: `{"Devi2025_literature": 2}`. These are configuration/parent blocks, not an independently certified material count. Formula-only MP/BVEL context remains separate.

| Investigation                        | Finding and qualification                                                                                                                                                                                                                       |
|:-------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Crystal structure and phase identity | The two source paths are labeled olivine/Pnma but occupy different Li-filling and host-metric configurations. Their two coordinate blocks must not be counted as two independently synthesized olivine materials.                               |
| Mechanism and dimensionality         | Curved [010] channels have direct neutron-density support. Antisite blocking, finite channel length, possible bypass paths and electronic limitation explain why a local hop and macroscopic chemical diffusion need different descriptions.    |
| Available DFT pathways               | Two literature-reported scalar paths exist, but neither is in the frozen 61-path cohort and no exact-composition LFP parent occurs in the current LiTraj DFT subset. Source endpoints are available; original target image sequences are not.   |
| BVSE coverage and linkage            | There are many same-formula BVEL crystals. The coordinate test finds a specific host lead for Devi2025:275 at mp-19017; it does not verify the missing-Li configuration or the original periodic hop.                                           |
| Experimental diffusion/conductivity  | The local-jump muSR estimate, single-crystal separate-carrier transport study and neutron geometry probe address different observables. Keep conductivity and chemical/tracer/jump-model diffusivities separately typed.                        |
| Stability, synthesis and defects     | Control Li filling, Fe-on-Li blocking defects and Li-rich/Li-poor phase coexistence. A phase-field model needs free energy, interface energy, elastic data and surface reactions; a barrier regressor cannot supply them.                       |
| Computational protocol consistency   | The dataset retains GGA and reported Em. Morgan’s manuscript was available in 2003, but the DOI resolves to the 2004 issue. Original electronic treatment, endpoint provenance and directional convention still need record-level verification. |
| Particle/electrode integration       | LFP is the strongest particle-scale phase-separation/anisotropy reference. The local catalogue contains TEM and cell-scale CT leads; these do not supply a registered 3D pore/CBD or orientation volume.                                        |
| Next evidence and reproducibility    | Verify the original two configurations and their concentrations, then resolve mobile-site and edge correspondence to the specific BVEL lead. Acquire phase/SOC-resolved independent examples before proposing external validation.              |

## Experimental quantities

| reference_id   | quantity                               |   value_low |   value_high | units   | temperature_evidence   |
|:---------------|:---------------------------------------|------------:|-------------:|:--------|:-----------------------|
| Sugiyama2011   | local jump-model diffusivity from muSR |     3.6e-10 |      3.6e-10 | cm2/s   | explicit 300 K         |

Reported ranges are not confidence intervals. Local-jump, tracer and chemical diffusion, ionic conductivity, and activation enthalpy are different quantities. No row is admitted as a new ML target or tied to a local atomic specimen.

## Local path/protocol context

| source_record_id   | actual_source_formula   | original_XC   |   target_eV_unchanged | target_definition                                             |   nominal_mobile_occupancy_ratio |
|:-------------------|:------------------------|:--------------|----------------------:|:--------------------------------------------------------------|---------------------------------:|
| Devi2025:275       | Li15 Fe16 P16 O64       | GGA           |                  0.27 | reported migration Em; directional/KRA convention not encoded |                           0.9375 |
| Devi2025:550       | Li1 Fe16 P16 O64        | GGA           |                  0.2  | reported migration Em; directional/KRA convention not encoded |                           0.0625 |

The nominal occupancy ratio is a **conditional atom-count normalization** against the named reference compound. It is not measured SOC, charge state or equilibrium vacancy concentration. Per-record source energies/forces, Hubbard/spin choices and convergence evidence are not reconstructed from a title or scalar tag.

## Published computational context

The source-linked scalar paths above retain their original reported values. Original per-run conditions and directional conventions remain unverified; no additional numerical barrier is inferred from literature metadata.

Published context is not a path match or an added training label. Compare phase, defect concentration, charge/electronic branch and computational treatment before comparing numbers. See [the computational evidence registry](../published_computational_transport_context.csv).

## Primary evidence and remaining source limits

- [Morgan2004](https://doi.org/10.1149/1.1633511) — author-hosted primary manuscript.
- [Nishimura2008](https://doi.org/10.1038/nmat2251) — publisher article/figure descriptions.
- [Sugiyama2011](https://doi.org/10.1103/PhysRevB.84.054430) — publisher abstract; numerical value explicit.
- [Amin2008](https://doi.org/10.1016/j.ssi.2008.01.079) — publisher abstract/preview.
- [Malik2010](https://doi.org/10.1021/nl1023595) — author-hosted primary manuscript/abstract.
- [Cogswell2012](https://doi.org/10.1021/nn204177u) — author-hosted primary manuscript.

Full notes and conditions are in [the literature registry](../literature_evidence_registry.csv). [Structural hashes](../structural_provenance_registry.csv), [path inventory](../DFT_LiNa_path_inventory.csv), [host-coordinate crosswalk](../BVEL_literature_host_crosswalk.csv), [feature coverage](../cross_material_representation_readiness.csv) and [microstructure evidence](../microstructure_integration_by_material.csv) provide the reproducible local analysis. No new relaxation, NEB, MD/KMC or model calculation is performed.
