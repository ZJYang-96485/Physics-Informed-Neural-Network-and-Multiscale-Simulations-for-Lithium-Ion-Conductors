# Checkpoint 17 — DFT-aligned ionic mobility construction

The physics engine, DFT audit, structural feature extraction, reference index and executable 27-section XGBoost notebook are implemented. **Mobility model training is blocked by absent physical targets.** No collective mobility labels, predictions, metrics or trained model were fabricated. All Checkpoint 1–16 tracked artifacts retain their input hashes.

## Scientific result

The complete LiTraj nebDFT2k archive contains 1681 unique paths and 867 MP material IDs. Every relaxed trajectory was parsed, its ordered species and periodic finite coordinates checked, its endpoint and trajectory hashes recorded, and its maximum-image-minus-lower-endpoint barrier reconstructed. **262 indexed barriers exceed their discrete-image reconstruction** (maximum difference 2.588 eV). Both values are retained; interpolation and the source barrier convention need verification before any rate use. These are exact source-record links, not formula matches. The source's DFT path selection is a random subset of the geometric graph [Dembitskiy2025, Methods pp.8–9]. No complete DFT rate network is certified. The 867 identifiers are neither 867 confirmed cathode phases nor 867 independent labeled mobility families.

Representative initial vacancy configurations yield global structure and local Li–anion descriptors. Temperature and SOC are not assigned from DFT energies. Exact cathode phase, SOC reference, parent-site indexing, complete symmetry-expanded path sets, configuration-dependent rates and phonons are missing. Candidate structural features are saved separately from the empty phase/SOC/T mobility feature dataset. No UMA, CHGNet, BVSE or experiment enters DFT features or labels.

## Physical definitions and corrections

The primary intermediate is the collective charge-diffusion tensor, estimated from the sum of all mobile-ion displacements, normalized by 2Nt. Mobility is |q|D_sigma/(kBT); its isotropic scalar is trace/3 [VanDerVen2001; Carvalho2022, transport discussion]. Tracer diffusion, chemical diffusion and jump diffusivity remain separate. **Notation warning:** VanDerVen2001 Eq.(5) calls the collective coefficient D_J; this project's D_J denotes the uncorrelated jump proxy instead. Definitions, not symbols alone, govern conversion. The Haven convention is D_star/D_sigma [Carvalho2022, Eq.5 discussion and Table 2]. Chemical diffusion requires compatible thermodynamic and transport conventions before conversion [VanDerVen2020].

The TST code supports both harmonic Vineyard products and activation-free-energy rates. Ordinary frequencies in Hz have a product ratio with no extra 1/(2pi); angular-frequency products require that factor. Exactly one imaginary saddle mode and matched zero modes are handled explicitly [Vineyard1957; Koettgen2017]. A universal 1e13/s is never labeled a calculated DFT prefactor. The separate constant-prefactor sweep is a synthetic jump-mobility sensitivity only.

KRA reconstructs directional barriers with the endpoint-energy difference. Detailed balance uses compatible endpoint free energies and prefactors [VanDerVen2001]. The periodic graph stores integer shifts and assesses cycle winding rank for directional percolation. Gillespie KMC preserves ion labels, vacancies, physical waiting time and unwrapped displacements [Gillespie1977, direct method]. Equal physical-time blocks estimate separate tracer/collective tensors and uncertainty; these estimates require independent long-time and size convergence for every real material.

## DFT protocol

LiTraj reports non-spin PBE without Hubbard U, PAW with a one-valence Li potential, 520 eV, Gamma sampling, 0.1 eV smearing and FIRE/CI-NEB at 0.1 eV/Å, with supercells exceeding 8 Å [Dembitskiy2025, pp.4,8–9]. This is a consistent reported coordinate-relaxation cohort, but not a fully reproducible per-run protocol: PAW release, VASP version, electronic convergence and phonon data remain incomplete. Fixed lattice parameters inherit MP input provenance; same-protocol cell relaxation is not established. Global cell features therefore remain candidate descriptors, not certified homogeneous DFT inputs. It must not be merged with MP PBE+U structures or heterogeneous Devi literature barriers without explicit harmonization.

## Decision criteria

| gate                         | status                | evidence                                                                                          |
|:-----------------------------|:----------------------|:--------------------------------------------------------------------------------------------------|
| homogeneous_DFT_protocol     | conditional           | Reported PBE/nonspin/520 eV/Gamma; exact PAW/version and convergence studies incomplete           |
| exact_endpoint_structures    | pass                  | All 1681 trajectories parsed; 867 MP IDs, not certified families                                  |
| verified_cathode_phases      | blocked               | Cathode role, parent-phase matching, SOC reference not certified                                  |
| complete_migration_networks  | blocked               | DFT edges randomly subsampled; no demonstrated symmetry-complete rate graph                       |
| attempt_frequencies          | blocked               | No stable/saddle phonon spectra or Vineyard rates                                                 |
| detailed_balance             | blocked_for_materials | Analytical module tested; no complete material free-energy/rate network                           |
| finite_SOC_configurations    | blocked               | One vacancy endpoint is not a controlled finite-SOC configuration ensemble                        |
| collective_mobility_targets  | blocked               | Zero accepted labels; no DFT-network KMC performed                                                |
| pretarget_features           | conditional           | Representative stable DFT endpoint geometry available; complete site/network/SOC features pending |
| independent_labeled_families | blocked               | Zero labeled families; 867 MP IDs cannot be counted as mobility training examples                 |
| model_comparison             | blocked               | Executable median/Ridge/XGBoost functions; no valid target for training                           |
| external_mobility_validation | blocked               | Ag benchmark is method-only; GITT is chemical diffusion, not charge mobility                      |
| reference_coverage           | conditional           | All extracted references indexed; unresolved metadata/claims explicitly pending                   |

## Implementation and verification

Nine transport modules implement TST, detailed balance, periodic migration graphs, vacancy KMC, tensor conversion, DFT gates, structural features, model comparison and external conversion rules. Nine test files cover 30 tests: rates, mode units, detailed balance, two-site bounded hopping and equilibrium occupancy, synthetic isotropic/anisotropic walks, unwrapped periodic vectors, occupancy, event selection/time, tracer versus collective tensors, symmetry/PSD, mobility/conductivity units, cell-size/time checks, feature leakage and grouped/protocol integrity.

The actual notebook builds median, Ridge and conservative XGBoost estimators, defines three compact feature blocks and contains guarded training, family-grouped evaluation, group-bootstrap uncertainty, gain/permutation analysis, optional SHAP, a new-material prediction interface and gated export. Current output schemas for metrics and predictions are empty because zero valid collective labels exist. No predictive performance or external cathode validation can be reported. Planning family-count thresholds are project policy, not universal guarantees.

The four exported figures show synthetic TST sensitivity, synthetic KMC convergence, actual DFT coverage/readiness and candidate structural-descriptor correlation. Mobility/SOC/tensor/model-performance plots cannot be populated until material targets exist. The synthetic figures cannot establish material transport or finite-SOC behavior. The notebook displays structural correlation EDA and all available audit tables.

## Independent literature

Carvalho2022 Table 1 provides calculated alpha-AgI mobilities at 450, 550 and 650 K, retained only as method/unit benchmarks. Its 450 K value, 6.34e-4 cm2/(V s), is used for an algebraic conversion round trip rather than a claimed independent simulation. Experimental values quoted by Carvalho are not reclassified as original cathode measurements. The existing GITT/EIS archive remains a review queue because chemical diffusivity, exact phase and thermodynamic factor cannot be inferred.

## Reference audit

The repository scan indexes 1030 deduplicated identifiers, with 59 metadata-verified DOI records. Every original file/cell location is retained; unverified URLs, unresolved DOI metadata, dataset licenses/versions and historical claims remain pending. All verified records are in references.bib. The claim evidence matrix records exact reviewed source sections and labels derivations and project policy. Metadata verification is not proof that every historical scientific assertion was verified. The data registry keeps distinct source fidelities and incomplete provenance visible.

## Missing calculations and next step

Use the per-material missing-calculation manifest to select a few phase-verified cathodes, reconstruct the exact parent Li sublattice and SOC, enumerate every symmetry-relevant path needed for long-range connectivity, calculate forward/reverse energies consistently, and compute stable/saddle Hessians with converged settings. Then validate a configuration-dependent vacancy model and KMC convergence across time, size and seeds. Do not use target barriers, phonons, rates or KMC outputs as XGBoost inputs. Until those calculations exist, the notebook is an implemented and tested workflow with a closed target gate, not a trained mobility predictor.

## Reproduce

```bash
.venv/bin/python references/checkpoint17_reference_audit.py --fetch
MPLCONFIGDIR=/tmp/checkpoint17_mpl .venv/bin/python results/ml/checkpoint17_build.py --archive /tmp/checkpoint17_nebDFT2k.zip
.venv/bin/python -m unittest discover -s tests/transport -v
```

Execute Ionic_Mobility_XGBoost.ipynb from a clean kernel using the project .venv. The run manifest records input commit, archive/frozen hashes, DFT method, target definition, seeds, software versions and generated hashes. No commit or push was performed.

## Core references


- [VanDerVen2001] First-principles theory of ionic diffusion with nondilute carriers. A. Van der Ven; G. Ceder; M. Asta; P. D. Tepesch. 2001.0. https://doi.org/10.1103/physrevb.64.184307

- [VanDerVen2020] Rechargeable Alkali-Ion Battery Materials: Theory and Computation. Anton Van der Ven; Zhi Deng; Swastika Banerjee; Shyue Ping Ong. 2020.0. https://doi.org/10.1021/acs.chemrev.9b00601

- [Sotoudeh2024] Ion Mobility in Crystalline Battery Materials. Mohsen Sotoudeh; Sebastian Baumgart; Manuel Dillenz; Johannes Döhn; Katrin Forster‐Tonigold; Katharina Helmbrecht; Daniel Stottmeister; Axel Groß. 2023.0. https://doi.org/10.1002/aenm.202302550

- [Vineyard1957] Frequency factors and isotope effects in solid state rate processes. George H. Vineyard. 1957.0. https://doi.org/10.1016/0022-3697(57)90059-8

- [Koettgen2017] Ab initio calculation of the attempt frequency of oxygen diffusion in pure and samarium doped ceria. Julius Koettgen; Tobias Zacherle; Steffen Grieshammer; Manfred Martin. 2017.0. https://doi.org/10.1039/c6cp04802a

- [Gillespie1977] Exact stochastic simulation of coupled chemical reactions. Daniel T. Gillespie. 1977.0. https://doi.org/10.1021/j100540a008

- [Dembitskiy2025] Benchmarking machine learning models for predicting lithium ion migration. Artem D. Dembitskiy; Innokentiy S. Humonen; Roman A. Eremin; Dmitry A. Aksyonov; Stanislav S. Fedotov; Semen A. Budennyy. 2025.0. https://doi.org/10.1038/s41524-025-01571-z

- [Carvalho2022] Direct calculation of the ionic mobility in superionic conductors. Alexandra Carvalho; Suchit Negi; Antonio H. Castro Neto. 2022.0. https://doi.org/10.1038/s41598-022-21561-1

- [ChenGuestrin2016] XGBoost: A Scalable Tree Boosting System. Tianqi Chen; Carlos Guestrin. 2016.0. https://doi.org/10.1145/2939672.2939785
