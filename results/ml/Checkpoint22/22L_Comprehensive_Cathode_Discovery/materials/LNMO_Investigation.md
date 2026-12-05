# LiNi0.5Mn1.5O4 — material investigation

**Role:** literature/microstructure acquisition member. Ordered/disordered high-voltage spinel with separately measured ionic/electronic transport.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 0 literature scalar records; 0 LiTraj profiles; 0 source host blocks and 0 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 7 BVEL crystal composition leads and 0 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                       |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | order/disorder, particle size and separate-carrier transport; high-voltage electrolyte compatibility and cation disorder                                                |
| Particle/PFM readiness       | defect thermodynamics, transport vs SOC and surface-reaction laws; Bulk pellets/films differ from composite electrodes                                                  |

## Existing model queries

UNSUPPORTED: no valid local path input for an existing frozen model; no formula-only estimate is generated.

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

| reference_id   | quantity                             |   value_low |   value_high | original_units   | temperature_K   | conditions                                                                                                                    | source_locator   |
|:---------------|:-------------------------------------|------------:|-------------:|:-----------------|:----------------|:------------------------------------------------------------------------------------------------------------------------------|:-----------------|
| Amin2017LNMO   | approximate ionic conductivity       |       1e-09 |        1e-09 | S/cm             | —               | additive-free sintered ordered/disordered pellets; varied SOC and temperature; exact point temperature unresolved in abstract | abstract         |
| Amin2017LNMO   | reported ionic diffusivity           |       5e-09 |        5e-09 | cm2/s            | —               | ordered/disordered pellets; thermodynamic-factor and point conditions require full text                                       | abstract         |
| Amin2017LNMO   | ionic conductivity activation energy |       0.7   |        0.7   | eV               | —               | ordered/disordered sintered pellets; full temperature window not extracted                                                    | abstract         |
| Amin2017LNMO   | ionic diffusivity activation energy  |       0.74  |        0.74  | eV               | —               | ordered/disordered sintered pellets; full temperature window not extracted                                                    | abstract         |

## Computational methods and source correspondence

| reference_id    | method_class            | source_locator                        | limitation                                                                                                          |
|:----------------|:------------------------|:--------------------------------------|:--------------------------------------------------------------------------------------------------------------------|
| LNMODefects2023 | spin-polarized DFT/cNEB | Computational details; defect methods | Phase/electronic treatment and charge branches differ from nonspin PBE LiTraj ranges; no local path correspondence. |

No additional numerical migration barrier is inferred from metadata or a different phase.

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [LNMODefects2023: Cation disorder dominates the defect chemistry of high-voltage LiMn 1.5 Ni 0.5 O 4 (LMNO) spinel cathodes](https://doi.org/10.1039/d3ta00532a) — primary RSC indexed full text; Original NEB images/concentrations have not been matched to the seven local BVEL composition leads.
- [Amin2017LNMO: Part I: Electronic and ionic transport properties of the ordered and disordered LiNi0.5Mn1.5O4 spinel cathode](https://doi.org/10.1016/j.jpowsour.2017.02.071) — primary Elsevier abstract and methods context; Approximate abstract transport values have no fully resolved composition/temperature curve in this extraction.
- [LNMOThinFilm2023: Chemical capacitance measurements reveal the impact of oxygen vacancies on the charge curve of LiNi 0.5 Mn 1.5 O 4− δ thin films](https://doi.org/10.1039/d3ta05086f) — primary RSC indexed full text; Thin-film response is not a resolved porous electrode or an independently matched BVEL path.
- [LNMOPhase2013: Solid-Solution Li Intercalation as a Function of Cation Order/Disorder in the High-Voltage LixNi0.5Mn1.5O4 Spinel](https://doi.org/10.1021/cm4014738) — primary author manuscript, Persson/LBNL; No new migration target is inferred from phase diagrams.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
