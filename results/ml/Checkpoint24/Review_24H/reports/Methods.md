# Physical model and numerical verification

## The estimand

One synthetic parent provides a fixed tessellation, a random orientation assignment R and an assignment F that places each slow axis as nearly perpendicular to its center radius as the three grid axes permit. Each parent has nine grains. D01–08 remain development data. D09–26 are previously observed. D27–32 use center seeds 24160000 + parent and orientation seeds 24170000 + parent. The issued record checks the six coarse pre-cut geometries for collisions with earlier archives. Replicated fields, directions, clocks and histories do not increase the six-parent denominator.

We compare a blocked slot B with an exchanging slot O on the same solid under the same prescribed local history. For any arm response $Y$ define

$$
T_B=Y_{FB}-Y_{RB},\quad T_O=Y_{FO}-Y_{RO},\quad I_Y=T_O-T_B.
$$

The registered outcome requires a resolved positive $I$ in all six new parents under both Rb and N2 at 900 s. That sign alone could also reflect a reversal. We separately inspect both texture effects and $|T_B|-|T_O|$. A positive signed interaction changes the magnitude in the expected direction when both texture effects are negative. We calculate each contrast within a parent before averaging. The historical six-parent interaction was exploratory. N1 is a supplementary sensitivity on the same parents.

## Synthetic particle

Lengths below are in µm. The box is $[-2,2]^3$ with $|y|^{2.4}+|z|^{2.4}<1.94^{2.4}$. The grains use nearest centers under coordinate weights $(0.45,1,1)$. Remove the region $|x|<1.5,\ y>-0.25,\ -0.125\le z<0.125$. The origin, slot, parent and solid mask are shared across wall states. A measured 2D orientation map cannot supply the unknown 3D tessellation.

$$
\partial_t c+\nabla\cdot\mathbf J=0,\qquad
\mathbf J=-D_g\nabla c,\qquad
D_g=D_0\left(I-\tfrac78\mathbf a_g\mathbf a_g^T\right),\quad \mathbf a_g=R_g\mathbf e_3 .
$$

The scale choices $D_0=4\times10^{-15}$ m² s⁻¹, $c_*=63104$ mol m⁻³ and $L=4$ µm imply $L^2/D_0=4000$ s and $D_0c_*/L=63.104$ µmol m⁻² s⁻¹. The production graph uses only diagonal tensors and dimensionless $h=1/n$. For $u=c/c_*$ a bulk edge has conductance $hD_{kk}/D_0$. A grain-side to sheet edge has conductance $[1/(2hD_{kk}/D_0)+0.06/(2h^2)]^{-1}$. Each of $m$ faces meeting along a sheet edge joins each other face with conductance $2(0.003)/m$. These are scenario coefficients.

$$
\frac{h^3(u_i^{k+1}-u_i^k)}{\Delta t/4000}
+\sum_j G_{ij}(u_i^{k+1}-u_j^{k+1})+\sum_{f\in i} Q_f=0.
$$

Positive boundary flow removes lithium. Write $g_f=2hD_{kk}/D_0$ for a half cell and $k_f=1$ on exchanging faces, zero on blocked walls. With scalar bath $u_b$ the dimensionless integrated flow and reconstructed trace obey

$$
Q_f=\frac{g_fk_f h^2}{g_f+k_fh^2}(u_i-u_b),\qquad u_{s,f}=u_i-Q_f/g_f.
$$

The inherited cell-face vector averages the opposite signed Cartesian flux densities. Voxel exports retain $u,J_x,J_y,J_z$ in scaled units on the ordered active mask. For the primary observation we retain equal exterior face areas in the discretization. The historical estimator averages all active faces with positive exchange. Since O activates slot faces, its measurement population changes. The independent double-precision trace reconstruction agrees with the active estimator to better than $10^{-6}$ mol m⁻³.

$$
L_{\mathrm{ext}}=c_*\left(\frac{1}{N_s}\sum_{i\in V_s} u_i-\frac{\sum_{f\in S_{\mathrm{ext}}} A_fu_{s,f}}{\sum_{f\in S_{\mathrm{ext}}} A_f}\right).
$$

Exterior counts and mask hashes must match across all four arms on each grid. The 900 s references have solid volumes 48.6875–48.6900 µm³, staircase exterior 86.41–86.82 µm² and internal walls 14.97–15.05 µm². Smooth side weighting uses the absolute component of the local unit normal along the voxel face normal. The two side components are proportional to $|y|^{1.4},|z|^{1.4}$ in magnitude. The adjusted exterior area is 74.86–74.87 µm². Axial end faces retain weight one. The projected observation changes the mean alone. The supplementary kinetic test multiplies $k_f$ on exterior side faces by that weight and resolves the prescribed history. Its score remains separate.

Bulk standard deviation uses equal voxel volumes. The second spread statistic is $P_{90}(c)-P_{10}(c)$. The magnitude statistic is $M=\sqrt{\langle\mathbf J\cdot\mathbf J\rangle}$. The three centered moments average $(x_k-\bar x_k)J_k/L$. For open minus blocked we subtract signed vectors before computing norms, then compare centers within 0.25 µm of the removed slot box to all other solid centers. The share is the band sum of squared differences divided by the whole-solid sum. It measures localization of redistribution, not the fraction of current entering through the slot.

## Prescribed local history

The middle layer of the supported D17 R-blocked 10 A calculation gives molar surface flux $N(t)$ and geometric multiplier $a_*$. Define the positive extraction rate $r(t)=N(t)a_*/(Lc_*)$. Integrate at native times by trapezoids before interpolating. At native knots the cumulative losses are

$$
q(t)=\int_0^t r(s)\,ds,\quad q_{N1}=q(0.75+0.25q/q_{900}),\quad q_{N2}=q(1.18-0.18q/q_{900}).
$$

N2 and N1 are synthetic front-loaded and back-loaded particle histories. Their instantaneous rates use the respective derivatives $1.18-0.36q/q_{900}$ and $0.75+0.5q/q_{900}$. The full-rate trace and starting occupancy match across the four arms. For solid fraction $V_s$ of the box, a shared bath within each solve satisfies

$$
\frac{\sum_f Q_f}{4000 V_s}=\frac{\Delta q}{\Delta t},\qquad I_p=96485.33212 L^2(63.104\times10^{-6})\sum_f Q_f
$$

with SI $L$ and $I_p$ in A. The command uses the retained volume relative to intact material. The trace audit divides this factor out before comparing all steps. Particle current differs from the cell current. The particle does not feed back into the cell. The 100, 144 and 900 s clocks are common across histories. At 144 s a 10 A cell would have delivered 0.4 Ah. Local loss at that time can differ across histories. A separate post-primary test inverts the N2 cumulative loss to reach Rb inventories at the first two clocks. The two clocks differ there, so instantaneous rates and exposure durations also differ.

## Mesh, sign and prediction checks

Reference runs compare 96³ and 128³ at 5 s plus 96³ at 2.5 s. A failure or margin (component or vector movement at least 9.5%, or overlap below 0.52) on any new arm escalates all four through the latest affected time to 128³ and 160³ with 128³ at 2.5 s. When needed the last step lands on the clock. T is the separate common-grid historical replay using 128→160 on D21 and 96→128 elsewhere. Those diagnostics retain incomplete quartets. W and Q denote initial and refined prospective comparisons. D, S and A in the D21 control table denote original graph, half-cell y registration and the altered exterior exchange law. They do not revise 24G.

The mesh comparison conservatively restricts the higher grid by voxel intersections on common solid volume. It reports coverage and discarded fractions. Require relative movements under 10% for concentration, vector, all resolved Cartesian components and hot-decile mean, both decile intersection-over-union scores at least 0.5, inventory and flow errors below 0.1%, residual below $10^{-6}$ and occupancy in $[-10^{-7},1+10^{-7}]$. A component must clear ten times the allocation of $10^{-4}$ in scaled units or the larger zero-control allocation. The minimum plausible relative change uses $\max(0,\Vert\Delta J\Vert-2a)/(\Vert J_{\rm ref}\Vert+a)$ for allocation $a$. Conventional movement governs. Missing components receive no credit. See [exact gates](../protocol/review_plan.json) and [all comparisons](../results/Gates.csv).

For scalar response $Y$ the radius for one arm is $a_i=|Y_{high}-Y_{low}|+|Y_{half}-Y_{low}|$. Sum the participating radii. A sign is unresolved if its interval touches zero. Coherent lower and half-step contrasts are retained separately. The bounds describe numerical sensitivity. They carry no population confidence level. We show unweighted averages over parent means, leave-one-parent-out calculations and the largest parent errors.

The 32³ prediction is a direct graph solve with a 5 s clock. The inherited scalar calibration $s=1.0183748970923594$ is used only for absolute RMS and differences of calibrated RMS values. The exploratory paired correction adds $(s-1)(M_B+M_O)/2$ to both levels of each texture and history. Subtraction cancels that increment exactly for a wall contrast and its interaction. Both solves are required. No model was fitted to the new parents.

## Contact and three-grain checks

The axial conductance is the response to a unit Dirichlet drop on the two end contacts. For each transverse axis select exterior faces with the corresponding outward normal beyond ±1.7 µm. Intersect the other transverse interval of each face with [−0.5,0.5] µm, exclude the slot, and scale half-cell conductance by the covered fraction. The rest is insulated. On these grids the strip lands exactly on face edges. Area is actual selected planar area and thus also its projection onto the contact plane. The intact areas are 4 µm² per side. On the slotted positive y side the opening reduces this to 3.25 µm². Both successive relative changes must be under 5%. A new patch defines a separate experiment.

For the three-grain verification, a plane with unit normal $m$ splits the cube, then a plane with normal $b$ splits its positive side. The negative side is A. The lower and upper positive pieces are B and C. A fictitious split inside A has a shared perfect trace. Use $m=e_x,b=e_y$ or $m=(2,-1,2)/3,b=(1,2,0)/\sqrt5$ and two independent offsets. With $\ell=m\times b$, define $g=m+0.5b+0.4\ell$. The slow axes are normalized $m+2b-\ell$, $g\times\ell$ and $g\times(m+\ell)$. Set $g_B=g_C=g$ and
$$
g_A=g+m(1-m^T D_Ag)/(m^T D_A m),\quad
u_i=0.5-a(t)[g_i\cdot(x-x_0)+d_i].
$$

Here $D_i$ is scaled by $D_0$, $x_0$ lies on the junction and $d=(0,R,1.5R)$ with $R=0$ or 0.4. Positive normals are A to B/C and B to C. Exact normal currents are $a,a,0.5a$. Resistances are $R,1.5R,R$. Dirichlet traces use this exact field. Equilibrium and reversal use $a=0,\pm0.04$. The transient uses $a=0.04e^{-t}$ and the manufactured source $\partial_tu$ through 0.04 dimensionless time. The cut solver assembles a symmetric volume energy from the face-normal gradient plus an affine-exact stabilization. Each face flow comes from the local energy derivative. See [geometry lock](../protocol/junction.json), [operator](../scripts/poly.py) and [two-plane test](../scripts/planes.py).

For the shared cardinal T, the cube splits at zero. Slow axes are x, y, z in A, B, C. The opposing x faces are held at 0.7 and 0.3, reversed, or both 0.5. Remaining edges and faces are insulated. With no sheet storage the two bulk-to-sheet currents satisfy $Q_-+Q_+=\int_f \nabla_s\cdot(-\tau\nabla_s u_s)\,dA$. The fluxes leaving each junction edge sum to zero. Each side has resistance 0.03. Zero sheet and $\tau=0.003$ cases use the production graph builder and independent hybrid assembly with explicit sheet-edge values. The implicit step from 0.5 uses dimensionless 0.03. The check uses the production topology on CPU. It does not exercise a rotated production particle. Exact extrusion symmetry provides the later two-dimensional mesh study. Tied or absent deciles and below-floor components cannot support full field qualification.

## Parameter origins and reproducibility

[Provenance](../results/Provenance.csv) records the inherited meanings, equations and parameter sources. The 0.66338 eV Li₀.₇₅CoO₂ saddle belongs to one vacancy path. Zero persistent hops in the 80 ps MD control leave diffusivity unresolved. LFP mobility examples show model sensitivity. The 23S Site5 NMC811 patch is measured in 2D with 50 nm spacing, with artificial thickness in earlier extrusion tests. None provides the grain-boundary resistance, thickness, exchange coefficient or 3D kinetics used in these synthetic runs. Historical solver hashes are in the [plan](../protocol/review_plan.json). The [issued hashes](../protocol/issued.json) identify the original solver and forecast inputs.
