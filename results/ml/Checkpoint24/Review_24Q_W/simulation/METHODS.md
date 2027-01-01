# Transport in a particle with a controlled reacting surface

The response is a **positive solid potential against a uniform reference** in a forward model. Charging extracts Li. The detector uses the rise relative to the pre-pulse level. The 4 V intercept is an assumed origin. A difference between F and R is a design contrast under common inputs. It cannot predict a full-cell charging curve without the other electrode, electrolyte, electrical losses and calibration.

## A matched experiment in the simulator

Use one solid with $-2\leq x\leq 2$ and $|y|^{2.4}+|z|^{2.4}\leq1.94^{2.4}$ in µm. Remove the part with $|x|<1.5$, $y>-0.25$, $|z|<0.125$. In every case the slot is a void. Blocking it disables charge transfer. The solid volume is 48.66523463 µm³. The total exterior area $A_o$ is 74.84315843 µm² after removing the mouth. The five slot faces have combined area $A_s=14.97810885$ µm².

[Grain generation](shape.py) uses nine seeded points from the interior of a 16³ lattice with independent uniform perturbations up to 0.09 µm. It assigns cut-cell centroids to the nearest site using the metric with x scaled by 0.45. The generator seeds are 24160000 + parent for sites and 24170000 + parent for the R axes. The slow axis in F has the smallest absolute site coordinate, while R draws a Cartesian axis per grain. Changing F to R fixes the underlying grains, the slot and every loading input. R can differ in both orientation counts and spatial allocation. These are synthetic assignments. See [grains.csv](grains.csv), [structure](../figures/01_structure.pdf) and [materials](../MATERIALS_AND_STRUCTURE.md).

| ID | Exterior | Slot | Area in µm² | Question |
|---|---|---|---:|---|
| B | Entire | Inert | 74.84316 | Blocked reference |
| O | Entire | Entire | 89.82127 | Area and access together |
| S | Same active fraction on each face | Entire | 74.84316 | Distributed exchange |
| P and N | Remove +x or −x cap | Entire | 74.84316 | Does the displaced exterior matter? |
| H and L | Remove +x or −x cap | Inert | 59.86505 | Matched exterior shams |
| Y | Same reduction as S | Inert | 59.86505 | Distributed sham |

S retains $1-A_s/A_o$ of every outside face. The [patch routine](location.py) gives each active subface its physical area and full local reaction law. Inert siblings have zero flux. Splitting changes parallel weights without changing the normal half distance or assigning a reduced exchange coefficient to the whole face. P and N remove entire exterior facets in descending signed x, then split all facets tied at the threshold by the same fraction. The last ring has constant area density along x. Its equivalent boundary is at ±1.809574727 µm to numerical precision across both placements on all three grids. The actual split flux uses the host centroid, which moves with the mesh. [caps.csv](caps.csv) records both. H, L and Y can be compared with **each other** at equal reduced area. Their comparisons against B change area.

## Conservation, interfaces and voltage

The isotropic fast scale is $D_0=4\times10^{-15}$ m² s⁻¹. With slow unit vector $\mathbf n_g$, bulk site concentration $C=63104$ mol m⁻³, and Li fraction $X$, the constitutive and storage equations are

$$
\mathbf D_g=D_0(\mathbf I-\tfrac78\mathbf n_g\mathbf n_g^\mathsf{T}),\qquad
\mathbf J=-C\mathbf D_g\nabla X,\qquad
C\partial_tX=-\nabla\cdot\mathbf J .
$$

The 24P operator is axis-aligned. It uses exact clipped volumes, planar areas and curved arc quadrature. Rotated mixed derivatives are treated separately in the [measured-section branch](../ebsd/). Normalize lengths by $L=4$ µm and time by $L^2/D_0=4000$ s. In these units the current density scale is $K_0=F_\mathrm{ar} C D_0/L$ in A m⁻². $F_\mathrm{ar}=96485.33212$ C mol⁻¹ is Faraday's constant, distinct from orientation assignment F.

Within a grain, adjacent cells exchange dimensionless integrated flux $f_{ij}=A_{ij}(X_i-X_j)/(r_i+r_j)$ where $r$ is normal half distance divided by relative normal diffusivity. For a boundary, node $b$ has no storage. On either side

$$
f_{ib}=\frac{A_{ib}(X_i-X_b)}{r_i+0.03},\qquad
\sum_i f_{ib}=\sum_{b'}k_{bb'}(X_b-X_{b'}).
$$

At an edge with incident sheet half conductances $h_b=0.006\,\ell/w_b$, elimination of the zero-storage edge node gives $k_{bb'}=h_b h_{b'}/\sum_j h_j$. The tangential width approximation uses the host width on clipped sheets. Finite normal resistance and lateral flow allow unequal incoming and outgoing **local** normal fluxes while conserving total Li. At a curved exterior the approximation uses the centroid-to-face normal projection and normal diffusivity. Facet geometry and grain voxelization remain sources of error.

At each active face the positive outward current density, shared electrode potential $V$ and surface state $X_f$ satisfy the coupled equations

$$
\begin{aligned}
X_f&=X_i-r_i j_f/K_0, & U(X_f)&=4\,\mathrm V+k(X_0-X_f),\\
i_0(X_f)&=2i_*\sqrt{X_f(1-X_f)},&
j_f&=2i_0(X_f)\sinh\!\left[\frac{F_\mathrm{ar}(V-U(X_f))}{2RT}\right],\\
\sum_{\text{wet}}A_f^{\rm SI}j_f&=I_{\rm layer}\,V_p/V_{\rm active}.&&
\end{aligned}
$$

Here $V_p$ is solid particle volume in m³. The baseline uses $i_*=1$ A m⁻², $k=1$ V per fraction, $T=298.15$ K, $R=8.31446261815324$ J mol⁻¹ K⁻¹, and $X_0=0.7949617296261753$. Active layer volume is $\pi(0.009)^2(74\times10^{-6})(0.77)(0.92)$ m³. The separate 73 µm challenge scales **only** this volume by 73/74. It changes the charge per active volume at fixed applied current. It is excluded from the benchmark. Any constitutive challenges in [coarse.csv.gz](coarse.csv.gz) use one parameter at a time, 0.5× and 2× for diffusion or slope, 0.1× and 10× for exchange.

Both histories transfer 0.1425 C to the layer and share the last 60 s. History A applies 1 mA for 90 s, 0.25 mA for 90 s and 0.5 mA for 60 s. B reverses the first two segments. Initial Li and the final mean

$$
\bar X(t)=X_0-\frac{\int_0^t I_{\rm layer}\,dt}{F_\mathrm{ar} C V_{\rm active}}
$$

are identical within each benchmark comparison. [solver.py](solver.py) advances deviations from this mean using backward Euler, a symmetric conductance matrix and a nonlinear inverse Butler–Volmer tangent updated to residual tolerance. Each conjugate gradient solve uses diagonal scaling. The microscopic state stays fixed at the 240 s switch. Re-solving for zero net current allows simultaneous local insertion and extraction. The complete event sequence is 90, 180, 240 loaded, instantaneous zero, then +2, +10, +30, +60 and +120 s. Recovery is the earlier potential minus the +120 s value.

## Qualification and error accounting

The [plan](../plan.json) precedes fresh evaluation. Exposed parents are D48, D240416, D240415 and D240417. The [catalog search](exposure.json) checked 1,102 local method, ledger and review entries through 24P plus 512 prior cases, site fingerprints and candidate seeds. D240418–421 had no catalog matches. They test different draws of this generator. They do not represent four battery specimens. No parent or history is removed for a small or unfavorable effect.

Require the [24P protocol](protocol.json) in every admitted arm. Gates include normalized local, sheet, jump, law, kinetic, inventory and integrated error below $10^{-6}$, global balance and rate below $10^{-3}$, bulk bounds within $10^{-7}$ and fixed-current error below $10^{-20}$ A. Require positive face areas, no reaction on inert faces, open surface fraction bounds, correct integrated extraction, equilibrium at the start, simultaneous opposite-signed exchange after interruption and zero net rest current within tolerance. Halved retry steps preserve every attempt in the rejection counters. [Independent elimination](independent.py) shares the geometry, forms a new incidence operator and eliminates the reference potential using a forward kinetic tangent. The two-compartment manufactured check and inert duplicate I, active face split X and completely blocked slot Z are additional controls. Agreement between codes sharing geometry cannot validate the physical inputs.

For each endpoint $v$ within one arm, let $v_{n,p,h}$ use grid $n$, placement $p$ (unshifted or shifted by half a base cell, with exact slot anchors), and step $h$ in seconds. Add

$$
a(v)=\max_p|v_{64,p,0.5}-v_{48,p,0.5}|+
\max_p|v_{48,p,0.5}-v_{48,p,0.25}|+
\max_{(n,h)}|v_{n,0,h}-v_{n,1,h}|+a_{\rm alg}.
$$

The last maximum spans the three grid/step combinations above. The algebraic term is the larger of repeated-solve discrepancy and 0.001 µV or 0.0001 mol m⁻³ per endpoint as appropriate. [assessment.py](assessment.py) checks stricter solves and paired repeats. Add allowances for both endpoints in a difference and both arms in a contrast. A sign requires the same sign at both 64 placements and both magnitudes above the allowance. Lower loaded potential at matched current is the criterion for a preferred assignment here. This says nothing about lifetime or full-cell capacity.

For mask $w$ calculate $\Delta_w=V_{F,w}-V_{R,w}$ and signed interaction $\Delta_w-\Delta_B$ in µV. Positive $S_w=|\Delta_B|-|\Delta_w|$ indicates shrinkage. For each parent and history use

$$
L_w=\min_p|\Delta_{B,p}|-\max_p|\Delta_{w,p}|-a_B-a_w,\qquad
H_w=\max_p|\Delta_{B,p}|-\min_p|\Delta_{w,p}|+a_B+a_w .
$$

Require $L_w>0$ for shrinkage, $H_w<0$ for growth, otherwise leave it unresolved. These conservative sensitivity envelopes deliberately include placement twice. They are neither confidence intervals nor rigorous continuum error bounds. Only complete six-setting arm families qualify. All 32³ runs remain diagnostic.

## From local fields to voltage

[budget.py](budget.py) adds a descriptive accounting after the plan. Define $\ell=C(\bar X-\langle X_f\rangle_A)$, $g(X)=2\sqrt{X(1-X)}$ and $\eta(X)=(2RT/F_\mathrm{ar})\operatorname{asinh}[\bar j/(2i_*g(X))]$, with $\bar j=I_p/A_{\rm wet}$. Against the uniform-state response, write

$$
V= U(\bar X)+\eta(\bar X)+k\ell/C+
[\eta(\langle X_f\rangle_A)-\eta(\bar X)]+\epsilon_{\rm het}.
$$

The remainder is defined by subtraction. The first two terms cancel under a location change at fixed area, current and inventory. [components.csv](components.csv) differences every term as treatment minus B, including F−R interactions. This is accounting under the assumed law, without a causal attribution of independent mechanisms.

In the two F examples [partition.csv](partition.csv) partitions the change in active-surface concentration into retained exterior and new slot terms. With $f=A_s/A_o$ the change is $(1-f)(c_{S,e}-c_{B,e})+f(c_{S,s}-c_{B,e})$. [faces.npz](faces.npz) stores only active density $j$ and surface concentration in A m⁻² and mol m⁻³ at the loaded endpoint. [surface.py](surface.py) rebuilds physical weights, rechecks the kinetic law and integrates each map. Current participation is $(\sum A j)^2/[(\sum A)(\sum A j^2)]$. A uniform current on the active set gives one.

[planes.npz](planes.npz) stores grain ID, cell concentration, two signed x-flux traces and face area for each y–z face, respectively dimensionless, mol m⁻³, mol m⁻² s⁻¹ and µm². Missing space is NaN. At a sheet the first trace enters from the −x side and the second leaves toward +x. A positive value points toward +x in both. The companion trace stores time in s, layer A, potential mV, particle A, slot A, lag in mol m⁻³ and positive A at 5 s intervals plus the switch and +2 s. Voltage samples are instantaneous. The line between sampled points is for orientation only. [planes.py](planes.py) validates count, area, arms, events and coordinates. These compact examples do not establish convergence of pointwise flux or reconstruct an entire vector field from one component.
