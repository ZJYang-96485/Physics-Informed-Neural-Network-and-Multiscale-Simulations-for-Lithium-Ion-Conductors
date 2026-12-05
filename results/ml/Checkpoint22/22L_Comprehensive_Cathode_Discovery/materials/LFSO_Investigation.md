# Li2FeSiO4 — material investigation

**Role:** research portfolio. Fe/Mn silicate comparison; cycling-induced cation rearrangement changes pathways.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 2 literature scalar records; 0 LiTraj profiles; 1 source host blocks and 0 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 20 BVEL crystal composition leads and 0 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                      |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | cycling-induced phase/cation rearrangement; as-prepared versus cycled structure                                                                                         |
| Particle/PFM readiness       | phase-specific thermodynamics, elasticity and kinetics; Different polymorphs cannot share one scalar transport law                                                      |

## Existing model queries

| path_id      | task   | family   | model_series   |   mean_prediction_eV | seed_SD_eV   | applicability   |
|:-------------|:-------|:---------|:---------------|---------------------:|:-------------|:----------------|
| Devi2025:300 | A      | AIGINN   | CP21_A_legacy  |               0.4991 | —            | LIMITED_DOMAIN  |
| Devi2025:300 | A      | XGBoost  | CP21_A_legacy  |               0.4942 | —            | LIMITED_DOMAIN  |
| Devi2025:580 | A      | AIGINN   | CP21_A_legacy  |               0.4957 | —            | LIMITED_DOMAIN  |
| Devi2025:580 | A      | XGBoost  | CP21_A_legacy  |               0.4942 | —            | LIMITED_DOMAIN  |

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

| reference_id   | quantity                       |   value_low |   value_high | original_units   | temperature_K   | conditions                                                                                | source_locator   |
|:---------------|:-------------------------------|------------:|-------------:|:-----------------|:----------------|:------------------------------------------------------------------------------------------|:-----------------|
| Hanzel2011     | quench preparation temperature |         400 |          400 | degree C         | —               | phase assigned as Pmn21; preparation temperature is not transport measurement temperature | abstract         |
| Hanzel2011     | quench preparation temperature |         700 |          700 | degree C         | —               | phase assigned as P21/n; preparation temperature is not transport measurement temperature | abstract         |
| Hanzel2011     | quench preparation temperature |         900 |          900 | degree C         | —               | phase assigned as Pmnb; preparation temperature is not transport measurement temperature  | abstract         |

## Computational methods and source correspondence

No additional complete per-run protocol/atomic files recovered. Original source labels and phase clues are retained; no VASP/U/temperature defaults are invented.

No additional numerical migration barrier is inferred from metadata or a different phase.

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [Armstrong2011: Structure and Lithium Transport Pathways in Li2FeSiO4 Cathodes for Lithium Batteries](https://doi.org/10.1021/ja2018543) — primary ACS abstract and article metadata; Published atomistic mechanism is not a verified match to either local Pmn21 scalar record.
- [Hanzel2011: Li2FeSiO4 Polymorphs Probed by 6Li MAS NMR and 57Fe Mössbauer Spectroscopy](https://doi.org/10.1021/cm103193a) — primary ACS abstract and metadata; Thermal phase preparation is not a measured ionic-transport label.
- [LFSOMechanics2017: First-principles study of structural stability, dynamical and mechanical properties of Li 2 FeSiO 4 polymorphs](https://doi.org/10.1039/c6ra26555c) — primary RSC indexed full text; Published phonons are literature evidence only; none calculated here.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
