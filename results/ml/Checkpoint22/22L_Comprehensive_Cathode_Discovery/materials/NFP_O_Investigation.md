# NaFePO4 — material investigation

**Role:** research portfolio. Retain the Li/Na olivine comparison, with phase/synthesis and sparse Na data explicit.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 1 literature scalar records; 0 LiTraj profiles; 1 source host blocks and 0 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 0 BVEL crystal composition leads and 0 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                       |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | controlled Li/Na olivine and processing comparison; metastable olivine versus maricite                                                                                  |
| Particle/PFM readiness       | phase/SOC identity, channel orientation and electronic contacts; One local source path; no matched 3D map                                                               |

## Existing model queries

| path_id      | task   | family   | model_series   |   mean_prediction_eV | seed_SD_eV   | applicability   |
|:-------------|:-------|:---------|:---------------|---------------------:|:-------------|:----------------|
| Devi2025:218 | A      | AIGINN   | CP21_A_legacy  |               0.5144 | —            | LIMITED_DOMAIN  |
| Devi2025:218 | A      | XGBoost  | CP21_A_legacy  |               0.552  | —            | LIMITED_DOMAIN  |

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

Primary evidence is identified, but no fully qualified numeric transport series was recovered for this system. See the evidence database and gaps.

## Computational methods and source correspondence

No additional complete per-run protocol/atomic files recovered. Original source labels and phase clues are retained; no VASP/U/temperature defaults are invented.

No additional numerical migration barrier is inferred from metadata or a different phase.

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [Malik2010: Particle Size Dependence of the Ionic Diffusivity](https://doi.org/10.1021/nl1023595) — author-hosted primary manuscript/abstract; A material-specific defect population is needed; this is not a universal empirical D versus particle-size law.
- [Zhu2013: Comparison of electrochemical performances of olivine NaFePO 4 in sodium-ion batteries and olivine LiFePO 4 in lithium-ion batteries](https://doi.org/10.1039/c2nr32758a) — publisher abstract and author-hosted manuscript conclusions; Absolute D curves and exact temperature are not digitized; metastable olivine must not be confused with maricite.
- [Ong2011: Voltage, stability and diffusion barrier differences between sodium-ion and lithium-ion intercalation materials](https://doi.org/10.1039/c1ee01782a) — author/laboratory publication page and primary manuscript; Matched hosts, occupancy and charge conditions are required before any cross-ion interpretation.
- [Aksyonov2018: Understanding migration barriers for monovalent ion insertion in transition metal oxide and phosphate based cathode materials: A DFT study](https://doi.org/10.1016/j.commatsci.2018.07.057) — publisher abstract and methods/results preview; The repository retains GGA metadata for some records although this paper uses multiple protocols; do not silently relabel them.
- [Tealdi2016: Feeling the strain: enhancing ionic transport in olivine phosphate cathodes for Li- and Na-ion batteries through strain effects](https://doi.org/10.1039/c5ta09418f) — publisher indexed abstract; Published MD results remain separate fidelity and are not new DFT or experimental labels.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
