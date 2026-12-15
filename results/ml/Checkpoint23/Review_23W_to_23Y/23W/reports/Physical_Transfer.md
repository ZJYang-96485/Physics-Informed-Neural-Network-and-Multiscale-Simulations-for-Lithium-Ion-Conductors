# Which measurement could overturn the recommendation?

**Measure the normal concentration jump and current together on a registered NMC811 bicrystal.** Establish the fast-direction coefficient on a matched single crystal and record the length scale. Pair the bicrystal with a separate surface exchange measurement at the same Li fraction, temperature and phase. The [evidence audit](Equations_and_Evidence.md) found no public record joining these quantities to grain frames, real contact geometry, surface accessibility and time-resolved uptake on the same particle. Experimental validation remains open.

## Synthetic inverse experiment

All observations here are simulated. The nominal 4 µm V9548 mask was loaded from an empty reference with a unit bath. On the first grid the truth was $(\beta,\mathrm{Bi},\tau)=(0.06,1,0.003)$. We recorded active-volume filling at seven reference times from 0.04 to 0.40 plus optional mean filling in four nonoverlapping radial bins. Membership is fixed by the parent 8³ cell centers with breaks at 0.26, 0.40 and 0.50 bounding lengths. Assumed independent Gaussian standard deviations are 0.005 for the integrated fraction and 0.01 per bin. Inventory and profiles are treated as separate measurements. Summing the same imaged pixels to obtain inventory would require a correlated likelihood. These are assumed resolutions and noise levels.

For forward response $f(\theta)$, measurements $y$ and noise $\sigma$, use $\chi^2=\sum_k[(f_k-y_k)/\sigma_k]^2$, with relative weights $\exp[-(\chi^2-\chi^2_\min)/2]$. The first discrete sensitivity analysis uses equal mass per tested grid point, ten β, eleven Bi and three τ values, and eleven time scale multipliers $a=(D_0/L^2)/(D_0/L^2)_\mathrm{ref}$. The 330 distinct 16³ forward solves and a 24³ truth all passed the pulse checks. The 32 paired noise draws on the matched mesh gave median counts of 104 candidate settings within four loss units using inventory alone and 35 with profiles. This is a descriptive neighborhood. It has no confidence-level interpretation. See [examples](../data/Indistinguishable.csv), [grid](../data/Recovery_Grid.csv) and [observations](../data/Synthetic_Observations.csv).

A second synthetic truth at $(0.052,1.08,0.004)$ lay between grid points. We integrated the interpolated response over 131,072 scrambled Sobol points with independent uniforms over the original four coordinates and log length relative to 4 µm uniform over $[-0.1,0.1]$. The largest off-grid interpolation discrepancy at this truth was 0.00014 in scaled filling. Changing 16³/0.01 to 24³/0.005 moved one observation by 0.00981. The grid effect approaches the assumed spatial noise level.

| Observation, 24³ synthetic truth | Median SD β | Median SD Bi | Median correlation β, Bi | Median SD of relative $R_n$ |
|---|---:|---:|---:|---:|
| Inventory | 0.0501 | 0.1701 | −0.097 | 0.984 |
| Inventory and radial profiles | 0.0475 | 0.0718 | −0.734 | 0.829 |
| Profiles plus independent clock | 0.0422 | 0.0519 | −0.619 | 0.770 |
| Profiles plus independent Bi | 0.0425 | 0.0442 | −0.582 | 0.775 |
| Profiles plus independent β | 0.0026 | 0.0504 | −0.126 | 0.078 |

The table summarizes 12 repeated noise realizations, with the inventory retained in every row. Independent constraints are hypothetical log-scale SD 0.05, centered on truth. The last row puts information directly on the disputed parameter, so much of the gain is imposed. The minimum effective sample count for such a concentrated approximation merits caution. The [complete sensitivity table](../data/Nuisance_Summary.csv) includes effective sizes and estimation errors. The [correlations](../data/Scale_Correlation.csv) show which combinations remain confounded. These are conditional model sensitivities, separate from prediction intervals on simulated G.

There is an exact scaling ambiguity. If $L\to uL$, $D_0\to u^2D_0$, $R_n\to R_n/u$, $k_s\to uk_s$ and $P\to u^3P$, then β, Bi, τ and $D_0/L^2$ are unchanged. A normalized uptake history alone cannot identify the dimensional parameters. [Discrete solves](../scripts/inversew.py) · [Off-grid sensitivity](../scripts/nuisancew.py).

## Chemistry-specific checks

**LiCoO₂.** The 23V climbing-image path gives 0.66338 eV for one ordered periodic vacancy environment at $x=0.75$. The ±2% comparisons used constrained bridge configurations. We used 12 archived PBE single-point calculations displaced on either side of the site and bridge along three coordinates. These were held out of the earlier potential comparison. Possible overlap with pretraining data is unknown. With the same [CHGNet](https://doi.org/10.1038/s42256-023-00716-3) v0.3.0 checkpoint on CUDA, the RMS force-component error over 540 components is 0.17881 eV Å⁻¹. Mean per-structure RMS error is 0.13317 near the site and 0.21496 near the bridge. This challenges the uncalibrated potential and leaves the PBE result specific to that path. [Per-component forces](../data/Force_Components.csv) · [Input hashes](../data/Force_Audit.csv) · [Re-evaluation](../scripts/forcesw.py).

For a yield estimate only, assume the same barrier on $m$ eligible directions and a prefactor $\nu$. Expected count is $N_\mathrm{ion}t\,m\nu\exp[-E/(k_BT)]$ using [transition-state theory](https://doi.org/10.1016/0022-3697(57)90059-8). Even at 10 THz and six directions, the warmer 1,440 ion ps at a mean 373.03 K gives about $9.4\times10^{-5}$ expected events. The historical 20 ps plus 60 ps with zero persistent hops remains censored. A zero-count Poisson sensitivity gives $-\ln(0.05)/(N_\mathrm{ion}t)$ under independent constant rates. Neither MD nor DFT was extended. Tracer motion uses individual displacements, collective transport uses their correlated sum, and chemical diffusion also requires a thermodynamic factor. [Yield cases](../data/Exposure.csv).

**LiFePO₄.** The 30 nm periodic calculation uses a regular-solution free energy with $\Omega=0.115$ eV/site and $\kappa=5.02\times10^{-10}$ J m⁻¹ as [literature priors](https://doi.org/10.1021/nn204177u). In scaled variables,

$$
\partial_{t^*}x=\nabla\cdot M\nabla\mu,\qquad
\mu=\theta\ln[x/(1-x)]+1-2x-K\nabla^2x,
\quad\theta=k_BT/\Omega,\quad K=\kappa/(\rho\Omega L^2).
$$

$\rho$ is the site number density and $\Omega$ is converted to joules in $K$. Probe diffusivity multiplies $\mathrm{diag}(0.125,1,0.125)$ by $0.1+0.9(1-x)$ or $0.1+3.6x(1-x)$. No feedback from the cap problem alters phase evolution. Three archived and six new 48³ initializations compare scaled times 0 and 0.08 with 24³ to 48³ probe checks. All 18 paired endpoint tests passed the field criteria. The nominal decrease of 41.39% becomes 67.06% with the symmetric law. Across initial states the decreases span 24.98–44.21% and 60.45–67.06%, respectively. A constant coefficient gives unchanged response by construction. [STXM movies under reaction loading](https://doi.org/10.1038/s41586-023-06393-x) differ from a closed periodic system. No matched timed front or uptake trace was fitted. [Dependence](../data/Phase_Dependence.csv) · [Test](../scripts/phasew.py).

**Spinels.** At 400 K with a 4 µm reference length, the two [LiMn₂O₄ tracer interpretations](https://doi.org/10.1039/C9CP05128G) give $P/(D L)=0.5203$ and 0.3410 from the same nine pellet profiles. They are alternative tangential scales, with segregation and width conventions inherited from the tracer analysis. Neither determines normal resistance. [Sheet sensitivity](../data/LMO_Only.csv). For [LNMO diffraction](https://doi.org/10.1038/s41467-024-55010-6), [scan metadata](https://osf.io/a7knf/) link 50 and 13 scans on two tracks to state, while 15 scans on another track have no qualified state join. The measured reflection constrains phase coexistence. No timed front speed or chemical coefficient follows. [Track checks](../data/LNMO_Only.csv). These compositions supply no NMC811 parameter. A particle pulse cannot establish 900-second cell charging, lifetime or fabrication feasibility.

