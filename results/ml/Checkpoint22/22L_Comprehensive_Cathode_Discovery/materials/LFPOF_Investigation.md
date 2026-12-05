# Li2FePO4F — material investigation

**Role:** research portfolio. A locally represented DFT/BVSE-paired fluorophosphate tests the existing prediction workflow.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 0 literature scalar records; 1 LiTraj profiles; 0 source host blocks and 1 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 5 BVEL crystal composition leads and 1 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                       |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | local path inference plus polyanion/anion-chemistry contrast; one local parent cannot validate material transfer                                                        |
| Particle/PFM readiness       | phase/SOC/potential qualification and independent examples; No matched particle/electrode microstructure                                                                |

## Existing model queries

| path_id                       | task   | family   | model_series         |   mean_prediction_eV | seed_SD_eV         | applicability         |
|:------------------------------|:-------|:---------|:---------------------|---------------------:|:-------------------|:----------------------|
| LiTrajDFT:mp-759229_3_6_0_1_0 | B      | AIGINN   | CP22D_frozen_outer   |               0.2808 | 0.0140797854150404 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-759229_3_6_0_1_0 | B      | XGBoost  | CP22D_frozen_outer   |               0.6214 | 0.0146803360864053 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-759229_3_6_0_1_0 | C      | AIGINN   | CP22D_frozen_outer   |               0.5715 | 0.0241432579122535 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-759229_3_6_0_1_0 | C      | AIGINN   | CP21_C_all_data_seen |               0.8583 | —                  | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-759229_3_6_0_1_0 | C      | XGBoost  | CP22D_frozen_outer   |               0.7063 | 0.0206773390962526 | IN_DOMAIN_EXPLORATORY |

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

Primary evidence is identified, but no fully qualified numeric transport series was recovered for this system. See the evidence database and gaps.

## Computational methods and source correspondence

| reference_id   | method_class   | source_locator                      | limitation                                                                                      |
|:---------------|:---------------|:------------------------------------|:------------------------------------------------------------------------------------------------|
| Song2025LFPOF  | DFT plus MD    | accessible abstract/indexed methods | Unrecovered computational fields left missing; no assumed VASP defaults or invented structures. |

No additional numerical migration barrier is inferred from metadata or a different phase.

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [Song2025LFPOF: Unveiling the potential of lithium fluoride phosphate (Li2MPO4F, M = Fe, V, Mn) for the next generation of lithium-ion batteries: A comparative study based on first principles and molecular dynamic simulations](https://doi.org/10.1016/j.jpowsour.2024.235765) — primary Elsevier abstract and methods snippets; Potential, time scale, original files and full convergence details remain unresolved in accessible text.
- [LFPOF2014: Li 2 FePO 4 F and its metal-doping for Li-ion batteries: an ab initio study](https://doi.org/10.1039/c4ra06170e) — primary RSC indexed author manuscript; Do not transfer a barrier from a different polymorph or dopant to our one LiTraj parent.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
