# Li2MnSiO4 — material investigation

**Role:** active structural pilot. Retain the qualified-with-limitations Pmn21 pilot; compare silicate disorder and two-Li chemistry.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 6 literature scalar records; 4 LiTraj profiles; 2 source host blocks and 3 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 14 BVEL crystal composition leads and 4 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                      |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | polymorph/particle/coating contrast; phase loss, interfaces and disorder                                                                                                |
| Particle/PFM readiness       | parent geometry and defect preparation; No matched 3D electrode or orientation field                                                                                    |

## Existing model queries

| path_id                       | task   | family   | model_series         |   mean_prediction_eV | seed_SD_eV         | applicability         |
|:------------------------------|:-------|:---------|:---------------------|---------------------:|:-------------------|:----------------------|
| CP22I_P08                     | B      | AIGINN   | CP22D_frozen_outer   |              0.5345  | 0.0163722016872085 | LIMITED_DOMAIN        |
| CP22I_P08                     | B      | XGBoost  | CP22D_frozen_outer   |              0.5195  | 0.0140961369010406 | LIMITED_DOMAIN        |
| CP22I_P16                     | B      | AIGINN   | CP22D_frozen_outer   |              0.9794  | 0.0364356307694332 | LIMITED_DOMAIN        |
| CP22I_P16                     | B      | XGBoost  | CP22D_frozen_outer   |              1.215   | 0.0630880740406752 | LIMITED_DOMAIN        |
| CP22I_P18                     | B      | AIGINN   | CP22D_frozen_outer   |              0.9729  | 0.0367011217799108 | LIMITED_DOMAIN        |
| CP22I_P18                     | B      | XGBoost  | CP22D_frozen_outer   |              1.209   | 0.0561078037269253 | LIMITED_DOMAIN        |
| CP22I_P25                     | B      | AIGINN   | CP22D_frozen_outer   |              0.9328  | 0.0347402982399053 | LIMITED_DOMAIN        |
| CP22I_P25                     | B      | XGBoost  | CP22D_frozen_outer   |              1.164   | 0.0797848742864661 | LIMITED_DOMAIN        |
| Devi2025:118                  | A      | AIGINN   | CP21_A_legacy        |              0.515   | —                  | LIMITED_DOMAIN        |
| Devi2025:118                  | A      | XGBoost  | CP21_A_legacy        |              0.5306  | —                  | LIMITED_DOMAIN        |
| Devi2025:224                  | A      | AIGINN   | CP21_A_legacy        |              0.5482  | —                  | LIMITED_DOMAIN        |
| Devi2025:224                  | A      | XGBoost  | CP21_A_legacy        |              0.5489  | —                  | LIMITED_DOMAIN        |
| Devi2025:256                  | A      | AIGINN   | CP21_A_legacy        |              0.5436  | —                  | LIMITED_DOMAIN        |
| Devi2025:256                  | A      | XGBoost  | CP21_A_legacy        |              0.5489  | —                  | LIMITED_DOMAIN        |
| Devi2025:281                  | A      | AIGINN   | CP21_A_legacy        |              0.5126  | —                  | LIMITED_DOMAIN        |
| Devi2025:281                  | A      | XGBoost  | CP21_A_legacy        |              0.5306  | —                  | LIMITED_DOMAIN        |
| Devi2025:515                  | A      | AIGINN   | CP21_A_legacy        |              0.4924  | —                  | LIMITED_DOMAIN        |
| Devi2025:515                  | A      | XGBoost  | CP21_A_legacy        |              0.5569  | —                  | LIMITED_DOMAIN        |
| Devi2025:593                  | A      | AIGINN   | CP21_A_legacy        |              0.5436  | —                  | LIMITED_DOMAIN        |
| Devi2025:593                  | A      | XGBoost  | CP21_A_legacy        |              0.5489  | —                  | LIMITED_DOMAIN        |
| LiTrajDFT:mp-559240_3_5_0_0_0 | B      | AIGINN   | CP22D_frozen_outer   |              0.5288  | 0.0190208750349643 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-559240_3_5_0_0_0 | B      | XGBoost  | CP22D_frozen_outer   |              0.5167  | 0.0153481292554566 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-559240_3_5_0_0_0 | C      | AIGINN   | CP22D_frozen_outer   |              0.652   | 0.0170553692422841 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-559240_3_5_0_0_0 | C      | AIGINN   | CP21_C_all_data_seen |              0.8981  | —                  | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-559240_3_5_0_0_0 | C      | XGBoost  | CP22D_frozen_outer   |              0.6073  | 0.0099847852784743 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-559240_4_6_0_0_0 | B      | AIGINN   | CP22D_frozen_outer   |              0.613   | 0.0133682255666448 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-559240_4_6_0_0_0 | B      | XGBoost  | CP22D_frozen_outer   |              0.5083  | 0.0227377857538298 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-559240_4_6_0_0_0 | C      | AIGINN   | CP22D_frozen_outer   |              0.4729  | 0.0204477293063486 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-559240_4_6_0_0_0 | C      | AIGINN   | CP21_C_all_data_seen |              0.5144  | —                  | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-559240_4_6_0_0_0 | C      | XGBoost  | CP22D_frozen_outer   |              0.5026  | 0.0036572779302366 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-759726_4_2_1_0_0 | B      | AIGINN   | CP22D_frozen_outer   |              0.05684 | 0.0430882891083643 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-759726_4_2_1_0_0 | B      | XGBoost  | CP22D_frozen_outer   |              0.4119  | 0.0081322011981661 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-759726_4_2_1_0_0 | C      | AIGINN   | CP22D_frozen_outer   |              0.3181  | 0.0065279023982591 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-759726_4_2_1_0_0 | C      | AIGINN   | CP21_C_all_data_seen |              0.6382  | —                  | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-759726_4_2_1_0_0 | C      | XGBoost  | CP22D_frozen_outer   |              0.4518  | 0.0056797671091218 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-850798_6_1_1_1_1 | B      | AIGINN   | CP22D_frozen_outer   |              0.07798 | 0.035933085124281  | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-850798_6_1_1_1_1 | B      | XGBoost  | CP22D_frozen_outer   |              0.3944  | 0.0022336209388648 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-850798_6_1_1_1_1 | C      | AIGINN   | CP22D_frozen_outer   |              0.3876  | 0.0175354607382668 | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-850798_6_1_1_1_1 | C      | AIGINN   | CP21_C_all_data_seen |              0.6811  | —                  | IN_DOMAIN_EXPLORATORY |
| LiTrajDFT:mp-850798_6_1_1_1_1 | C      | XGBoost  | CP22D_frozen_outer   |              0.448   | 0.0025011982480196 | IN_DOMAIN_EXPLORATORY |

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

| reference_id   | quantity                                  |   value_low |   value_high | original_units   | temperature_K   | conditions                                                                                    | source_locator   |
|:---------------|:------------------------------------------|------------:|-------------:|:-----------------|:----------------|:----------------------------------------------------------------------------------------------|:-----------------|
| Liu2018        | EIS/Warburg apparent chemical diffusivity |    7.84e-17 |     7.84e-17 | cm2/s            | —               | SOC not specified; pristine polymorph mixture; equation states 298.15 K; cells state 293.15 K | Table 2          |
| Liu2018        | EIS/Warburg apparent chemical diffusivity |    3.67e-16 |     3.67e-16 | cm2/s            | —               | SOC not specified; modified composite; equation states 298.15 K; cells state 293.15 K         | Table 2          |

## Computational methods and source correspondence

No additional complete per-run protocol/atomic files recovered. Original source labels and phase clues are retained; no VASP/U/temperature defaults are invented.

| reference_id   | method       | quantity                                  | values_eV           | conditions                                                                              |
|:---------------|:-------------|:------------------------------------------|:--------------------|:----------------------------------------------------------------------------------------|
| Jia2017        | PBE+U CI-NEB | published directional migration-path step | 0.77;0.88;0.78;1.90 | unstrained source configuration; 31 Li plus vacancy; distinct paths, not a distribution |

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [Sato2012: Redetermination of the low-temperature polymorph of Li2MnSiO4from single-crystal X-ray data](https://doi.org/10.1107/s1600536812035040) — publisher full crystallographic article; Parent structure evidence does not qualify a vacancy minimum, saddle or cycled specimen.
- [Jia2017: Exploring ion migration in Li 2 MnSiO 4 for Li-ion batteries through strain effects](https://doi.org/10.1039/c7ra03528d) — publisher indexed full-text sections; Do not identify these paths with CP22J by length alone. Exact U, cell basis and electronic branch need source/SI reconciliation.
- [Fisher2013: Defect chemistry and lithium-ion migration in polymorphs of the cathode material Li2MnSiO4](https://doi.org/10.1039/c3ta00111c) — publisher abstract and author manuscript lead; Empirical-potential activation energies are not DFT-NEB training targets.
- [Liu2018: Improved cycling performance and rate stability of ITO-compounded Li 2 MnSiO 4 for lithium-ion batteries](https://doi.org/10.1039/c8ra00624e) — primary full text; Table 2 and sections 2.4/3.1/3.2; Temperature statements differ; SOC and exact local structure linkage are not established. Composite response is not intrinsic ionic conductivity.
- [Chen2017: Structural transformations in Li 2 MnSiO 4 : evidence that a Li intercalation material can reversibly cycle through a disordered phase](https://doi.org/10.1039/c7ta03049e) — publisher abstract and author-hosted manuscript lead; The local Chen-linked scalar records have no archived target path; source-wide evidence does not qualify their exact saddle.
- [Zhang2015: Ion diffusion mechanism in Pn Na x Li 2−x MnSiO 4](https://doi.org/10.1039/c4ce02462a) — publisher citation metadata verified; full original study not accessed; Pn/Pc may involve a setting transformation; title or symbol alone cannot certify either identity or inconsistency. Detailed mechanism not imported from secondary summaries.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
