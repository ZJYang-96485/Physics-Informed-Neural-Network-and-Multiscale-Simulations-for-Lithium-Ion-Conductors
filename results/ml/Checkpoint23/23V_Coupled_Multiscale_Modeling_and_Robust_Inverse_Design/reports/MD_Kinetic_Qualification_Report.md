# What did 80 ps of molecular dynamics resolve?

**NO-GO for a diffusivity tensor.** All four independent velocity seeds remain confined to the local site environment over each 20 ps window. The absence of counted hops is a statement about exposure and the chosen potential. The material diffusivity is unknown.

## Choice of potential

The [potential audit](../sources/Potential_Qualification.csv) includes CHGNet, MACE-MP-0, a published shell model and the missing state-specific fit. The available [CHGNet](https://doi.org/10.1038/s42256-023-00716-3) checkpoint supports the required elements and periodic forces. The other models were not run here. Neither element coverage nor inclusion of magnetic information validates the relevant oxidation, vacancy or interface environments.

The ASE calculator uses package 0.4.2 and weights 0.3.0. The [environment receipt](../logs/MD_environment.json) identifies the checkpoint and SHA-256. On five fixed PBE climbing-band structures its sampled maximum is 0.54572 eV against 0.66338 eV. At the endpoint the maximum atomic forces are 0.426 versus 0.014 eV Å⁻¹, and at the climbing structure 0.666 versus 0.010 eV Å⁻¹. The reference and learned energy surfaces differ substantially. CHGNet was used as a model stability and residence experiment. Neither the equilibrium cell nor defect thermodynamics have been independently validated.

## Integration and checks

The relaxed x = 0.75 structure was minimized using FIRE with the potential at fixed cell. A 2 × 2 × 2 repetition gives 120 atoms including 24 Li. The vacancy motif repeats. Maxwell velocities were initialized separately, with a 2 ps Langevin stage at 1 fs and friction 0.02 fs⁻¹. Total translation was removed before fixed-energy velocity Verlet production. The [temperature study](https://doi.org/10.1016/j.electacta.2025.147707) motivates caution when heating a delithiated cell. The chosen 380 and 300 K setpoints are computational choices. No equilibrium phase boundary was inferred.

Two 1 ps pilots from one thermalized state compare 1.0 and 0.5 fs. Peak-to-peak total energy per atom changes from 0.0712 to 0.0226 meV, and mean temperatures are 414.9 and 414.7 K. The pilots and all equilibration segments are excluded from production totals. The older 23U 1.6 ps run with a 700 K target is also excluded. Every block of 500 steps records positions, restart velocities, temperatures and energies.

| Seed | Initial target, K | NVE mean ± temporal SD, K | Energy span, meV/atom | Drift, meV/atom/ps | Largest Li excursion, Å | Late basal exponent | Hops |
|---|---:|---:|---:|---:|---:|---:|---:|
| 272 | 380 | 369.2 ± 19.1 | 0.395 | 0.0112 | 0.985 | 0.049 | 0 |
| 273 | 380 | 365.4 ± 19.7 | 0.690 | -0.0235 | 0.932 | -0.027 | 0 |
| 274 | 380 | 384.5 ± 19.9 | 0.282 | -0.0021 | 0.951 | 0.014 | 0 |
| 275 | 300 | 321.6 ± 17.0 | 0.353 | 0.0158 | 0.927 | 0.011 | 0 |

The smallest sampled fraction of Co sites with six O neighbors within 2.42 Å was 0.999922. The maximum drift-corrected scaffold RMS displacement was 0.251 Å. These are local checks. A small periodic cell cannot establish macroscopic phase stability. The across-seed standard deviation of the mean temperature for the three higher-temperature runs is 10.1 K. The lower-temperature condition has one seed.

## Motion and site residence

Fractional increments are reduced by the nearest integer and accumulated in Cartesian space. The largest single-atom step is 0.0362 Å. Subtract the mass-weighted Co–O displacement. At each lag average Li displacement products over ions and time origins. Store all nine entries of the second moment and the collective trace. Fit the basal sum slope divided by four, and axial slope divided by two, separately over approximately 1–3, 3–6 and 6–10 ps. These are diagnostics. The late in-plane log exponents for the three 380 K initializations average 0.012, far from linear diffusive scaling. Fitted windows include changes in sign.

An ion must occupy a distinct ideal periodic site within 0.90 Å for at least 0.15 ps. The assignment includes the stacking translation. The [detector checks](../data/Residence_Unit_Tests.csv) recover a known periodic forward and reverse pair and reject a brief visit and pure drift. The test signals are excluded from the physical data. Varying the capture radius over 0.75, 0.90 and 1.05 Å and the dwell over 0.075, 0.15 and 0.30 ps leaves all counts at zero. The 96 production Li residence records are right-censored. No independent hopping correlation, waiting-time distribution or Arrhenius slope can be estimated.

For a homogeneous independent Poisson process, the upper one-sided 95% per-ion rate with zero events is −ln(0.05) divided by exposure. For the 380 K initializations it is 0.00208 ps⁻¹ across 1,440 ion·ps. For 300 K it is 0.00624 ps⁻¹ across 480 ion·ps. These are detection limits under assumptions, with different actual mean temperatures. They do not bound the diffusion coefficient.

## Why additional ordinary MD has low value

Use the [rate scenarios](../data/Rate_Scenarios.csv) as a scale estimate. For each observed mean temperature, assume six exchange directions, uncorrelated vacancy fraction 0.25, and an illustrative prefactor of 10¹³ s⁻¹. Over the higher-temperature exposure the fixed CI energy gives 2.6e-05 expected attempts into vacancies and the lower CHGNet fixed-image energy gives 0.000976. A target mean of 30 events would require roughly 1,155,467 or 30,740 times that exposure respectively. Thirty is an illustrative planning count. It does not guarantee independent hops or a stable slope. Changes in spacing, defect clustering and the unmeasured prefactor can move these estimates by orders of magnitude.

The [KMC study](../data/KMC_Replicas.csv) instead tests correlations on two periodic triangular lattices. An occupied site exchanges with any vacant nearest neighbor at the same unit rate. Reverse edges share the rate for equal-energy sites. The physical scenarios check detailed balance using the small endpoint energy offset. Unwrapped lattice walks span both basal directions and site labels were checked modulo each periodic dimension. Across 5.76 million events, the 20 × 20, 25% vacancy tracer correlation is 0.666 with a 95% replica interval of 0.642–0.689. Its independent-hop denominator uses vacancies divided by all other sites. This calculation supplies a model-dependent multiplier. It does not establish a physical network rate.

Require multiple vacancy environments, rates in both directions, a validated potential or rare-event path data, an independently estimated thermodynamic factor and collective correlations before transferring a chemical coefficient. Keep all three absolute MD observables blank in the [tensor registry](../data/Diffusion_Tensor_Registry.csv).

[Equations 16–21](Physics_Equations_and_Sources.pdf) · [Trajectory manifest](../data/MD_Trajectory_Manifest.csv) · [Displacement windows](../data/Window_Diagnostics.csv) · [Exposure](../data/MD_Exposure.csv) · [Threshold sensitivity](../data/Residence_Sensitivity.csv) · [Conditional sampling costs](../data/Sampling_Burden.csv)
