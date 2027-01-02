# Decision on 24R Foundations

**Defer inverse design.** The direct solver remains the reference for comparisons on the stipulated particle. The effect of an architecture on a measured cell remains unresolved. These are retrospective checks after the original storage hold. The review adds no new simulation parents, matched experimental records or fitted transport coefficients.

## What can pass between scales?

| Evidence | Supported use | Missing link |
|---|---|---|
| [Sampled DFT profiles](data/screen.csv) | The mean sampled energy range per parent is a screening target. On 867 parents from 651 held-composition groups, unit ridge on composition and space group gives MAE 0.4901 eV versus 0.4700 eV for a training median. | None of 1,681 paths qualifies as a directional barrier in this table. Path-aware features were located in the historical archive. Their matched-fold benchmark is still open. |
| [LiCoO₂ saddle and MD](../Review_24Q_W/MATERIALS_AND_STRUCTURE.md) | The ordered Li₀.₇₅CoO₂ basal saddle of 0.66338 eV pertains to one motif. Four 20 ps trajectories recorded zero persistent hops. | No NMC811 chemical tensor follows from those data. Rates require prefactors and defect statistics. Collective mobility and an equilibrium derivative are needed to relate motion to chemical diffusion. Zero observed jumps do not establish zero diffusivity. |
| Historical 23V phase field | The 48³ periodic LiFePO₄ example evolves a conserved single-crystal Li fraction using Cahn–Hilliard dynamics. It can test conservative remapping of composition. | This review uses static structures. NMC811 grain growth requires appropriate order parameters, interface energies, mobilities and processing history. No phase-field snapshot transfer was executed. |
| [Site 5 EBSD](../Review_24Q_W/ebsd/EBSD.md) | Crystallographic orientations and a 2D profile distribution from one NMC811 specimen. | Unknown depth, accessibility, chemical diffusivity and boundary kinetics. The synthetic masks and cell records have no matched specimen assignment. |

## Morphology and fields

The measured diameter quantiles Q10/Q50/Q90 are 0.219/0.370/0.707 µm for 1,605 interior profiles. The eight nine-grain controls give 0.573/1.448/2.323 µm at the primary sampling placement. With 800 uniform sites, four previously examined seeds and two placements give pooled medians of 0.357–0.361 µm and Q90 of 0.550–0.553 µm. For seed 240700 at −¼ pixel, medians by x, y and z section normal are 0.314, 0.430 and 0.433 µm. Pooling masks this difference. The pilot is still too narrow in its upper tail. No new generator has been qualified.

The 32 [Site 5 checks](data/mesh.csv) at each time combine four related sections, two ports, two orientation assignments and two histories. A 50 nm mesh was compared with a 25 nm refinement after averaging fine vectors over each 2 × 2 × 2 block. Flux discrepancy means RMS difference divided by the RMS of the corresponding restricted reference. At 240 s the median vector discrepancy was 2.51%. The z component had median 28.41%, maximum 38.61% and maximum absolute RMS difference 0.00568 µmol m⁻² s⁻¹. Its median share of squared vector error was 45.8%. At 242 s the maximum vector discrepancy rose to 4.35%. The small z amplitude makes a component-specific relative error sensitive to its denominator.

The separate full-tensor versus nearest-axis difference of 20.78% concerns the first z slice of one loaded patch. That comparison changes the constitutive approximation. The patches use 48 nm equivalent normal resistance length and no lateral sheet. The nine-grain model uses 240 nm and a lateral sheet. A match in net current cannot identify either local law. No new whole-particle signed-field or hottest-5%-area convergence claim is supported.

## Which ML result survives the controls?

Each training fold uses 28 matched contrasts from seven parents and scores four contrasts on the eighth. For each output and placement, let x be the coarse contrast and y its fine reference. With z standardized using the training mean and population standard deviation of x, the ridge predictor is

$$
\hat y=x+\bar r+z\frac{\sum_{i\in T} z_i(r_i-\bar r)}{1+\sum_{i\in T}z_i^2},\qquad r_i=y_i-x_i.
$$

The controls are x and x plus the training mean residual. Adding a shared offset to both arms would cancel in the contrast. The verifier changes withheld references and requires predictions and coefficients to remain exactly unchanged. Each placement is scored in its own leave-one-parent-out replay. Both draw on the same exposed networks. [Per-parent errors and coefficients](data/parents.csv) include the largest network-specific failures.

- **Voltage and surface lag.** Keep as candidates. At the second placement, the B−S MAE moves from 1.968 to 1.442 µV and from 0.124 to 0.091 mol m⁻³. Under the assumed linear equilibrium slope, the B−S lag contrast divided by 63,104 mol m⁻³ already approximates the B−S voltage contrast in volts. These outputs are strongly related.
- **Peak current.** Retain the constant correction as a benchmark. The target is 100 × (peak S / peak B − 1). Ridge worsens MAE by 0.173 and 0.373 percentage points across placements. A pointwise maximum does not determine the mean of the highest-current 5% by area.
- **F−R and spatial predictions.** One of 32 fine F−R contrasts reverses sign between placements. There is no learned three-component flux field in this release. No spatial speedup or robust ranking follows.

[Solver costs](data/timing.csv) use only matched successful receipts. For each pair divide the sum of both fine-arm durations by the corresponding sum of coarse durations. The median ratios are 14.76× for 20/32 pairs at placement 0 and 16.93× for 16/32 at placement 1. Blank fine times belong to inherited controls lacking comparable receipts. Jobs include recovery to 360 s and can differ in scheduling and retained diagnostics. Both ML and a constant offset would pay for the coarse physics. No incremental end-to-end speed advantage for ML has been demonstrated.

## Engineering bound and next study

The two electrode inventories independently give 5.153198326 Ah. Going from 10% to 80% needs 3.60724 Ah or 14.429 A on average over 900 s. Even without taper the 10 A reference delivers at most 2.5 Ah. In the [finest of the three archived grid calculations](data/m50.csv), the 4.2 V ceiling is reached at 767.09 s with 2.1308 Ah delivered. Another 0.3242 Ah arrives by 900 s. The simulated total is 2.4550 Ah and 57.64% SOC. These model outputs are not charging instructions.

The particle pulse spans only 0.0017545 filling versus 0.41309 for the separate M50 stoichiometric interval. Applying that pulse correction over the entire SOC range would extrapolate by more than two orders of magnitude. Kuhn 2327, Kim MJ1, the M50 reference and the EBSD specimen remain separate. No matched particle-to-cell correction was validated.

**24S priority.** Use a registered 3D region with independently characterized depth and surface exposure. Hold Li inventory, drive, kinetics, normal resistance and sheet transport fixed. Compare rotated tensors against coarsened versions on the same region, test grid shifts and check signed component errors, integrated normal current, upper-5%-area current and voltage together. Freeze the predictor and assess unseen networks against the direct solver and offset control before ranking candidates.
