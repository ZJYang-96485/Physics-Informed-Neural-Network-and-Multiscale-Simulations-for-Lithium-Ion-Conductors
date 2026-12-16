# 24B | Physics, prediction and verification

The senior design outline links materials evidence, prediction, simulation and design feedback. Our forward target is the axial conductance of an oriented synthetic particle. The inverse problem concerns a fixed amount of cathode lithium removed with a matched bath drive. The cell target is a separate question. [Protocol](../Protocol.md) and [design supplement](../Design_protocol.md) specify splits and decision criteria.

## Geometry and ingredients

The generator samples a rounded prism in a cube of edge $L=4\,\mu\mathrm m$. The axis is laboratory $x$. With coordinates centered on the particle, retain cells with $|y|^{2.4}+|z|^{2.4}<(0.485L)^{2.4}$. Assign sites by the nearest of nine jittered seeds after scaling the axial distance by 0.45. The same seeds define all reconstructions. The 23Z V9430 template supplies only counts of the discrete slow-axis classes. Each parent uses an independently permuted assignment, with three $y$ and six $z$ slow grains before rotation. These are six synthetic draws within one generator family. Grain voxels disconnected by a cut share their assigned orientation. [Geometry ledger](../results/parents.csv) reports split labels, solid connectivity, realized widths, offsets, actual retained cell count and hashes.

The axial opening spans $|x|<0.375L$, $-w/2\le z<w/2$ and $y>0.485L-d$. The 24A bottom convention gives $d/L=0.485+1/16=0.5475$. Depth is 2.19 µm at full length. The full controls use $w=0,0.25,0.50\,\mu\mathrm m$. The 12 new shapes pair $w=0.25,0.375\,\mu\mathrm m$ with half or three-quarter depth and lattice rotations of 0°, 45° and 90° about the fixed laboratory $y$ axis. The aperture does not rotate. An odd cell count can shift a rasterized center by half a cell. Masks and liquid paths are rebuilt from coordinates on each mesh.

### Constitutive model

Let $C$ denote lithium concentration in mol m$^{-3}$, $\Delta C$ a common usable density window, $D_0$ a reference diffusivity in m² s$^{-1}$. Coefficients are test scenarios. The steady cap drop and the transient bath concentration are independent experiments.

$$
c=(C-C_{\min})/\Delta C,\quad \mathbf x^*=\mathbf x/L,\quad t^*=D_0t/L^2,\quad
\mathbf J^*=\frac{L\mathbf J}{D_0\Delta C}.
\tag{1}
$$

$$
R_g=R_y(\theta)R_{g,0},\quad R_y=
\begin{pmatrix}\cos\theta&0&\sin\theta\\0&1&0\\-\sin\theta&0&\cos\theta\end{pmatrix},
\quad K_g=R_g\,\mathrm{diag}(1,1,1/8)\,R_g^T.
\tag{2}
$$

$$
\partial_{t^*}c+\nabla^*\cdot\mathbf J^*=0,\qquad \mathbf J^*=-K_g\nabla^* c .
\tag{3}
$$

Each $R_g$ is a proper crystal-to-laboratory rotation. The designated slow direction is its third column. For a slow $z$ direction the 45° rotation gives $K_{xz}=-0.4375$. The mixed reference retains this term. This linear concentration-gradient model lacks thermodynamic factors, vacancy ordering, electronic limitations, fracture and electrolyte chemistry.

With physical interface resistance $R_n$ in s m$^{-1}$, integrated tangential transport $P$ in m³ s$^{-1}$ and outer exchange velocity $k_s$ in m s$^{-1}$, use

$$
\beta=R_nD_0/L,\qquad \tau=P/(D_0L),\qquad \mathrm{Bi}=k_s L/D_0.
\tag{4}
$$

At 4 µm the core uses $(0.06,0.003,1)$. Optional resistance cases use 0.02 and 0.18. Equal physical coefficients at a different $L$ require $\beta,\tau\propto L^{-1}$ and $\mathrm{Bi}\propto L$. The normal interface model has two half resistances meeting at a massless sheet. For grain-side wall concentration $w_i$, common sheet value $s$ and outward current density $j_i$,

$$
j_i=2(w_i-s)/\beta,\qquad
\mathbf J_\Gamma^*=-\tau\nabla_\Gamma^*s,\qquad
\nabla_\Gamma^*\cdot\mathbf J_\Gamma^*=\sum_i j_i .
\tag{5}
$$

An edge shared by $m$ sheet faces couples every incident pair with integrated conductance $2\tau/m$. This is the joined-sheet convention of 23Z and 24A. Values and junction rules are hypotheses. They do not come from fitted grain-boundary measurements. The 23V ordered-vacancy LiCoO₂ barrier of 0.66338 eV is chemistry specific. Bond-valence pathway screening informs connectivity only. Zero observed hops over 80 ps do not fix a rate. The earlier LiFePO₄ phase-field example conserves mean composition 0.46 and changes conductance by −41.39% or −67.06% under two different mobility laws. It does not supply compatible NMC811 motion. See [prior mechanism roles](../../24A/results/Mechanism_transfer.csv) and [historical trajectory](../../24A/results/phase_control.csv).

## Two distinct drives

With a unit cap concentration difference and all other surfaces insulated, a conserved section current combines bulk and sheet crossings. Use the bounding square for every design.

$$
G^*=\int_{A^*} J_x^*\,dA^*+\int_{\Gamma^*\cap A^*}\mathbf J_\Gamma^*\cdot\mathbf n_{\rm cut}\,dl^*,\qquad
\frac{D_{\rm axis}}{D_0}=G^* \frac{L\ell}{A_{\rm ref}},\quad \ell=L,\quad A_{\rm ref}=L^2.
\tag{6}
$$

In this convention $D_{\rm axis}/D_0=G^*$. The transient design instead starts at $c=1$ throughout the retained solid and uses exterior bath $b=0$. At a wall with exchange ratio $r_i$,

$$
\mathbf J^*\cdot\mathbf n=\mathrm{Bi}\,r_i(w_i-b_i),\qquad
r_{\rm outer}=1 .
\tag{7}
$$

Sealed slots lose material and have zero internal exchange. Full exchange uses $r_i=1$ over the internal wall. Weak exchange uses $1/4$. Mouth and deep masks grow through shared wall edges. The mouth prioritizes shallow faces. The deep strip follows a shortest wall path from the rim to maximal depth before widening. A breadth-first liquid check requires connection to exterior void. Rounding whole faces can shift the intended 25% fraction. Multiply local rates by $(0.25\,N_{\rm wall})/N_{\rm selected}$ for these two comparisons. Keep the original and matched integrals in the [mask audit](../results/mask_audit.csv). This is imposed access with no measured wet area.

### Finite electrolyte supply

Use the same dimensionless potential on wall and liquid. Let $A_l^*$ denote liquid cross section, $d^*$ depth, $N$ the number of stations, $\chi=D_l^{\rm eff}/D_0$ and $g_l=\chi A_l^*N/d^*$. Treat $D_l^{\rm eff}$ as a mobility-equivalent coefficient with a common reference density. It is not an independently measured salt diffusivity. A station $m$ has potential $u_m$, and a wall face $i$ connects with $H_i=\mathrm{Bi}\,r_i A_i^*$.

$$
\sum_{i\to m} H_i(w_i-u_m)=\sum_{j\sim m}g_{mj}(u_m-u_j),\qquad
g_{\rm mouth}=2g_l,\quad g_{\rm tip}=0 .
\tag{8}
$$

The tip has zero outward link, and the first half-length link sees the bath. Actual wall currents are kept individually. The equivalent station input is the conductance-weighted wall value. The implicit coupled system contains the liquid unknowns and has no liquid storage. Integrated particle loss uses the wall sum once. The mouth is an independent balance check. For the nominal narrow channel,

$$
A_l^*=0.75(0.0625),\qquad H_{\rm ref}=2(0.5475)(0.75+0.0625)+A_l^*,\qquad
\chi=H_{\rm ref}(0.5475)/A_l^*=10.93905 .
\tag{9}
$$

A constant-wall line of length $d^*$ satisfies $\chi A_l^* u''=H(u-w)/d^*$ and $\phi^2=H d^*/(\chi A_l^*)$. Solving the inlet Dirichlet and closed-tip Neumann conditions gives

$$
\frac{Q_{\rm mouth}}{H(w-b)}=\tanh(\phi)/\phi .
\tag{10}
$$

The [scalar tests](../results/line.csv) include the zero-H limit, weak exchange, high and low supply and complementary reversal. The [coupled tests](../results/supply.csv) use the actual raster. The same liquid coefficient applies at other widths and depths. The ratio $\phi^2$ changes. The line omits charge migration, electrolyte storage, local salt depletion and reaction overpotential.

## Inventory, energy scale and the 900 s question

Use $V_0$ for the unslotted volume, $V_d$ for retained solid and $q=V_d/V_0$. The capacity multiplier at equal material amount is $1/q$. At unchanged particle envelope and packing fraction this requires a thickness multiplier $1/q$. At fixed thickness it instead requires packing fraction $\varphi/q$, which is infeasible above unity. If envelope volume is $V_e$, moving from $N$ intact particles to $N/q$ slotted ones consumes $N V_e(1/q-1)$ extra external packing volume. The internally removed void adds $N V_0(1-q)/q$ of nominal liquid space before wetting. These volumes have different connectivity. Neither porosity nor current partition can be assumed constant.

$$
Q_d(t)=\frac{1}{V_0}\int_{\Omega_d}(1-c)\,dV
=q(1-\bar c_d),\qquad t_{a,d}^*=\inf\{t^*: Q_d(t^*)\ge a\}.
\tag{11}
$$

Unstarred volumes in the ratio have consistent units. In scaled coordinates $V_0^*Q_d$ must equal the integrated outer plus slot current. Interpolate linearly only between bracketing steps at $a=0.50,0.70,0.80$. The necessary fraction of that design's own capacity is $a/q$. A missed crossing stays censored. Spatial SD uses the retained-volume mean, with maximum over steps and a separate value at the matched inventory. A snapshot at $t^*=0.10$ answers a different question. Complementary insertion starts empty with a unit bath. For linear coefficients $c_{\rm in}=1-c_{\rm out}$ and fluxes have opposite signs. This checks direction without calibrating charge asymmetry.

$$
Q_d=I^* t^*/V_0^*,\qquad t^*_{80}=0.8V_0^*/I^*
\tag{12}
$$

Equation (12) holds only for constant total current before a cutoff. Current control (local) uses superposition to solve for the uniform bath level required at each step. A drive outside the unit range terminates that trajectory. The drop $\bar c-b$ is a potential proxy, not volts. A separate sensitivity changes **all** mobilities by $s=1+\eta(2Q_d/q-1)$ with $\eta=\pm0.6$. Then $dt^*_{\rm new}=dt^*/s$. The concentration paths are unchanged and the clock integral uses trapezoids. This does not represent a fitted local state-dependent law.

$$
D_{0,\rm req}=\frac{t_{80}^*L^2}{900\,{\rm s}},\quad
k_s=\frac{\mathrm{Bi}D_{0,\rm req}}{L},\quad R_n=\frac{\beta L}{D_{0,\rm req}},\quad
P=\tau D_{0,\rm req}L,\quad D_l^{\rm eff}=\chi D_{0,\rm req}.
\tag{13}
$$

These are jointly scaled requirements. The physical line conductance is $D_l^{\rm eff}A_l/d$ in m³ s$^{-1}$. The assumed concentration window, starting SOC, usable capacity, temperature, anode, electrolyte, voltage limits and protocol would all be needed for a validated cell claim. The team outline did not fix these operating details. A separate steady effective diffusivity cannot be substituted into (13).


## Discretization and independent checks

The production graph follows local conservation and interface transmissibilities as in [Eymard, Gallouët and Herbin](https://doi.org/10.1016/S1570-8659(00)07005-8). A second face formulation follows the hybrid and mimetic framework of [Droniou et al.](https://doi.org/10.1142/S0218202510004222). Specific sheet, aperture, channel and boundary rules are local model choices.

For dimensionless cell width $h=1/n$, use integrated face currents $q_{if}$, outward normals $\mathbf n_{if}$ and backward Euler. The local diagonal half-cell conductance is $2hK_{aa}$. The two half-cells combine in series across an ordinary wall. At a boundary sheet each side also sees $\beta/(2h^2)$. For a Robin face add the reciprocal wall conductance.

$$
\frac{h^3}{\Delta t^*}(c_i^{j+1}-c_i^j)+\sum_f q_{if}^{j+1}=0,\qquad
\mathbf J_i^*=\frac{\sum_f q_{if}\mathbf n_{if}}{2h^2}.
\tag{14}
$$

The CPU path uses a sparse factorization for repeated solves. The CUDA path independently enumerates positive-axis pairs and junction edges, scales by the matrix diagonal and uses double-precision conjugate gradients with residual checks. Reconstruct wall concentrations and independently sum local currents each step. The full-tensor path assigns a separate face unknown and uses the following local law. Let $B$ be the six by three matrix of outward normals, $S$ the stabilizing diagonal (largest eigenvalue times identity in a mixed grain and the diagonal tensor otherwise), $F$ the vector of trace potentials and $R$ diagonal half-interface resistance. Then

$$
H=h[BK B^T+|B|S |B|^T],\qquad
q=(H^{-1}+R)^{-1}(c_i\mathbf{1}-F).
\tag{15}
$$

Eliminating the centers gives a symmetric face system. The solver leaves inadmissible solutions visible. There is no clipping, startup-map recycling or replacement of an off-axis tensor with diagonal transport. The two independent implementations still share physical assumptions, geometry files and the face eligibility rule.

For the unit-cube control set $a=1/2$, $D_i\in(1,1,1/8)$ by axis, no grain interfaces, and outward Robin coefficient one. With initial unit concentration the exact solution is separable. Integrate each factor and its derivative over each cell before comparing. The one-dimensional modes are

$$
\lambda_m\tan\lambda_m=a/D_i,\quad
f_i(x,t)=\sum_{m=0}^{71}\frac{4\sin\lambda_m}{2\lambda_m+\sin(2\lambda_m)}
\cos\!\left(\lambda_m\frac{x-a}{a}\right)e^{-D_i\lambda_m^2 t/a^2},\quad
c=\prod_i f_i,\quad J_i=-D_i\partial_i c.
\tag{16}
$$

[Production results](../results/cube.csv) include signed component bias and absolute and relative errors at 0.01, 0.10 and the analytical 80% event. Reflection can cancel signed errors, so report the norm as well. The [two-layer slab](../results/slab.csv) has no sheet flow, a unit difference and expected conductance per unit area $1/(0.5+0.06+0.5/0.125)$.

Cell, trace, liquid and wall bounds are $[-10^{-7},1+10^{-7}]$. Scaled local and interface residuals must be below $10^{-6}$ and both step and cumulative inventory errors below $10^{-3}$. The calibrated domain is the actual retained solid. For two resolutions the exact overlapping volumes $V_{ij}$ restrict a fine variable $u$ to the shared part of each coarse cell.

$$
\bar u_i=\frac{\sum_j V_{ij}u_j}{\sum_j V_{ij}},\qquad
\epsilon_u=\left[\frac{\sum_i V_i\|u_i-\bar u_i\|^2}{\sum_i V_i\|\bar u_i\|^2}\right]^{1/2},\qquad V_i=\sum_jV_{ij}.
\tag{17}
$$

The code uses common integer subcells or tensor products of exact interval intersections. Missing material is excluded and overlap fractions are reported. Concentration and full-vector errors must each be below 10% for spatial and temporal comparisons, with a 5% steady conductance limit. Near-zero norms are ineligible. Hot and cold flux-magnitude deciles must each have volume-weighted intersection over union of at least 0.5. The magnitude shift on the fine hot decile must be below 10% for local use. Plot labels identify the retained-state fields. No velocity or species identity is inferred from the signs alone.

For each member $i$ let $\delta_i$ sum the absolute independent mesh and step changes, channel change where applicable, and the full event bracket. The physical mesh term includes domain and mask reconstruction. A comparison with a separate mask perturbation also needs that sensitivity. For a smaller time to be resolved require

$$
m=t^*_{\rm ref}-t^*_d>\delta_{\rm ref}+\delta_d,\qquad
\operatorname{sign}(m)\text{ identical at every tested level}.
\tag{18}
$$

Report the converse inequality for a slower design and withhold a ranking inside the band. Raw point estimates and numerical decisions occupy separate columns. No statistical coverage interpretation is attached to these variations.

## Learning and selection

The forward model predicts a numerical residual $e=y_{64}-y_{32}$. Targets are $G^*$, paired time difference to base intact, peak SD and SD at fixed inventory. Physical features include mean rotated tensor components, grain volumes, contact counts and orientations, boundary area, nominal opening and retained volume. For transient outputs add wet area, realized exchange area, depth, mean depth and supply ratio. The insulated cap model never uses exposure. A separate test [removes feature families](../results/paired_predictions.csv). Standardize after excluding the entire test parent, remove constant columns and center the residuals. With training design matrix $Z$, test vector $z$ and ridge penalty one,

$$
\hat y_{\rm R}=y_{32}+\bar e+z^T(Z^T Z+I)^{-1}Z^T(e-\bar e).
\tag{19}
$$

For the Gaussian process, set $r=\sqrt5\|z-z'\|/3$ and $\kappa=(1+r+r^2/3)e^{-r}$. Let $A=K+0.01I$, $\mathbf k=K(Z,z)$. The plug-in mean and variance for a new response are

$$
\hat y_{\rm GP}=y_{32}+\bar e+\mathbf k^TA^{-1}(e-\bar e),\qquad
s^2=\operatorname{var}(e)[1.01-\mathbf k^TA^{-1}\mathbf k].
\tag{20}
$$

See [Hoerl and Kennard](https://doi.org/10.1080/00401706.1970.10488634) and [Rasmussen and Williams, chapters 2 and 4](https://gaussianprocess.org/gpml/chapters/). No kernel search or Transformer was performed. For proposed acquisition indices $B$ and current pool covariance $\Sigma$, anticipated variance reduction is

$$
\Delta\Sigma=\Sigma_{:B}(\Sigma_{BB}+0.01I)^{-1}\Sigma_{B:}.
\tag{21}
$$

Following the variance-reduction principle in [Cohn, Ghahramani and Jordan](https://mlg.eng.cam.ac.uk/pub/pdf/CohGhaJor96b.pdf), weight the diagonal by proximity to a decision boundary and divide by the estimated cost. The [design lock](../Design_protocol.md) defines the exact allocation, envelopes and acquisition controls. This schedule never assigns a weighted utility to designs. Use only the selected additional development responses in each refit and score on the same unseen parents. Count each physical job once in the global ledger.

The impedance component uses the log of fitted resistance in ohms. Let $A_i$ be the reconstructed geometric area in µm², $x_i$ the six facet fractions. Learn $u_i=-\log_{10}(R_{ct,i} A_i)$ on the first six using (19) without the coarse term. Predict

$$
\widehat{\log_{10}R_{ct,i}}=-\hat u_i-\log_{10}A_i .
\tag{22}
$$

The area control sets $\hat u_i=\bar u$. The constant control uses mean training log resistance. The [experimental report](Experimental_evidence.md) gives source-specific area conventions, DOI links, sensitivity and exclusions. The electrode GITT and EIS contrasts remain separate from this single-crystal impedance test.
