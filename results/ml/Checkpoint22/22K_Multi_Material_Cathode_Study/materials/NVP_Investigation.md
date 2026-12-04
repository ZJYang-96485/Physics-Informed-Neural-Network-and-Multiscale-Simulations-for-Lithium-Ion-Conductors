# Na₃V₂(PO₄)₃ — comparative material investigation

**Role:** literature/MP acquisition member. NASICON/3D-network contrast with strong experimental and hybrid-DFT literature; a data-acquisition member, not a local DFT validation set.

Local source coverage: 0 literature scalar paths; 0 LiTraj DFT profile paths; 0 exact original paired BVSE inputs. Coordinate blocks by source: `{}`. These are configuration/parent blocks, not an independently certified material count. Formula-only MP/BVEL context remains separate.

| Investigation                        | Finding and qualification                                                                                                                                                                                                                                   |
|:-------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Crystal structure and phase identity | NASICON is a three-dimensional framework contrast. Average R-3c descriptions and composition/charge-ordered lower-symmetry states must be distinguished. The two local MP electrode documents are formula-level context, not a matched crystal certificate. |
| Mechanism and dimensionality         | Na sites, connected intra/interlayer routes and polaron-vacancy coupling matter. HSE06 literature shows that the electronic branch can move with the vacancy; a geometry-only scalar omits that degree of freedom.                                          |
| Available DFT pathways               | No NVP DFT path or independent migration-endpoint pair exists in the audited local Li/Na sources. Published DFT barriers are explicitly literature context, not added training or validation records.                                                       |
| BVSE coverage and linkage            | No local Na exact pair or BVEL parent is available in the Li-only LiTraj collection. Larger lithium auxiliary counts cannot fill this Na-specific gap.                                                                                                      |
| Experimental diffusion/conductivity  | The porous-carbon comparison supplies method- and SOC-dependent GITT evidence. It is useful for processing hypotheses, but its apparent diffusion values are not intrinsic conductivity or a matched atomistic specimen.                                    |
| Stability, synthesis and defects     | Na/vacancy and V-charge ordering vary with composition; free-energy/phase evidence is distinct from a kinetic barrier. Thermodynamic and kinetic branches must be defined at the same SOC and temperature.                                                  |
| Computational protocol consistency   | The published HSE06 polaron model, other first-principles path explorations and MP electrochemical calculations are separate protocols. Their barriers are not pooled or used as replacements for absent local DFT paths.                                   |
| Particle/electrode integration       | NVP is the strongest Na porous-carbon/process comparison in this portfolio. Published microscopy/BET does not provide a local segmented 3D electrode, orientation field or qualified RVE.                                                                   |
| Next evidence and reproducibility    | Treat NVP as a concrete data-acquisition member. Recover original phase/SOC-resolved structures, path/polaron definitions and convergence evidence before model input construction or external validation.                                                  |

## Experimental quantities

| reference_id   | quantity                           |   value_low |   value_high | units   | temperature_evidence                 |
|:---------------|:-----------------------------------|------------:|-------------:|:--------|:-------------------------------------|
| Yang2022       | GITT apparent chemical diffusivity |     3.5e-14 |     3.4e-11  | cm2/s   | room temperature; exact K not stated |
| Yang2022       | GITT apparent chemical diffusivity |     3.8e-13 |     7.23e-11 | cm2/s   | room temperature; exact K not stated |

Reported ranges are not confidence intervals. Local-jump, tracer and chemical diffusion, ionic conductivity, and activation enthalpy are different quantities. No row is admitted as a new ML target or tied to a local atomic specimen.

## Local path/protocol context

No local DFT path or independent migration endpoints. The two MP documents are electrochemical formula context only.

No local occupancy or charge-state descriptor is invented for the missing configurations. Per-record source energies/forces, Hubbard/spin choices and convergence evidence are not reconstructed from a title or scalar tag.

## Published computational context

| reference_id   | method                        | quantity                                | values_eV   | conditions                                                                                  |
|:---------------|:------------------------------|:----------------------------------------|:------------|:--------------------------------------------------------------------------------------------|
| Bui2015        | HSE06 polaron-vacancy complex | published migration activation barriers | 0.353;0.513 | intralayer/interlayer preferred pathways; exact defect concentration unresolved in abstract |

Published context is not a path match or an added training label. Compare phase, defect concentration, charge/electronic branch and computational treatment before comparing numbers. See [the computational evidence registry](../published_computational_transport_context.csv).

## Primary evidence and remaining source limits

- [Song2014](https://doi.org/10.1039/C4TA00230J) — publisher abstract and institutional primary manuscript.
- [Bui2015](https://doi.org/10.1039/C5CP05323D) — publisher abstract with explicit barrier values.
- [Wang2022](https://doi.org/10.1039/D1TA09249A) — author-hosted primary manuscript.
- [Yang2022](https://doi.org/10.3390/polym14010149) — primary full text; sections 2.3/3 and Figure 4.
- [Jian2013](https://doi.org/10.1002/aenm.201200558) — publisher abstract/title metadata.

Full notes and conditions are in [the literature registry](../literature_evidence_registry.csv). [Structural hashes](../structural_provenance_registry.csv), [path inventory](../DFT_LiNa_path_inventory.csv), [host-coordinate crosswalk](../BVEL_literature_host_crosswalk.csv), [feature coverage](../cross_material_representation_readiness.csv) and [microstructure evidence](../microstructure_integration_by_material.csv) provide the reproducible local analysis. No new relaxation, NEB, MD/KMC or model calculation is performed.
