# LiCoO2 — material investigation

**Role:** research portfolio. Layered vacancy/divacancy and orientation reference; source endpoints need correspondence recovery.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 2 literature scalar records; 0 LiTraj profiles; 1 source host blocks and 0 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 5 BVEL crystal composition leads and 0 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                       |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | single/polycrystal and orientation contrast; SOC, vacancy arrangements and stacking                                                                                     |
| Particle/PFM readiness       | ab/c transport tensor and specimen-dependent boundary conditions; LCO/LCBO imaging lead is a solid-state specimen                                                       |

## Existing model queries

UNSUPPORTED: no valid local path input for an existing frozen model; no formula-only estimate is generated.

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

| reference_id   | quantity                               |   value_low |   value_high | original_units   | temperature_K   | conditions                                                                 | source_locator     |
|:---------------|:---------------------------------------|------------:|-------------:|:-----------------|:----------------|:---------------------------------------------------------------------------|:-------------------|
| Ohishi2022     | local jump-model diffusivity from muSR |       1e-12 |        1e-11 | cm2/s            | 300.0           | x approximately 0.9-0.2; charge/discharge; explicit 300 K                  | publisher abstract |
| Uxa2023        | tracer-diffusion activation enthalpy   |       0.75  |        0.75  | eV               | —               | about 70 nm grains; not an individual migration barrier; 200-700 degrees C | publisher abstract |
| Uxa2023        | tracer-diffusion activation enthalpy   |       0.94  |        0.94  | eV               | —               | direction-resolved tracer measurement; 200-700 degrees C                   | publisher abstract |

## Computational methods and source correspondence

No additional complete per-run protocol/atomic files recovered. Original source labels and phase clues are retained; no VASP/U/temperature defaults are invented.

No additional numerical migration barrier is inferred from metadata or a different phase.

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [VanDerVen2001: Lithium diffusion mechanisms in layered intercalation compounds](https://doi.org/10.1016/s0378-7753(01)00638-3) — author-hosted primary manuscript; Mechanism evidence does not verify the vacancy count or electronic branch of each repository record.
- [Devi2022: Effect of exchange-correlation functionals on the estimation of migration barriers in battery materials](https://doi.org/10.1038/s41524-022-00837-0) — publisher indexed methods/results; Source-wide methodology is not per-run convergence proof, and experimental activation energies can include other processes.
- [Ohishi2022: Operando Muon Spin Rotation and Relaxation Measurement on LiCoO2 Half-Cell](https://doi.org/10.1021/acsaem.2c02175) — publisher abstract and experimental context; Method, sample and SOC differ from older ex-situ muSR and from chemical diffusion measurements.
- [Uxa2023: Lithium-Ion Diffusion in Near-Stoichiometric Polycrystalline and Monocrystalline LiCoO2](https://doi.org/10.1021/acs.chemmater.3c00359) — publisher abstract/results and institutional author manuscript; High-temperature tracer activation enthalpy is not an individual NEB hop label or proof that all grain boundaries are harmless.
- [BIL2026: Battery imaging library: multi-length scale and multi-modal synchrotron and laboratory battery imaging data for all](https://doi.org/10.1039/d6dd00321d) — institutional primary manuscript and existing local scan catalogue; No new image volumes downloaded; no atomic-to-specimen transport linkage inferred.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
