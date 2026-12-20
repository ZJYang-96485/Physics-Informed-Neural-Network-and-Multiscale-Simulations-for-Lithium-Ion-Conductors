# Methods and physical interpretation | Checkpoint 24G

## Scope, custody and prediction boundary

The question on the team's original slide 11 is whether structure and operating data can support a quantitative transport prediction. This test holds material parameters fixed and changes grain network, orientation rule, contact and loading history. Every fresh label is computational. Files in [the source ledger](../results/Provenance.csv) carry physical units and uncertainty. Its historical test descriptions refer to the checkpoints where those checks were run. The 24G jobs are identified separately in the run ledger. No geometry search, cell fitting, optimization or physical charging occurred.

The development set is D01–08. D09–20 are previously disclosed controls. The seed and admission [protocol](../protocol/locked_plan.json) precedes fresh reference generation. [Issued predictions](../protocol/issued.json) bind the coefficients, split, inputs and solver scripts. Calibration uses 24 matched 32³/96³ particle summaries and 48 directional conductances. The 24F ground truth audit uses the eight Git objects at c6d238e9e673965a8b028e5a1d8188564b5eda97, the separate local run and the supplied recheck program. The equality check compares numerical tables including their keys. The D19F pilot also reproduces nine original field hashes. Earlier exploratory clocks and depths remain separate from the original middle-depth forecast.

Each of D21–26 has one new seed for nine grain centers and one for orientation. Random slow axes (R) and the cardinal axis least parallel to the center radius (F, radially favorable transport) share the same geometry. These are six synthetic parent networks. Each generates 18 matched D17-driven trajectories and ten middle-depth interventions. There are 108 + 60 trajectories, each observed three times. The labels early, equal and deadline denote 100, 144 and 900 s on the common clock. The 144 s event refers to nominal 0.400 Ah at 10 A. It does not enforce equal local lithiation. D26 ran last within the frozen suite. No refit followed any of these observations.

## What enters the equations

The 0.66338 eV Li₀.₇₅CoO₂ saddle is a particular path, not a bulk diffusivity. Zero persistent hops in 80 ps provides insufficient sampling for MD transport. The prior LFP phase-field mobility choices change conductance at fixed mean occupancy. Neither choice supplies a kinetic parameter for these static surrogate grains. The 23S measured section contributes indexed in-plane orientation information only. Historical Site5 extrusion used an indexed 16 × 16 patch with 50 nm spacing and synthetic thickness. The periodic full-tensor, extruded-section, cut-plane and cardinal-axis particle paths have different geometry and boundary conditions. No fresh experimental thickness, interface energy, kinetic coefficient or diffusivity was inferred.

The assumed solid law and flux sign are

$$
\partial_t c+\nabla\cdot\mathbf J=0,\quad
\mathbf J=-D_g\nabla c,\quad
D_g=D_0(I-\tfrac78 a_ga_g^\top),\quad a_g=R_ge_3 .
$$

Positive surface flux removes lithium. For the particle use $c_*=63\,104$ mol m⁻³, $L=4$ µm and $D_0=4\times10^{-15}$ m² s⁻¹. The units for $u=c/c_*$, time and flux are one, $L^2/D_0=4000$ s and $D_0c_*/L=63.104$ µmol m⁻² s⁻¹. The factor of eight is a scenario. Plane tests use separate dimensionless coordinates.

## Oblique transmission

The 24F hybrid finite-volume assembly in [poly.py](../scripts/poly.py) represents both cells and face traces. It uses physical centroids, areas, outward normals and volume. The reconstructed gradient and energy are

$$
g_K=V_K^{-1}\sum_f A_f n_f(u_f-u_K),\quad d_f=x_f-x_K,
$$
$$
2E_K = V_K g_K^\top D g_K+
\sum_f \frac{A_fn_f^\top Dn_f}{n_f\cdot d_f}(u_f-u_K-g_K\cdot d_f)^2 .
$$

Flux in the volume is $-Dg_K$. Integrated outward flux is $-\partial E_K/\partial u_f$. For perfect contact the traces coincide. A finite resistance adds $A_f(u_- -u_+)^2/(2R)$ to the energy. Only normal current must be continuous. The staircase assigns phase by center and uses grid faces. The cut treatment clips cells on the mathematical plane. The same analytical Dirichlet field is sampled on each exterior representation. The affine extrapolation from each staircase trace to the physical plane is a diagnostic. The staircase's internally balanced faces do not prove physical jump accuracy. Area is reported directly and never used to rescale flux.

Let $n$ be either $(2,-1,2)/3$ (A) or $(1,2,3)/\sqrt{14}$ (B). In the centered unit cube take $s=n\cdot x-0.037-\delta/N$, $\delta=0,1/2$. Set $D_\pm=I$ and $g=0$ for isotropic normal loading. For rotated media the slow axes are $(1,2,2)/3$ and $(2,-2,1)/3$ with $g=(.025,.030,-.010)$. Reversal negates both $q=.040$ and $g$. Use $R=0,.4$. Define

$$
b_i=-\frac{q+n^\top D_i g}{n^\top D_i n},\qquad
\phi_i=g\cdot x+b_i s+k_i s^2-\mathbf1_{i=+}Rq .
$$

The affine steady solution is $u_i=.5+\phi_i$ with $k_i=0$. The transient solution is $u_i=.5+e^{-2t}\phi_i$ with $k_-=.023$, $k_+=-.017$. Its prescribed source in $\partial_t u+\nabla\cdot J$ is $e^{-2t}(-2\phi_i-2k_i n^\top D_i n)$. At the plane the target jump is $Rq e^{-2t}$ and normal flux is $qe^{-2t}$. The transient uses positive loading, zero shift, both angles and both resistances, backward Euler to $t=.04$ in $N$ and $2N$ steps for $N=4,8,16$. Cell masses use physical volumes and faces have zero capacity. Source and analytic state are evaluated at subvolume centroids. Quadratic centroid quadrature contributes to transient error.

[Plane.csv](../results/Plane.csv) stores each side's vector error, concentration, trace and normal errors, the area-integrated crossing, positive exterior extraction, local balance, jump, bounds and elapsed time. Subvolume-weighted values are aggregated to voxels before aligned refinement comparisons in [Plane_moves.csv](../results/Plane_moves.csv). Half-cell offsets sample placement sensitivity at each resolution. Uniform magnitudes have undefined deciles. Within each constant phase of a steady rotated solution, ties leave the selected extreme voxels unstable even at machine precision. Preserve low overlaps as failures. A transient with meaningful spatial variation is the test of joint overlap and movement. The independent [sheet test](../results/Sheet.csv) checks an insulated cosine mode, constant null space and junction coupling. The inclined plane has no sheet. No qualification extends to curved boundaries, multi-grain cut junctions or the CUDA operator.

## Fixed particle graph and current reconciliation

The cross-section is $|y|^{2.4}+|z|^{2.4}<1.94^{2.4}$ in µm. Assign grains by nearest center with coordinate weights $(.45,1,1)$. The slot removes $|x|<1.5$, $y>-.25$, $-.125\le z<.125$ µm. Intact, blocked and exchanging arms are i, b and o. The blocked and exchanging masks have the same active solid. The cardinal-only graph uses $h=1/N$, same-grain edge weight $hD_{kk}$ and half-cell to interface weight $[1/(2hD_{kk})+.06/(2h^2)]^{-1}$ in scaled units. Incident boundary traces at a junction with $m$ faces are joined pairwise with $2(.003)/m$. The two coefficients are unmeasured. The external bath uses unit Robin strength on exchanging faces. Blocked slot faces carry no current. Storage plus outgoing currents sum to zero in each voxel under backward Euler. Opposite signed face components are averaged to form the cell vector.

D17 histories are prescribed from the inherited, supported 10 A simulated cell, with no new feedback. Let $r(t)=N(t)a_*/(Lc_*)$ from the chosen layer and $Q(t)=\int_0^t r(t')dt'$ be fractional solid loss. Trapezoidal integration precedes interpolation. A scalar bath response enforces total loss. For retained fraction $\eta=V_{\rm solid}/V_{\rm intact}$ the command is $\eta\,4000\,\Delta Q/\Delta t$. Native outward face densities $q_f$ satisfy

$$
\frac{\sum_f h^2 q_f}{4000\,V_{\rm solid}}=\frac{\Delta Q}{\Delta t},\qquad
I_p=96485.33212 L^2(63.104\times10^{-6})\sum_f h^2 q_f .
$$

Volumes here are box fractions and $L$ is in m. Slot current restricts the sum to slot faces. The full-cell 1 mA rule concerns cell current only. Particle net currents are much smaller and checked independently at every event. The [column checks](../results/Column_checks.csv) compare the whole imposed rate and inventory traces. The reserved history N1 transforms middle R-blocked $Q$ to $Q(.75+.25Q/Q_{900})$ at native knots. Its rate multiplier is $.75+.5Q/Q_{900}$. It is a prescribed alternative within the computed clock and filling limits. This does not establish empirical support for its instantaneous kinetics. The separate interruption experiment holds net exchange zero. Bath-mediated redistribution remains possible, so this control differs from fully insulating every surface.

The mixed wall/history effect equals the sum of either a wall effect and subsequent history change, or a history change and subsequent wall effect. For every scalar,

$$
Y_{Oo}-Y_{Bb}=(Y_{Ob}-Y_{Bb})+(Y_{Oo}-Y_{Ob})
=(Y_{Bo}-Y_{Bb})+(Y_{Oo}-Y_{Bo}) .
$$

The interaction is $Y_{Oo}-Y_{Bo}-Y_{Ob}+Y_{Bb}$. The same identity is checked componentwise on signed vectors. Each norm follows subtraction on a shared native mask. The slot-band statistic is $\sum_{d\le d_0}|\Delta J|^2/\sum_{\rm solid}|\Delta J|^2$ using distance from each solid center to the slot box. The observed domain is 0.125–0.50 µm. [Locations](../results/Locations.csv) includes physical volumes, slot throughput for the relevant opening, spatial moments and RMS. W uses matched clocks, S shifts sampling by half a y cell and A uses the smaller of the two native losses at each event to invert both clocks on each texture and parent. After the first D21F failures, we extended the loss-matched diagnostic across the remaining families and added a D21R shift to the original D21F shift. These are post-forecast sensitivity diagnostics on the same six families. No band replaces a failed 128³ field with an unpaired 160³ field.

## Reference rules and prediction scores

Both 96³/5 s versus 128³/5 s and 96³/5 s versus 96³/2.5 s must pass. For each initial failure repeat at 128³/160³ with a 128³ half-step. Require relative movement below 10% in concentration, vector, each resolved signed component and hot mean with hot and cold volume IoU ≥0.5. The vector floor is 0.0063104 µmol m⁻² s⁻¹. A resolved component exceeds ten floors. The diagnostics include best-case movements after two absolute allowances. No concession is made for failure. Inventory, flow and balance must be below 0.1%, local residual below $10^{-6}$ and normalized occupancy in $[-10^{-7},1+10^{-7}]$. [Certificates](../results/Certificates.csv) keeps every failed event. Earlier events repeated before a later failure retain their original admission. No fallback changes the primary split. Mesh or time perturbations are deterministic checks and have no sampling confidence level.

For directional conductance $G$ a unit drop is applied to extremal solid contacts on opposite sides, with remaining exterior surfaces insulated. Report nominal 96³ only when 64→96 and 96→128 both move by less than 5%. The 24F transverse diagnostic used exterior normal faces beyond 1.7 µm with the other transverse coordinate within ±0.5 µm, excluding slot walls. Its contact area defines a different experiment. The directional ridge uses training-standardized projection, mask, axis, alignment, 32³ conductance and retained fraction. The orientation-only predictor includes axis–projection interactions. $G$ has no dependence on the fitted flux multiplier.

Scalar responses are RMS magnitude $M=\sqrt{\langle J\cdot J\rangle}$, moments $\langle (x_k-\bar x_k)J_k/L\rangle$ and bulk minus surface concentration in mol m⁻³. For each use $s=Q$ times its dimensional unit and $x$ equal to the three orientational diagonal averages, open and blocked indicators, volume and normalized exchange area. Training-only standardization and unit ridge penalty give

$$
\widehat y_{\rm orient}=s(a+b^\top x),\quad
\widehat y_{\rm legacy}=y_{32}+s(d+e^\top x)+f y_{32},\quad
\widehat M_{\rm scale}=\frac{\sum M_{32}M_{96}}{\sum M_{32}^2}M_{32}.
$$

The legacy additive term grows with loss even at fixed instantaneous forcing. [Forecasts](../results/Forecasts.csv) separates this term, the coarse proportional term and the normalized feature. Positive common scaling preserves ordering and sign of every difference. No scalar learner predicts a voxel vector.

For each contrast subtract arm forecasts first. Exclude the comparison if any required arm fails. The two reporting sets are initial and qualified, the latter allowing recovery. Equal weight goes to each contributing parent after averaging its absolute errors. Worst parent, range after omitting one, missing fraction and direction counts remain visible. For arm $i$ use $\epsilon_i=|y_H-y_L|+|y_{L/2\mathrm{step}}-y_L|$. Require $|\Delta y|>\sum_i\epsilon_i$ for directional credit. Compare with the lowest equal-parent MAE among coarse, orientation and, for differences, zero. This demanding retrospective baseline is fixed for sensitivity perturbations. The advantage $|p_b-y|-|p_m-y|$ is monotone between the two predictions and constant outside. Evaluating both endpoints of $y\pm\sum_i\epsilon_i$ gives its full conservative range. Coherent lower-grid and half-step estimates appear separately. The strongest baseline, reserved history and both earlier clocks must support a correction for the same use. The small parent count precludes a population or experimental superiority claim.
