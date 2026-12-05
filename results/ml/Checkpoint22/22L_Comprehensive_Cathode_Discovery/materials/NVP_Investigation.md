# Na3V2(PO4)3 — material investigation

**Role:** literature/microstructure acquisition member. Retain NASICON/polaron contrast as acquisition member; local migration-path gap remains.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 0 literature scalar records; 0 LiTraj profiles; 0 source host blocks and 0 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 0 BVEL crystal composition leads and 0 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                       |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | Na porous-carbon/process contrast; carbon connectivity, Na occupancy and electronic branch                                                                              |
| Particle/PFM readiness       | Na/polaron ordering, phase-specific paths and matched specimen; No local DFT/BVSE migration pair recovered                                                              |

## Existing model queries

UNSUPPORTED: no valid local path input for an existing frozen model; no formula-only estimate is generated.

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

| reference_id   | quantity                           |   value_low |   value_high | original_units   | temperature_K   | conditions                                                                              | source_locator      |
|:---------------|:-----------------------------------|------------:|-------------:|:-----------------|:----------------|:----------------------------------------------------------------------------------------|:--------------------|
| Yang2022       | GITT apparent chemical diffusivity |     3.5e-14 |     3.4e-11  | cm2/s            | —               | discharge 2.7-4.0 V; 0.05 C,20 min pulse,2 h rest; room temperature; exact K not stated | section 3/Figure 4f |
| Yang2022       | GITT apparent chemical diffusivity |     3.8e-13 |     7.23e-11 | cm2/s            | —               | discharge 2.7-4.0 V; 0.05 C,20 min pulse,2 h rest; room temperature; exact K not stated | section 3/Figure 4f |

## Computational methods and source correspondence

No additional complete per-run protocol/atomic files recovered. Original source labels and phase clues are retained; no VASP/U/temperature defaults are invented.

| reference_id   | method                        | quantity                                | values_eV   | conditions                                                                                  |
|:---------------|:------------------------------|:----------------------------------------|:------------|:--------------------------------------------------------------------------------------------|
| Bui2015        | HSE06 polaron-vacancy complex | published migration activation barriers | 0.353;0.513 | intralayer/interlayer preferred pathways; exact defect concentration unresolved in abstract |

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [Ong2011: Voltage, stability and diffusion barrier differences between sodium-ion and lithium-ion intercalation materials](https://doi.org/10.1039/c1ee01782a) — author/laboratory publication page and primary manuscript; Matched hosts, occupancy and charge conditions are required before any cross-ion interpretation.
- [Song2014: First exploration of Na-ion migration pathways in the NASICON structure Na3V2(PO4)3](https://doi.org/10.1039/c4ta00230j) — publisher abstract and institutional primary manuscript; Do not treat path energy scans or published geometry sketches as locally verified converged NEB structures.
- [Bui2015: Hybrid functional study of the NASICON-type Na 3 V 2 (PO 4 ) 3 : crystal and electronic structures, and polaron–Na vacancy complex diffusion](https://doi.org/10.1039/c5cp05323d) — publisher abstract with explicit barrier values; These literature barriers are context only; no local endpoint/path correspondence or new target admission.
- [Wang2022: Phase stability and sodium-vacancy orderings in a NaSICON electrode](https://doi.org/10.1039/d1ta09249a) — author-hosted primary manuscript; An equilibrium phase diagram is not a kinetic rate network; published free-energy parameters are not adopted here.
- [Yang2022: Poly(vinylalcohol) (PVA) Assisted Sol-Gel Fabrication of Porous Carbon Network-Na3V2(PO4)3 (NVP) Composites Cathode for Enhanced Kinetics in Sodium Ion Batteries](https://doi.org/10.3390/polym14010149) — primary full text; sections 2.3/3 and Figure 4; Apparent chemical diffusion depends on SOC, two-phase fitting and composite geometry; no reconstructed 3D pore/CBD volume is available locally.
- [Jian2013: Superior Electrochemical Performance and Storage Mechanism of Na 3 V 2 (PO 4 ) 3 Cathode for Room‐Temperature Sodium‐Ion Batteries](https://doi.org/10.1002/aenm.201200558) — publisher abstract/title metadata; No unobserved diffusion number, crystal coordinates or processing details are extracted from the limited preview.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
