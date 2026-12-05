# LiMn2O4 — material investigation

**Role:** research portfolio. Spinel connectivity plus Jahn-Teller/interface and mechanical degradation contrast.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 2 literature scalar records; 0 LiTraj profiles; 1 source host blocks and 0 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 6 BVEL crystal composition leads and 0 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                       |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | porous/spinel mechanical comparison; Jahn-Teller distortion, Mn dissolution and interfaces                                                                              |
| Particle/PFM readiness       | phase- and lithiation-dependent elasticity/reactions; No matched local 3D specimen                                                                                      |

## Existing model queries

| path_id      | task   | family   | model_series   |   mean_prediction_eV | seed_SD_eV   | applicability   |
|:-------------|:-------|:---------|:---------------|---------------------:|:-------------|:----------------|
| Devi2025:310 | A      | AIGINN   | CP21_A_legacy  |               0.495  | —            | LIMITED_DOMAIN  |
| Devi2025:310 | A      | XGBoost  | CP21_A_legacy  |               0.4937 | —            | OUT_OF_DOMAIN   |

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

Primary evidence is identified, but no fully qualified numeric transport series was recovered for this system. See the evidence database and gaps.

## Computational methods and source correspondence

No additional complete per-run protocol/atomic files recovered. Original source labels and phase clues are retained; no VASP/U/temperature defaults are invented.

No additional numerical migration barrier is inferred from metadata or a different phase.

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [Devi2022: Effect of exchange-correlation functionals on the estimation of migration barriers in battery materials](https://doi.org/10.1038/s41524-022-00837-0) — publisher indexed methods/results; Source-wide methodology is not per-run convergence proof, and experimental activation energies can include other processes.
- [Aksyonov2018: Understanding migration barriers for monovalent ion insertion in transition metal oxide and phosphate based cathode materials: A DFT study](https://doi.org/10.1016/j.commatsci.2018.07.057) — publisher abstract and methods/results preview; The repository retains GGA metadata for some records although this paper uses multiple protocols; do not silently relabel them.
- [Hoang2014: Understanding the electronic and ionic conduction and lithium over-stoichiometry in LiMn 2 O 4 spinel](https://doi.org/10.1039/c4ta04116j) — publisher abstract; Local review-derived scalar records are not automatically linked to this primary work.
- [Canepa2017Review: Odyssey of Multivalent Cathode Materials: Open Questions and Future Challenges](https://doi.org/10.1021/acs.chemrev.6b00614) — publisher review metadata and scope; Not used as primary scientific evidence; original path calculation must be traced separately.
- [LMOMechanics2022: Structural characterisation and mechanical properties of nanosized spinel LiMn2O4 cathode investigated using atomistic simulation](https://doi.org/10.1016/j.materresbull.2021.111611) — primary Elsevier abstract and methods context; Run length, potential and sizes not reliably available in abstract; no fabricated diffusion coefficient.
- [LMOMultiscale2022: Co-doping studies to enhance the life and electro-chemo-mechanical properties of the LiMn 2 O 4 cathode using multi-scale modeling and neuro-computing techniques](https://doi.org/10.1039/d2cp02304k) — primary RSC abstract; This is a literature precedent, not validation of our model or permission to reproduce its fitted network.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
