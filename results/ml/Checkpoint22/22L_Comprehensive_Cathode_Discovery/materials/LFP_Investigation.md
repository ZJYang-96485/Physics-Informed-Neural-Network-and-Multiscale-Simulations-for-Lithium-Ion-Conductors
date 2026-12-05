# LiFePO4 — material investigation

**Role:** research portfolio. Mature anisotropic/phase-separating reference with directly relevant particle physics.

| Investigation                | Current evidence and limit                                                                                                                                              |
|:-----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DFT/path and phase evidence  | 2 literature scalar records; 0 LiTraj profiles; 2 source host blocks and 0 LiTraj blocks. They are not experimentally independent phase counts.                         |
| BVSE and structure inputs    | 65 BVEL crystal composition leads and 0 original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.                                      |
| MD evidence                  | Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.                        |
| Experimental evidence        | Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label. |
| Microstructure and stability | channel thickness, surface mobility and phase separation; antisites, finite channels and electron/ion coupling                                                          |
| Particle/PFM readiness       | anisotropic mobility, chemical free energy, interface energy, surface reactions; Strong particle/PFM literature; local TEM/cell-CT are not an RVE                       |

## Existing model queries

| path_id      | task   | family   | model_series   |   mean_prediction_eV | seed_SD_eV   | applicability   |
|:-------------|:-------|:---------|:---------------|---------------------:|:-------------|:----------------|
| Devi2025:275 | A      | AIGINN   | CP21_A_legacy  |               0.4366 | —            | LIMITED_DOMAIN  |
| Devi2025:275 | A      | XGBoost  | CP21_A_legacy  |               0.4685 | —            | LIMITED_DOMAIN  |
| Devi2025:550 | A      | AIGINN   | CP21_A_legacy  |               0.4098 | —            | LIMITED_DOMAIN  |
| Devi2025:550 | A      | XGBoost  | CP21_A_legacy  |               0.4305 | —            | LIMITED_DOMAIN  |

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

| reference_id   | quantity                                 |   value_low |   value_high | original_units   |   temperature_K | conditions                                                                                                           | source_locator                                |
|:---------------|:-----------------------------------------|------------:|-------------:|:-----------------|----------------:|:---------------------------------------------------------------------------------------------------------------------|:----------------------------------------------|
| Sugiyama2011   | local jump-model diffusivity from muSR   |    3.6e-10  |     3.6e-10  | cm2/s            |             300 | regular-site/interstitial jump assumption; explicit 300 K                                                            | publisher abstract                            |
| Flack2022      | shooter-assisted self-diffusion estimate |    3.87e-08 |     3.87e-08 | cm2/s            |             700 | pristine; NPT host thermostat 700 K; mobile-ion shooting perturbs dynamics; 1120 atoms, at least 0.8 ns, 0.2 fs step | section 3.2 and Figure 6/7; methods section 2 |
| Flack2022      | shooter-assisted self-diffusion estimate |    2.01e-07 |     2.01e-07 | cm2/s            |             700 | antisite; NPT host thermostat 700 K; mobile-ion shooting perturbs dynamics; 1120 atoms, at least 0.8 ns, 0.2 fs step | section 3.2 and Figure 6/7; methods section 2 |

## Computational methods and source correspondence

| reference_id   | method_class                   | source_locator                      | limitation                                                                                                                                |
|:---------------|:-------------------------------|:------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------|
| Flack2022      | enhanced-sampling classical MD | Methods section2 and Results3       | At least0.8ns reported; shooting changes dynamical sampling. Exact defect fraction and supplementary run details not uniformly recovered. |
| Yang2011AIMD   | spin-polarized GGA+U AIMD      | accessible abstract/indexed methods | Unrecovered computational fields left missing; no assumed VASP defaults or invented structures.                                           |

No additional numerical migration barrier is inferred from metadata or a different phase.

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

- [Morgan2004: Li Conductivity in Li[sub x]MPO[sub 4] (M = Mn, Fe, Co, Ni) Olivine Materials](https://doi.org/10.1149/1.1633511) — author-hosted primary manuscript; The original dataset cites year 2003; use DOI and issue year 2004. Local barriers retain their original conventions.
- [Nishimura2008: Experimental visualization of lithium diffusion in LixFePO4](https://doi.org/10.1038/nmat2251) — publisher article/figure descriptions; A density map supplies a pathway observation, not an absolute room-temperature diffusion coefficient.
- [Sugiyama2011: Magnetic and diffusive nature of LiFePO4investigated by muon spin rotation and relaxation](https://doi.org/10.1103/physrevb.84.054430) — publisher abstract; numerical value explicit; Local jump-model diffusivity is not a GITT chemical diffusivity or an electrode effective coefficient; full experimental tables not accessed.
- [Amin2008: Ionic and electronic transport in single crystalline LiFePO4 grown by optical floating zone technique](https://doi.org/10.1016/j.ssi.2008.01.079) — publisher abstract/preview; No numerical conductivity is extracted from an inaccessible table or inferred using Nernst-Einstein.
- [Malik2010: Particle Size Dependence of the Ionic Diffusivity](https://doi.org/10.1021/nl1023595) — author-hosted primary manuscript/abstract; A material-specific defect population is needed; this is not a universal empirical D versus particle-size law.
- [Cogswell2012: Coherency Strain and the Kinetics of Phase Separation in LiFePO 4 Nanoparticles](https://doi.org/10.1021/nn204177u) — author-hosted primary manuscript; Published fitted parameters are phase- and model-specific; no parameter is adopted or simulation run here.
- [Devi2022: Effect of exchange-correlation functionals on the estimation of migration barriers in battery materials](https://doi.org/10.1038/s41524-022-00837-0) — publisher indexed methods/results; Source-wide methodology is not per-run convergence proof, and experimental activation energies can include other processes.
- [Zhu2013: Comparison of electrochemical performances of olivine NaFePO 4 in sodium-ion batteries and olivine LiFePO 4 in lithium-ion batteries](https://doi.org/10.1039/c2nr32758a) — publisher abstract and author-hosted manuscript conclusions; Absolute D curves and exact temperature are not digitized; metastable olivine must not be confused with maricite.
- [Ong2011: Voltage, stability and diffusion barrier differences between sodium-ion and lithium-ion intercalation materials](https://doi.org/10.1039/c1ee01782a) — author/laboratory publication page and primary manuscript; Matched hosts, occupancy and charge conditions are required before any cross-ion interpretation.
- [Aksyonov2018: Understanding migration barriers for monovalent ion insertion in transition metal oxide and phosphate based cathode materials: A DFT study](https://doi.org/10.1016/j.commatsci.2018.07.057) — publisher abstract and methods/results preview; The repository retains GGA metadata for some records although this paper uses multiple protocols; do not silently relabel them.
- [Tealdi2016: Feeling the strain: enhancing ionic transport in olivine phosphate cathodes for Li- and Na-ion batteries through strain effects](https://doi.org/10.1039/c5ta09418f) — publisher indexed abstract; Published MD results remain separate fidelity and are not new DFT or experimental labels.
- [BIL2026: Battery imaging library: multi-length scale and multi-modal synchrotron and laboratory battery imaging data for all](https://doi.org/10.1039/d6dd00321d) — institutional primary manuscript and existing local scan catalogue; No new image volumes downloaded; no atomic-to-specimen transport linkage inferred.
- [Flack2022: Many-Particle Li Ion Dynamics in LiMPO4 Olivine Phosphates (M = Mn, Fe)](https://doi.org/10.1021/acs.jpcc.2c02013) — full primary author manuscript, Cardiff repository; Do not use the introduction/Table1 quoted older DFT values as new independent DFT results.
- [Tealdi2012: Lithium diffusion in Li1−xFePO4: the effect of cationic disorder](https://doi.org/10.1039/c2jm35585j) — primary RSC abstract; Potential, system size and run times require full text/SI; not invented from abstract.
- [Yang2011AIMD: Li Ion Diffusion Mechanisms in LiFePO4: An ab Initio Molecular Dynamics Study](https://doi.org/10.1021/jp205057d) — primary ACS abstract; U/cutoff/cell/run duration not available in the accessible abstract.
- [SurfaceDiffusion2018: Fluid-enhanced surface diffusion controls intraparticle phase transformations](https://doi.org/10.1038/s41563-018-0168-4) — primary Nature abstract/results; Published phase-field results are literature evidence only, not parameters validated for our specimen.

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
