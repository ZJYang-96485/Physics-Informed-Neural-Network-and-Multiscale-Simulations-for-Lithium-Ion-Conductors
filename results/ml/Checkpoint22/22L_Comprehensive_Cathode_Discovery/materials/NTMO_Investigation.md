# Na0.44MnO2 — material investigation

**Role:** literature/microstructure acquisition member. Adds tunnel-site occupancy, axial particle morphology and MD/experiment contrasts on the Na side.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 0 literature scalar records; 0 LiTraj profiles; 0 source host blocks and 0 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 0 BVEL crystal composition leads and 0 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                       |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | tunnel-axis particle morphology and Na-site occupation; occupancy/dopant compensation and cycling phase evolution                                                       |
| Particle/PFM readiness       | directional network, Na distribution and phase/particle state; No recovered local atomic endpoint pair                                                                  |

## Existing model queries

UNSUPPORTED: no valid local path input for an existing frozen model; no formula-only estimate is generated.

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

| reference_id    | quantity                                               |   value_low | value_high   | original_units   | temperature_K   | conditions                                                                                                                       | source_locator              |
|:----------------|:-------------------------------------------------------|------------:|:-------------|:-----------------|:----------------|:---------------------------------------------------------------------------------------------------------------------------------|:----------------------------|
| Quinzeni2022    | published room-temperature extrapolated Na diffusivity |       1e-12 | 1e-09        | cm2/s            | —               | range over undoped/Cu substituted compositions and Na1 occupations; simulations 300-1000 K; exact room-temperature K unspecified | MD results around Figure 12 |
| Quinzeni2022    | approximate pure-model Arrhenius activation            |       0.3   | 0.3          | eV               | —               | undoped tunnel structure with differing Na-site occupation; simulation range 300-1000 K                                          | discussion of Figure 12     |
| Quinzeni2022    | NMO coherent crystallite size                          |     115     | 115.0        | nm               | —               | as-prepared undoped sample; coherent crystallite size differs from particle size                                                 | Table 2                     |
| Quinzeni2022    | Cu-substituted coherent crystallite size               |      99     | 99.0         | nm               | —               | Na0.44Mn0.9Cu0.1O2; as-prepared sample                                                                                           | Table 2                     |
| Quinzeni2022    | cycled Cu-substituted coherent crystallite size        |      67     | 67.0         | nm               | —               | NMCO-post; phase fractions also change, not a simple isolated size intervention                                                  | Table 2                     |
| Chakrabarty2024 | capacity retention lower bound                         |      75     | —            | %                | —               | over 400 cycles at 0.5C and 1C; source defines 1C=120 mA h g-1; specimen not matched to local atomistic data                     | abstract                    |

## Computational methods and source correspondence

| reference_id    | method_class              | source_locator                      | limitation                                                                                           |
|:----------------|:--------------------------|:------------------------------------|:-----------------------------------------------------------------------------------------------------|
| Quinzeni2022    | classical rigid-ion MD    | Computational methods               | Na1 occupancies60/71/90%; Cu ionic/electronic compensation distinct; not a single-NEB-path protocol. |
| Chakrabarty2024 | DFT plus electrochemistry | accessible abstract/indexed methods | Unrecovered computational fields left missing; no assumed VASP defaults or invented structures.      |

No additional numerical migration barrier is inferred from metadata or a different phase.

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [Quinzeni2022: Na + diffusion mechanism and transition metal substitution in tunnel-type manganese-based oxides for Na-ion rechargeable batteries](https://doi.org/10.1039/d1ma00901j) — primary RSC indexed full text; Earlier DFT barriers reproduced in Table1 belong to cited papers and are not independently extracted labels here.
- [Chakrabarty2024: Unveiling the structural integrity of tunnel-type Na 0.44 MnO 2 cathode for sodium ion battery](https://doi.org/10.1039/d4ta03034f) — primary RSC indexed article and OA PDF; supplementary link identified; No complete local path coordinates admitted; composition/SOC must match before comparing directional barriers.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
