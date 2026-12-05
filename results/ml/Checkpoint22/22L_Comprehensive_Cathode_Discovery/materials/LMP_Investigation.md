# LiMnPO4 — material investigation

**Role:** research portfolio. Controlled olivine Fe/Mn comparison with local source endpoints and primary muon/MD evidence.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 2 literature scalar records; 0 LiTraj profiles; 2 source host blocks and 0 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 76 BVEL crystal composition leads and 0 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                      |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | channel-scale nanocrystal thickness and etching; polarons, disorder and surface chemistry                                                                               |
| Particle/PFM readiness       | defect/correlation convention and coating/contact evidence; Enhanced-sampling MD is not an unbiased macroscopic diffusivity                                             |

## Existing model queries

| path_id     | task   | family   | model_series   |   mean_prediction_eV | seed_SD_eV   | applicability   |
|:------------|:-------|:---------|:---------------|---------------------:|:-------------|:----------------|
| Devi2025:22 | A      | AIGINN   | CP21_A_legacy  |               0.4392 | —            | LIMITED_DOMAIN  |
| Devi2025:22 | A      | XGBoost  | CP21_A_legacy  |               0.4274 | —            | LIMITED_DOMAIN  |
| Devi2025:56 | A      | AIGINN   | CP21_A_legacy  |               0.4328 | —            | LIMITED_DOMAIN  |
| Devi2025:56 | A      | XGBoost  | CP21_A_legacy  |               0.4873 | —            | LIMITED_DOMAIN  |

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

| reference_id      | quantity                                          |   value_low |   value_high | original_units   | temperature_K   | conditions                                                                                                           | source_locator                                |
|:------------------|:--------------------------------------------------|------------:|-------------:|:-----------------|:----------------|:---------------------------------------------------------------------------------------------------------------------|:----------------------------------------------|
| Sugiyama2020LMP   | local muon jump-model self-diffusion              |    1.4e-10  |     1.4e-10  | cm2/s            | 300.0           | LiMnPO4; local jump-model assumption; composition/specimen not matched to source endpoints                           | abstract                                      |
| Sugiyama2020LMP   | thermal activation energy of jump-model diffusion |    0.19     |     0.19     | eV               | —               | Fitted thermal transport activation; not an elementary zero-K barrier                                                | abstract                                      |
| Flack2022         | shooter-assisted self-diffusion estimate          |    1.19e-08 |     1.19e-08 | cm2/s            | 700.0           | pristine; NPT host thermostat 700 K; mobile-ion shooting perturbs dynamics; 1120 atoms, at least 0.8 ns, 0.2 fs step | section 3.2 and Figure 6/7; methods section 2 |
| Flack2022         | shooter-assisted self-diffusion estimate          |    8.76e-08 |     8.76e-08 | cm2/s            | 700.0           | antisite; NPT host thermostat 700 K; mobile-ion shooting perturbs dynamics; 1120 atoms, at least 0.8 ns, 0.2 fs step | section 3.2 and Figure 6/7; methods section 2 |
| LMPMorphology2016 | lateral nanocrystal size reduction                |    5        |    10        | %                | —               | relative reduction after treatment; surface chemistry also changes                                                   | abstract/results                              |

## Computational methods and source correspondence

| reference_id   | method_class                   | source_locator                | limitation                                                                                                                                |
|:---------------|:-------------------------------|:------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------|
| Flack2022      | enhanced-sampling classical MD | Methods section2 and Results3 | At least0.8ns reported; shooting changes dynamical sampling. Exact defect fraction and supplementary run details not uniformly recovered. |

No additional numerical migration barrier is inferred from metadata or a different phase.

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [Flack2022: Many-Particle Li Ion Dynamics in LiMPO4 Olivine Phosphates (M = Mn, Fe)](https://doi.org/10.1021/acs.jpcc.2c02013) — full primary author manuscript, Cardiff repository; Do not use the introduction/Table1 quoted older DFT values as new independent DFT results.
- [Sugiyama2020LMP: Lithium diffusion in LiMnPO4 detected with μ±SR](https://doi.org/10.1103/physrevresearch.2.033161) — primary APS abstract/results; A jump-model self-diffusion estimate is not ionic conductivity or a single NEB hop barrier.
- [LMPMorphology2016: Relevance of LiPF6 as Etching Agent of LiMnPO4 Colloidal Nanocrystals for High Rate Performing Li-ion Battery Cathodes](https://doi.org/10.1021/acsami.5b11632) — primary ACS abstract/results; Surface treatment and surface area are not a 3D representative electrode volume.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
