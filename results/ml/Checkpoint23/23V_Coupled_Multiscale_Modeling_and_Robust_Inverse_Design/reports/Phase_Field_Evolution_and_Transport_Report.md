# From a moving composition field to directional transport

**GO for closed numerical evolution and one-way transfer. CONDITIONAL for the physical model. NO-GO for an absolute front speed.**

A regular-solution Cahn–Hilliard calculation evolves a conserved Li fraction. Its fields represent phase separation inside a single crystal. Neither a grain-growth order parameter nor a recrystallization clock is inferred. NMC811 grain shapes enter separately as static interventions. No measured grain-boundary mobility, temperature history and anisotropic energy surface were available together to calibrate a growth model.

## Physical inputs

The [Cogswell and Bazant fit](https://doi.org/10.1021/nn204177u) supplies Ω = 115 meV per site and κ = 5.02 × 10⁻¹⁰ J m⁻¹. Four Li sites in a [291.76 Å³ cell](https://doi.org/10.1103/PhysRevB.92.024404) give the normalization. At 300 K and 30 nm these correspond to θ = 0.22480 and κ* = 0.0022081. The fitted coherent interfacial energy is contextual. We did not equate it to a grain-boundary energy or prescribe it in addition to the gradient penalty. Removing coherency strain changes the physical problem. The baseline fast-to-slow mobility ratio of four, the rotated axis, penalty variations and initial perturbations are hypothetical. No measured chemical clock, elastic field or reaction flux is imposed.

## Numerical qualification

The initial 16 two-dimensional screens and six three-dimensional cases each compare two meshes and two timesteps. These form 66 solver runs. Fourier modes preserve the mean exactly up to roundoff under periodic boundaries. The stabilization coefficient is 3. At 270 K a 48² calculation with step 10⁻⁴ reached −0.00162 at step 364. It was rejected. The cool and stronger-interaction cases use 2 × 10⁻⁵ and 10⁻⁵. Other paired steps are 10⁻⁴ and 5 × 10⁻⁵. No clipping is used. All accepted runs dissipate free energy and preserve the mean within 3 × 10⁻¹⁶. For the primary 24³ versus 48³ comparisons and timestep tests, the maximum composition discrepancy is 3.04% or less in relative L² and maximum threshold disagreement is 1.07% by volume. Comparisons use aligned block averages.

## Transport handoff

At nine times from s = 0 to 0.08, 48³ fields are restricted by volume average. The single-crystal fast direction is transferred together with composition. A new linear-response solve uses frozen coefficients with a separate driving field. This diagnostic does not feed a second diffusion current into the conserved equation. The coefficient laws, clocks and interface convention are in [equations 22–27](Physics_Equations_and_Sources.pdf).

The primary probe scales as 0.1 + 0.9(1 − c). Conductance along the fast axis falls from 0.58449 to 0.34257, about 41%. Flux coefficient of variation rises from 0.023 to 0.199. At the final time the stiffer-gradient case gives 0.4087, the isotropic mobility case 0.3986 and the lean case 0.4989. In the rotated run, no coefficient-above-0.55 cluster spans the driven caps at the end, yet G remains 0.3459. Transport can cross slower material. Threshold connectivity alone cannot predict conductance.

The alternative mixed-phase law changes the baseline trajectory from 0.98892 to 0.32573. It supplies a sensitivity test of the probe assumption. The initial 12³ to 24³ screen passed 151 of 171 scalar and field comparisons. All fast-axis states and unresolved cases were checked at 24³ to 48³. The admitted table contains 108 responses at 24³ and 63 at 48³. Visualized cutaways use the common 24³ field. Quantitative curves use the finest qualified response per state.

## Generalization to new initial conditions

The phase correction uses only 8³ G, composition spread, flux variation, spanning fraction and mean filling. The first comparison holds back seed 552 from training on variants of seed 927. Applying the particle-derived offset to this different task raised MAE from 0.0329 to 0.0651. We then froze the comparison for six additional 3D initializations with three numerical runs per seed. All 54 snapshots passed the phase and scalar checks. Their pooled MAE was 0.03184 without correction, 0.02186 with a phase offset, 0.00479 with phase ridge and 0.00553 with the phase GP. The independent unit is the initial field, not a frame. Training still uses one seed across five controlled variants. There is no evidence here for a transferable electrochemical surrogate across materials.

[Run manifest](../data/Phase_Field_Simulation_Manifest.csv) · [Convergence](../data/Phase_Field_Convergence.csv) · [Probe admission](../data/Probe_Admission.csv) · [Additional initializations](../data/Phase_Transfer_Test.csv) · [Prediction audit](../data/Phase_Transfer_Predictions.csv)
