# Checkpoint 24J | Equations and validation design

## What was predicted

The design team aims to predict effective lithium transport from microstructure and operating conditions and then use those predictions to identify promising structures. Here the particle outcomes are concentration gaps, spatial variation and flux under a **prescribed** rate. No experiment in this campaign calibrates a diffusion tensor or determines wall exchange. A smaller gap at fixed lithium removal does not determine how quickly a complete cell can charge.

The [24I release](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/07a6775f20055b1aa34cfb2572955f5f1e22c946/results/ml/Checkpoint24/Review_24I) is the baseline. A byte-preserving export passed the public checker, covering 246 files and five regenerated forecast tables. The two D34F and D35F open M exclusions at 100 s remain in the original 598/600 admissions. See [replay](../results/24I_check_review.txt) and [companion diagnostics](../results/audit/). D01–44 are seen. D34 had a negative 900 s Rb interaction (−122.39 mol m⁻³) while the texture contrast still shrank from 244.21 to 121.83. D37 and D41 remain unresolved in the earlier test.

The [locked protocol](../protocol/plan.json), [forecast receipt](../logs/ISSUE.txt), [hashes](../locked/seal.json) and [measurement issue](../protocol/cell_issue.json) establish ordering. The particle receipt preceded the first D45 fine solve. Each forecast was frozen at 32³ with nominal 5 s steps. The native folder retains all arrays and generation dependencies on the local archives. This review includes the issued tables, plot sources, redacted receipt copies and a score replay. The native CPU archive stays local. The public copies replace ten absolute file paths with numbered aliases while preserving their digests.

## Geometry and constitutive assumptions

One independent unit is a nine-grain network. The 4 µm box has solid $|y|^{2.4}+|z|^{2.4}<1.94^{2.4}$ outside the slot $|x|<1.5,\ y>-0.25,\ -0.125\le z<0.125$ in centered µm. Seed 24160000 plus ID fixes grain centers. Use nearest centers with inherited metric weights (0.45,1,1). Seed 24170000 plus ID fixes R. Natural D45–50 use the original F rule that minimizes the magnitude of the slow axis projection onto the grain-center radius. The cut and tessellation, available inventory, exterior, mesh and forcing stay matched across assignments. B seals the slot and O activates its faces.

For D51–110 the supplied challenge helper enumerates alternative cardinal slow axes with the same counts as R. The volume-averaged tensor changes by at most 0.05 in any diagonal entry in units of $D_0$. For a surface S, use the actual raster faces and define

$$
E_S=\frac{\sum_{f\in S} A_f\,\mathbf n_f^T D_{g(f)}\mathbf n_f}{D_0\sum_{f\in S}A_f},\qquad
\delta_S=E_S(F)-E_S(R).
$$

The exterior and slot changes must have the same designated sign and absolute value ≥0.01 at 32³ and 96³. Alternating +, − from the first eligible candidate gives D51–56. F here is count-preserving. The remaining 54 candidates were beyond quota. All 60 were screened without transport labels. [Lineage](../results/Lineage.csv), [screen](../results/Candidates.csv), [coefficients](../results/Geometry.csv) and [stability](../results/primary/Rule_robustness.csv) preserve the audit. No later geometry substituted for a difficult case. The forecasts are $\mathrm{sign}(\delta_{\rm exterior})$ and $-\mathrm{sign}(\delta_{\rm slot})$ at 32³. A magnitude below $10^{-12}$ abstains. D50 has a slot abstention. These descriptors are possible predictors, with many other spatial changes left uncontrolled.

## Conservation and exchange

$$
\partial_t c+\nabla\cdot\mathbf J=0,\quad
\mathbf J=-D_g\nabla c,\quad
D_g=D_0(\mathbf I-\tfrac78\mathbf a_g\mathbf a_g^T).
$$

The inherited scenario uses cardinal $\mathbf a_g$, $D_0=4\times10^{-15}$ m² s⁻¹, $\ell=4$ µm and $c_*=63104$ mol m⁻³. Thus $t_*=\ell^2/D_0=4000$ s and $J_*=c_*D_0/\ell=63.104$ µmol m⁻² s⁻¹. Set $u=c/c_*$, $h=1/n$, $d_k=D_{kk}/D_0$ and $\Delta\tau=\Delta t/t_*$. Backward Euler at bulk node i gives

$$
h^3(u_i^{m+1}-u_i^m)/\Delta\tau+\sum_jG_{ij}(u_i^{m+1}-u_j^{m+1})+\sum_{f\in i}Q_f^{m+1}=0.
$$

Within a grain $G=hd_k$. Each adjacent grain connects to the zero-storage sheet by $[1/(2hd_k)+0.06/(2h^2)]^{-1}$. For an edge shared by m sheet faces the pair conductance is $2(0.003)/m$. Opposite-face vector contributions are averaged with consistent Cartesian signs. With $g_f=2hd_k$, $\eta_f=1$ on the exterior and 0 or 1 on the slot, solve for a common bath potential-like concentration $u_b$ from the prescribed dimensionless loss increment,

$$
Q_f=\frac{g_f\eta_f h^2}{g_f+\eta_f h^2}(u_i-u_b),\qquad
u_{s,f}=u_i-Q_f/g_f,\qquad
\sum_f Q_f=V_s\Delta q/\Delta\tau.
$$

$V_s$ is dimensionless solid volume. The prediction target uses the same geometric exterior even for an open wall. The active-face mean is a separate diagnostic. Concentrations and gaps have units mol m⁻³.

$$
L=c_*\left[\langle u\rangle_{\rm solid}-\frac{\sum_{\rm exterior} A_fu_{s,f}}{\sum_{\rm exterior} A_f}\right],\qquad
J_{\rm RMS}=\sqrt{\langle\|\mathbf J\|^2\rangle_V}.
$$

The coefficients and source status are in the [inherited parameter ledger](../results/Provenance.csv). Its entries for prior studies, including fitted VTC6 constants, apply to those studies only. See the [current fits](../results/Cell_models.csv) and [cell methods](Measurements.md). The historical Li₀.₇₅CoO₂ calculation gives a single vacancy-path energy of 0.66338 eV. Zero persistent hops over 80 ps cannot identify a diffusivity. The LiFePO₄ phase-field example compares illustrative mobility functions. The NMC811 EBSD patch has measured 2D orientations at 50 nm sampling. None provides the internal geometry, boundary conductance or absolute transport constants of these synthetic particles.

## Forcing and reduced dynamics

The middle layer of archived D17R blocked core10 supplies $r=N a_*/(\ell c_*)$ in s⁻¹, with molar flux $N=j/F$ and the inherited area factor. Integrate the native trace by trapezoids and interpolate cumulative loss $q$ to each schedule. Use differences of cumulative loss. With $a=q(800)$ and $x=q/a$ before 800 s,

$$
q_{\rm Rb}=q,\qquad q_M=q+0.8a x^2(1-x)^2,\qquad
q_W=q+1.6a x^2(1-x)^2(1-2x).
$$

All revert to q at 800 s. W has positive and negative departures. It is solved independently on D45–47. Rb is shared. The 100, 144, 800, 850 and 900 s knots are exact. The inbound step at 800 s differs. After the join, increments match. At 900 s loss is 0.283048 of site capacity. Matched differences in inventory must be below $10^{-6}$. The repeated equal-history tests and reflected histories on seen networks check linearity in [Mirror](../results/Mirror.csv).

The reduced solver subtracts the known mean. For a fixed particle and wall, let P be the homogeneous 5 s update and b its response to unit loss on that subspace. Orthonormalize $b,Pb,\ldots,P^{15}b$ twice to form V. Put $H=V^TPV$ and $g=V^Tb$. For step fraction $s=\Delta t/5$ and signed loss increment $\delta q$ relative to Rb,

$$
[(1-s)H+sI]z_{m+1}=Hz_m+g\delta q,\qquad
\Delta c=c_*[Vz_{m+1}-(q_{\rm alt}-q_{\rm Rb})\mathbf1].
$$

At late clocks with a full 5 s step, the flux uses the independently constructed response columns for the preceding reduced state and current increment. This is a Galerkin approximation of a fixed linear map. No test solution enters the basis. Setup averaged 0.248 s per particle, texture and wall combination at 32³ across 48 operators. M inference averaged 0.0125 s. W reuses the matching operator. See [timings](../results/Reduced_cost.csv).

## Matched predictions and inference

Use $T_B=L_{FB}-L_{RB}$, $T_O=L_{FO}-L_{RO}$, $W_R=L_{RO}-L_{RB}$ and $W_F=L_{FO}-L_{FB}$. Report interaction $I=T_O-T_B=W_F-W_R$ and attenuation $A=|T_B|-|T_O|$. A positive A means the texture effect shrank in magnitude. These can differ in sign. In the tables OR and OF denote the two wall contrasts. SD and span are bulk population standard deviation and P90−P10. All scalar histories and mesh alternatives are retained in [Effects](../results/primary/Effects.csv.gz).

The fixed multipliers are 0.9696430102077334 for L and 1.0183748970923594 for absolute flux RMS. Positive rescaling cannot alter an order or sign. For $p=I_{32}$ and $z=(L_{FB}+L_{RB})(f_{FO}-f_{RO})/2$ with $f$ the slot fraction of total escaping current, the separately issued interaction model is

$$
\widehat I=0.9696430102077334p-10.3135659260\,p/215.2511151588+0.2944069587\,z/51.3948789706.
$$

The [exact constants](../kit/locked_pair.json) came from a ridge fit on the twelve reviewed 24I Rb networks with unit penalty and no intercept. Previous leave-one-out scores were exploratory. The [issued table](../forecasts/issued_pair.csv) uses B and O at 900 s on Rb and M only. Interchanging R and F negates both features. No high-resolution input or refit was used. Predictions outside the training feature ranges remain in the score.

Compare 96³ to 128³ then 128³ to 160³, all with 5 s nominal steps and a separate 2.5 s solve on each lower grid. Each comparison uses actual overlap volumes. Require occupancy within $[-10^{-7},1+10^{-7}]$, mass and balance below 0.001, local residual below $10^{-6}$, concentration, vector, each component and hot-decile motion below 10%, both decile overlaps ≥0.5 and resolved components above the original absolute scale of 0.063104 µmol m⁻² s⁻¹. Failure, vector or component motion ≥9.5%, or decile overlap below 0.52 triggers the upper pair. One comparison grid covers all eight arms per clock and all three late clocks if any late trigger occurs. W uses its own Rb comparison. The accepted grid can therefore differ across networks.

For scalar y with upper, lower and lower half-step estimates, $a=|y_h-y_l|+|y_{1/2}-y_l|$. Propagate by absolute coefficient sums, including all four radii for A. Sign requires $|y_h|>a$. For baseline b and challenger p the gain is $G(y)=|b-y|-|p-y|$. Evaluate the lesser of $G(y_h-a)$ and $G(y_h+a)$ per observation. Average arms within each network for levels, then weight networks equally. A transfer pass at 900 s requires all six networks, lower MAE, five or six strict wins and positive mean worst gain separately on both histories. The new model must do this against direct physics and the fixed slope without new wrong resolved signs. Omit-one values omit a test network without refitting. Numerical envelopes are sensitivity checks, not sampling confidence intervals. No pooling of cohorts.

## Signed field score

Subtract on the original mesh first, $D=\mathbf J_{\rm alt}-\mathbf J_{\rm Rb}$ separately for B and O. Also score $D_O-D_B$. Intersect the 32³, lower and upper solids by products of 1D overlaps and integrate into common coarse cells. Use $w_k$ for their shared physical volumes and $\langle a,b\rangle_w=\sum w_k a_k\cdot b_k/\sum w_k$. A near-cell center lies within 0.25 µm of the slot box. The far-field score uses the complement. Projection masks differ.

$$
a_D=\|D_h-D_l\|_w+\|D_{1/2}-D_l\|_w+0.0063104,\quad
e=\|\widehat D-D_h\|_w,\quad
r=e/\|D_h\|_w,\quad
r_+=(e+a_D)/(\|D_h\|_w-a_D).
$$

The absolute term has units µmol m⁻² s⁻¹. Report absolute errors even for unresolved denominators. A qualified prediction needs admissible contributors, $\|D_h\|_w>a_D$ and $r_+<0.10$. Vector cosine uses the same inner product. Mean direction error uses only cells where both vector magnitudes exceed 0.063104. Component RMSE and signed biases retain specimen coordinates. The zero-memory comparator predicts zero everywhere.

On the identical support the exact squared error for a constant vector per coarse cell equals $e^2+V_{\rm within}$, where $V_{\rm within}$ is the weighted average of the vector variance inside each cell. Even perfect cell means retain relative native error $\sqrt{V_{\rm within}/(\|D_h\|_w^2+V_{\rm within})}$. This diagnostic is separate from the cell-average goal. For the full native solid compare the B and O RMS values with the sum of their own lower-restriction, time and absolute allowances. The best test-label scalar mapping $D_B$ to $D_O$ has residual ratio $\sqrt{1-\cos^2(D_B,D_O)}$. It is an optimistic bound only.
