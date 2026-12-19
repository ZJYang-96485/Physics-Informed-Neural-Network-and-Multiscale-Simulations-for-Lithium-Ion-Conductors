# From grain orientation to signed flux and prediction

## What crosses each scale

[Provenance.csv](../results/Provenance.csv) gives units, uncertainty and model role. The historical Li₀.₇₅CoO₂ barrier of 0.66338 eV is a path-specific saddle difference. Zero persistent jumps in 80 ps do not resolve a diffusivity. The 23V LFP phase-field pair at steps 0 and 8 preserves mean occupancy 0.46 on a 24³ grid. Replaying the original transport probe with fast direction y reproduced all four conductances and flux arrays. The two laws $0.1+0.9(1-c)$ and $0.1+3.6c(1-c)$ give different conductance losses. None of these absolute parameters is assigned to the Ni-rich particle. Phase.csv contains their separate checks.

The model uses positive outward flux for lithium extraction. Let $u=c/c_*$, $c_*=63{,}104$ mol m⁻³, $L=4$ µm, $D_0=4\times10^{-15}$ m² s⁻¹. The graph's time scale is $t_D=L^2/D_0=4{,}000$ s and its flux unit is $D_0c_*/L=63.104$ µmol m⁻² s⁻¹. Its dimensionless unit box has cell width $h=1/N$. The tensor tests are separately nondimensionalized.

$$
\partial_t c+\nabla\cdot J=0,\qquad J=-D_g\nabla c,\qquad
D_g/D_0=R_g\,{\rm diag}(1,1,1/8)\,R_g^\top
=I-\tfrac78 a_ga_g^\top,\quad a_g=R_ge_3.
$$

Anisotropy is an explicit scenario. The 23S Site5 native Euler channels and processed grain rotations give the 16 × 16 indexed crop at rows 102–117 and columns 286–301. Intrinsic ZXZ in radians maps the crystal c axis onto the third column. Its explicit form is $(\sin\phi_1\sin\Phi,-\cos\phi_1\sin\Phi,\cos\Phi)$. Tests check the measured channels against this formula, proper grain determinants and invariance of $aa^\top$ under a 120° rotation about c and a 180° basal flip. The crop uses processed grain representatives 26712 and 30428. The 50 nm pixel pitch fixes 0.8 µm in plane. Thicknesses from 0.05 to 0.40 µm are synthetic.

## Hybrid finite volume for continuous rotations

The single local matrix in scripts/tensor.py is used in the periodic calculation, polyhedral solve and indexed section. For cell volume $V$, face areas $A_f$, outward normals $n_f$, centroid $x_K$, face centroids $x_f$ and face traces $u_f$, define

$$
g_K=V^{-1}\sum_f A_f n_f(u_f-u_K),\quad
r_f=u_f-u_K-g_K\cdot(x_f-x_K),\quad h_f=n_f\cdot(x_f-x_K),
$$
$$
2\mathcal E_K=Vg_K^\top Dg_K+
\sum_f {A_f(n_f^\top Dn_f)\over h_f}r_f^2 .
$$

In normalized coordinates $D=D_g/D_0$. The cell vector is $-Dg_K$ and the outward integrated face flux is $-\partial\mathcal E_K/\partial u_f$. Shared traces conserve normal flux. Finite resistance uses separate traces linked by $A_f(u_- -u_+)^2/(2R_n)$. The assembled stiffness is symmetric. Exact exterior Dirichlet values close the interface test. Static condensation of periodic face amplitudes uses this same energy. For time evolution the cell mass is volume, faces have zero capacity and backward Euler advances the system. The periodic transient test compares to analytic decay $\exp(-t k^\top Dk)$ with $\Delta t\propto h^2$. Its order describes joint refinement. The zero-gradient and layered checks use a constant 0.55 and an imposed unit drop with $G=[0.5/1+0.06+0.5/0.125]^{-1}$, respectively.

For the tilted test let $n=(2,-1,2)/3$, $s=n\cdot x-0.037$, $g=(0.025,0.030,-0.010)$, $q=0.04$, $a_-=(1,2,2)/3$ and $a_+=(2,-2,1)/3$. Solution and jump are

$$
b_\pm=-{q+n^\top D_\pm g\over n^\top D_\pm n},\quad
u_\pm=0.5+g\cdot x+b_\pm s-\mathbf 1_{s>0}R_nq,\quad
u_--u_+=R_nq .
$$

At the trace use the specified side. Clipping the cube gives two convex subvolumes with their own centroid averages. Each cell average is their volume-weighted sum. An independent truncated-power integral over the cube checks fractions and means. Separate side fluxes, outgoing positive exterior flux, net balance, continuity and absolute jump residual are in Interface and Exact_volume. The rigidly rotated geometry and loading, and the displaced plane, retain their own truth. This is linear exactness with piecewise constant coefficients. It gives no error bound for curved, noisy boundaries or phase-dependent mobilities.

The staircase test uses center labels and the same contact resistance on each exposed grid face. It retains the original failure and extends to 32³ with diagonal-preconditioned conjugate gradients, checking agreement at 12³. Staircase.csv independently clips exterior squares for the true extraction and counts the apparent interface area. Grid alignment and the added interface area are plausible contributors to the finite-resistance bias. No correction factor was fitted. There is no tangential sheet in these tests.

The measured-section steady drop is 0.1 along x with insulating sides. Its transient starts at 0.8 with +0.04 extraction on the positive x face until normalized time 0.1. Compare 16 × 16 × 2 and 32 × 32 × 4, and 0.005 versus 0.0025 at the lower resolution. Patch_resolved applies the component floor. Use absolute movement where unresolved. A raw relative value in Section_motion with a near-zero denominator is diagnostically unstable.

## Fixed 3D particle controls

The separate CUDA graph inherits the cardinal-axis geometry from 24D and 24E. It rejects mixed tensors. In a 4 µm box the cross section satisfies $|y|^{2.4}+|z|^{2.4}<1.94^{2.4}$ in µm. Nine nearest centers use coordinate weights $(0.45,1,1)$. R assigns random cardinal slow axes. F picks the slow axis least aligned with the radius at each fixed center. All forms share a seed and orientation within the comparison. The slot lies inside $|x|<1.5$, $y>-0.25$, $-0.125\le z<0.125$ µm. Forms i, b and o denote intact, blocked and wetted. Only o minus b isolates wall activation.

In normalized coordinates, same-grain conductances are $hD_{kk}$. A half-cell connection to a massless boundary trace has conductance $[1/(2hD_{kk})+\beta/(2h^2)]^{-1}$ with $\beta=0.06$. Each common edge joins incident traces pairwise with $2\tau/m$ for $m$ incident faces, $\tau=0.003$. The isolated check in Sheet.csv reuses the graph constructor. A cosine mode on an insulated unit plane has exact source $\tau\pi^2\cos(\pi y)$. Discrete symmetry, constant null space, energy, plane convergence and the three-link T junction are checked separately. This is numerical verification of the assumed sheet. Its strength is unmeasured.

The implicit graph solves storage plus all outgoing edge currents equal to zero. A common bath controls the external Robin exchange with unit dimensionless strength on wetted facets and zero exchange on the blocked slot. A second linear response enforces prescribed total extraction at each step. Each returned state must stay bounded without clipping. Opposite face estimates are averaged with their signs to reconstruct the volume vector. The native face sum determines throughput. Physical current per particle is $F L^2(D_0c_*/L)\sum_f q_fh^2$ using SI units and $F=96485.33212$ C mol⁻¹.

For retained solid fraction $q_s$, compensating the count by $1/q_s$ maintains the active inventory. The baseline assumes 0.335 electrolyte porosity and no extra packing penalty. The potential volume consumed by extra outer envelopes is $0.665(1/q_s-1)$. The open cut is treated as connected and exchanging, the blocked cut has zero exchange. These are scenario assumptions. No measured pore connectivity, electrode tortuosity or local reaction field is inferred.

### Coupled particle response and current replay

The reference uses the 24C Integrated positive-particle response in the 24D/24E porous-electrode model. At each electrode location a nonnegative exponential expansion fits $q_s(\bar u-u_{\rm surf})/r$ for constant extraction $r$ on normalized poles 0.0004, 0.002, 0.006, 0.018, 0.05, 0.14 and 0.4. Coefficients $w_k$ enter the coupled equations

$$
\dot z_k={w_kt_D(-\dot{\bar c})-z_k\over\tau_k t_D},
\quad c_{\rm surf}=\bar c-\sum_k z_k,\quad z_k(0)=0 .
$$

The 4.2 V controller, Fickian negative particle, lumped thermal model and electrolyte laws act in the coupled solve. The [electrolyte source](https://doi.org/10.1149/2.0571912jes) and the 24D fits apply conditionally. Check every returned salt node over 0.35–3 M and every returned temperature over 0–50 °C, censoring at the first exit. Rechecked uses the full stored arrays and compares current integration, drift, both electrode residuals and the 0.80 crossing. Matched_clocks linearly interpolates native samples across each requested endpoint. SOC there is a fraction. Potential_windows uses the last returned sample on or before each endpoint. It is a window diagnostic only.

The modeled negative surface potential difference is the PyBaMM negative solid potential minus local electrolyte potential at the same node. A common potential gauge cancels. Both phases include internal potential gradients. No extra terminal iR correction, film-drop subtraction or explicit plating current is applied. The minimum is taken over returned negative-electrode nodes at each time. A separate profile replay verifies pointwise equality and the archived minimum. Negative_profiles and the 12 profile NPZs cover 900 s, 80% and the complete rest. This observable cannot establish lithium deposition or safety.

For the reconstructed graph, $N=j/F$ is the prescribed outward molar flux from the reference cathode. The cumulative normalized loss is the time integral of $N a_*/(Lc_*)$, with $a_*$ the normalized exchanging area divided by normalized volume. Differences at event-aligned time knots supply the step-averaged current. The vector reconstruction does not feed back into the cell. D19 and D20 receive D17 currents matched by form, texture and depth. Their switch labels belong to the forcing controller. The three depth nodes run from separator to collector. The 0.4 Ah event occurs at 144 s. Pre-CV is 5 s before the earliest switch within each matched texture triplet. Each own-switch snapshot has its own time and charge. Never difference unequal switch times as if synchronous.

### Acceptance and spatial statistics

For each field compare coarse values $v_i$ against exact common-solid overlap averages $r_i$ of fine values. With weights $w_i$ equal to intersecting volume, use $e=\sqrt{\sum_i w_i\|v_i-r_i\|^2/\sum_i w_i\|r_i\|^2}$. Excluded volume fractions on both grids, signed bias, sign flips where both magnitudes exceed the floor, resolution, weighted angular percentiles and decile overlap accompany the error. The absolute tolerance is $10^{-4}$ in normalized units and resolution requires RMS above $10^{-3}$, or 0.063104 µmol m⁻² s⁻¹ for flux. A small unresolved component receives no pass.

Each mesh and step pair requires movement below 10% in concentration, vector, each signed component and mean magnitude on the fine hot decile. Hot and cold overlap must each reach 0.5 by volume-weighted intersection over union. Track inventory and imposed flow residuals below 0.1%, local residuals below $10^{-6}$, current discrepancy at most 1 mA and conductance movement below 5% for the direction tested. Conductance across transverse extremal contacts is excluded separately. Every original result is retained. The later 128→160 comparison and 128-grid half-step are separate follow-up evidence. Localization masks distinguish slot, other exterior, junction, boundary and interior in that order. Broader overlapping masks are reported separately.

$$
W={\sum_{\rm slot} A_f J_{n,f}\over\sum_{\rm wet}A_fJ_{n,f}},
\qquad B_\delta={\int_{d\le\delta}|J_o-J_b|^2\,dV\over\int_{\rm common}|J_o-J_b|^2\,dV}.
$$

Here $d$ is the Euclidean distance to the physical slot box. The second statistic is unresolved below an RMS difference of 0.0063104 µmol m⁻² s⁻¹. It is a concentration of squared spatial change, distinct from a share of wall current. Compare native, legacy stride-four sampling and rounded display data. For the 100-to-900 s decline, sum absolute changes at both endpoints from the mesh, half-grid y placement and independent half-step. This is a tested perturbation envelope, with no statistical confidence level.

## Optical comparison

The archived Xu 2D footprint is fixed before projection. The main state-dependent law uses the Figure 3B tracer series in µm² s⁻¹, the inherited factor 3.5 undoing the paper's scaling, and the approximate GITT slope from supplementary Figure S1A. With fractional occupancy $x$, define $D_{\rm chem}=xFD_{\rm hop}\max(0.005,dU/d(1-x))/(RT)$ at 298.15 K. GITT_readout preserves the digitized anchors. The planar operator acts on the primitive $\int^x D_{\rm chem}(s)\,ds$ and imposes a conserved boundary sink. Start at 0.95. The uniform and constant controls have the same total loss.

Project $(0.95-x)/0.95$ through a mask-normalized Gaussian blur with 0.10 µm standard deviation. Read the centered line at 0.0352 µm pitch along the centroid row. Missing in-plane endpoints use the nearest available value. Edge samples lie in the outer fifths, center samples in the middle fifth. Test raw RMSE and RMSE after dividing each four-time series by its maximum absolute magnitude. First sampled half-times use half the series peak. Optical_scores separates shifts, blur, projection, footprint, calibration and current sensitivities. Positions and times on a single particle are repeated samples. [The orientation and charge-distribution study](https://doi.org/10.1038/s41467-019-13884-x) provides a qualitative redox comparison. Even exact concentration evolution fixes only divergence for known sources. A divergence-free field tangent to the boundary can leave that observation unchanged.

## Prediction under prescribed forcing

The conductance learner uses training-only standardization and ridge penalty 1. Orientation predictors use volume-weighted tensor projection, mask and direction features. The residual model adds alignment, retained volume and 32³ conductance. The spatial regressions predict RMS magnitude, three signed moments $\langle (x_k-\bar x_k)J_k/L\rangle$ and bulk–surface lag. Each response is normalized by the imposed cumulative mean loss. Features are the three diagonal tensor averages, open and blocked indicators, volume and normalized area. The residual learner adds the corresponding scalar coarse response and regresses fine minus coarse. The training targets are from 96³. Held spatial references are from 128³ after the joint check. All forecasts are scalar and conditional on available forcing.

For texture and wetting, form F minus R and o minus b for predictions and references separately before scoring. Keep both members qualified. Report the mean within parent followed by an equal-parent mean and range, with failures in the denominator. ML_by_parent and ML_summary report every target. Forward_tests marks a reference sign resolved beyond the larger single perturbation. Stability uses a more conservative sum of absolute mesh and step movements, or both mesh movements for steady G, and evaluates the difference of absolute errors at both ends of this interval. The difference is monotone between the two forecasts. These bounds describe the tested numerical sensitivity only. No population confidence interval follows from two parents.

In normalized units an additive ridge residual becomes $s A(b+x^\top w)+w_c J_{32}$ after undoing normalization, where $A$ is cumulative loss and $s$ the flux scale. The first term can grow long after the physical flux starts to level off. Drift.csv tests this explanation. The post-score check fits $\sum J_{32}J_{96}/\sum J_{32}^2$ through the origin using D01–08 only. It was motivated by a viewed failure. It remains exploratory for every time and parent. No forecasting claim uses it as a replacement baseline.
