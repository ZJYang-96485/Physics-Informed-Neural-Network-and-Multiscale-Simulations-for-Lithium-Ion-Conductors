# External measurements and the limits of validation

**GO for a same-publication directional tracer comparison. NO-GO for independent validation of particle charging.** The [source register](../data/Experimental_Evidence_Registry.csv) carries forward source identities and reuse constraints. Archived numerical inputs were preferred over re-downloading microscopy.

## A directly comparable observable

[Uxa et al., Chemistry of Materials 35 (2023), Table 2](https://doi.org/10.1021/acs.chemmater.3c00359) report near-stoichiometric single-crystal LiCoO₂ isotope tracer diffusion from SIMS. Seven numerical entries and quoted errors were checked against the table. Excluding the 300 °C basal and 500 °C c-axis values from fitting gives the following log-weighted interpolation results. Values are in m² s⁻¹.

| Direction | Temperature | Fit points | Prediction | Observed | Prediction / observation |
|---|---:|---:|---:|---:|---:|
| ab | 573.15 K | 2 | 1.570 × 10⁻¹⁶ | (1.6 ± 0.6) × 10⁻¹⁶ | 0.981 |
| c | 773.15 K | 3 | 5.029 × 10⁻¹⁹ | (3.5 ± 1.4) × 10⁻¹⁹ | 1.437 |

These held-out temperatures were visible during the source audit and belong to the same study. The test is retrospective. The directional fitted slopes are 0.792 and 0.959 eV, respectively. Two points determine the basal line exactly. Neither slope measures a single vacancy saddle at x = 0.75. Quoted errors were used as log-scale weights. Distributional assumptions and the tiny sample limit interpretation.

## A compatible material-specific chain

Only 673.15 K has direct measurements in both directions. The crystal-frame tracer tensor has entries 1.7 × 10⁻¹⁵, 1.7 × 10⁻¹⁵ and 6.0 × 10⁻²⁰ m² s⁻¹. In ideal equal-thickness blocks with external x drive and zero contact resistance, the serial prediction is 1.200 × 10⁻¹⁹ and the parallel prediction is 8.500 × 10⁻¹⁶ m² s⁻¹. The full tensor code reproduces both analytic limits at 6³ and 12³. This verifies tensor rotation and parameter transfer.

For a 4 μm initially tracer-free slab with both surfaces maintained at fixed tracer fraction, the [plane-sheet solution](https://people.bath.ac.uk/ensdasr/PAPERS/Crank-The-Mathematics-of-Diffusion.pdf#page=64) gives 68.45% uptake in-plane and 0.415% along c after 900 s. The corresponding 80% times are about 1,335 s and 3.78 × 10⁷ s. At this temperature the limiting full thicknesses for 80% in 900 s are 3.28 μm and 0.0195 μm. The latter is a mathematical thin-slab estimate requiring a separate surface and continuum assessment. A cell-centered finite-volume check at 2,048 cells differs by 0.000018 in the thin c-axis penetration case. The shaded ranges sample 10,000 lognormal sensitivities using reported relative errors as log standard deviations. They are conditional on the forward model. The SIMS deposition and annealing protocol did not measure this slab response.

## Other materials

- **NMC811.** The archived [Site 5 acquisition](https://zenodo.org/records/18037709) and [processed maps](https://zenodo.org/records/18037703) support one registered specimen. We used 1,605 section-interior grain frames. Ten independent draws per geometry were each assigned directly and ordered to preserve the rank of the original fast-axis projection. Draws were without replacement within a trial. These are synthetic volume assignments. The low-contrast drawn mean G values were 0.539, 0.568, 0.567 and 0.555 for U12, U34, V9430 and V9548. Only two of 80 high-contrast assignments passed the full gates. No independent specimen inference follows.
- **LiMn₂O₄.** The [bulk and boundary study](https://doi.org/10.1039/C9CP05128G) supports parallel and brick reanalyses of nine shared Type B pellets. At 400 K the median sheet-to-bulk length P/D is 1.36 or 2.08 μm. At 4 μm the corresponding ratios are 0.341 and 0.520. Taking opposite marginal quantiles gives a sensitivity envelope, not a joint credible interval. P includes width and possible segregation. It does not determine normal resistance.
- **LiFePO₄.** The [regular-solution fit](https://doi.org/10.1021/nn204177u) supplies priors for a closed benchmark. Surface energy traces in the archive are separate from bulk [010] channel kinetics. No matched measured phase-front trajectory with the simulated initial and boundary conditions was established.
- **LNMO.** Recounting the [OSF scan keys](https://osf.io/a7knf/) gives 50/50 primary and 13/13 supplementary 0.1 C matches. The 15 supplementary 0.5 C entries remain unregistered. Voltage and discharge metadata do not determine a phase-specific tensor or an absolute interface speed.
- **NMC532.** The two archived 252³ active-phase masks at 0.398 μm spacing have 50.11% and 41.29% active fractions. Six-neighbor spanning components cover 99.81% and 98.32% of active volume. These different electrode treatment states contain no grain rotations. They cannot validate NMC811 EBSD transfer.
- **Li₂MnSiO₄.** Retain polymorph-specific structural and historical path data as exploratory evidence. No absolute transfer is supported.

[Tracer fit](../data/Tracer_Holdout.csv) · [3D checks](../data/Tracer_3D.csv) · [Slab scenarios](../data/Tracer_Slab.csv) · [Specimen tests](../data/Site5_Assignment.csv) · [Spinel sheets](../data/LMO_Sheet_Scale.csv) · [Scan audit](../data/LNMO_Observable.csv) · [Mask audit](../data/NMC532_Connectivity.csv)
