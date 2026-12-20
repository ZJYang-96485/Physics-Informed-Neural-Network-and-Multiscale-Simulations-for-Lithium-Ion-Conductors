# Predicting a lithium concentration gap on unseen grain networks

## Design and exposure

The unit of transfer is a nine-grain network. D01–32 were seen. We reproduced the public [24H evidence at the frozen commit](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/f7c88b9859bd95f56b6e86cc647b77e5c95eaee8/results/ml/Checkpoint24/Review_24H) from a byte-preserving Git archive. Its checker verified 188 files. It recovered 107/144 initial and 144/144 refined primary states, a separate 72/72 on N1, and mean signed interactions of +185.30 and +165.98 mol m⁻³ on Rb and N2. Coarse interaction MAE was 19.83 and 17.04 respectively. The [replay log](../results/24H_check_review.txt) and [eight reconstructed tables](../results/audit/) preserve those historical estimands. The baseline remains unchanged.

The roster uses D33–38 for the primary test and D39–44 for a second test. Orientation assignments R and F, walls B and O, and histories Rb and M give eight trajectories per network. The six primary networks also have four P trajectories each. We checked earlier seeds, exact pre-cut and cut label arrays, and orientation assignments in [Lineage](../results/Lineage.csv). The reconstruction matched 60 archived arrays covering all 32 earlier networks and the geometry descriptors on all 216 historical rows. The outer particle is deliberately the same. No replacements were needed. Center seeds are 24160000 plus network number and random axis seeds are 24170000 plus network number.

[The plan](../protocol/plan.json), [issue record](../protocol/issued.json), [separate log](../logs/ISSUE.txt) and [issued numbers](../locked/issued.csv) precede every new fine solve. Wall P has its own [issued table](../results/Weak_issued.csv). The public review includes the issued forecasts and scoring scripts. The public receipts retain original hashes and replace local paths with relative identifiers. No new-network outcomes entered parameter estimation.

## Particle and transport law

Distances here are in µm. Inside a 4 µm box centered at zero, retain $|y|^{2.4}+|z|^{2.4}<1.94^{2.4}$. Remove $|x|<1.5,\ y>-0.25,\ -0.125\le z<0.125$. Tessellate at the nearest of nine seeded centers using coordinate weights $(0.45,1,1)$. The map from coordinates to grains is identical across R and F. The cardinal slow axis $\mathbf a_g$ is randomly assigned in R. In F choose the cardinal direction of smallest absolute dot product with the grain-center radius. This preference does not enforce tangency to individual faces.

$$
\partial_t c + \nabla\cdot\mathbf J=0,\qquad
\mathbf J=-D_g\nabla c,\qquad
D_g=D_0\left(\mathbf I-\tfrac78\mathbf a_g\mathbf a_g^T\right).
$$

The inherited scales $D_0=4\times10^{-15}$ m² s⁻¹, $c_*=63104$ mol m⁻³ and $\ell=4$ µm give $t_*=\ell^2/D_0=4000$ s and $J_*=D_0c_*/\ell=63.104$ µmol m⁻² s⁻¹. These are scenario inputs. All production tensors are diagonal. With $u=c/c_*$, grid spacing $h=1/n$ and $d_k=D_{kk}/D_0$, the implicit bulk equation is

$$
h^3\frac{u_i^{m+1}-u_i^m}{\Delta t/t_*}
+\sum_j G_{ij}(u_i^{m+1}-u_j^{m+1})+\sum_{f\in i} Q_f^{m+1}=0.
$$

Within a grain $G=hd_k$. Each side couples to the common grain-boundary sheet through $[1/(2hd_k)+0.06/(2h^2)]^{-1}$. At a shared edge each pair of its $m$ incident sheet faces has conductance $2(0.003)/m$. Sheet nodes have zero storage. Opposite-face flux densities are averaged with consistent Cartesian signs.

At a surface put $g_f=2hd_k$. Exterior reaction strength is one. The slot strength $\eta$ is 0 for B, 1 for O and 0.25 for P. B and O share the same void. P uses every O wall face. It represents a reduced reaction coefficient.

$$
Q_f=\frac{g_f\eta_f h^2}{g_f+\eta_f h^2}(u_i-u_b),\qquad
u_{s,f}=u_i-Q_f/g_f,\qquad
\sum_f Q_f=\frac{V_s\Delta q}{\Delta t/t_*}.
$$

A single bath variable enforces extraction in the solid of nondimensional volume $V_s$. The face coefficient is checked in the constructed operator. [All grids](../results/All_grids.csv.gz) report actual areas in µm², volume in µm³, nine fractions and identifiers, including both the solid and exterior-face hashes. The inherited relative-current normalization uses the pre-cut volume and retained fraction. Independent trace integration checks the resulting solid loss.

## Earlier loading and observation

The D17R blocked 10 A reference supplies the native middle-depth flux $N$. We integrate $N a_*/(\ell c_*)$ on its native clock, using the archived kernel factor $a_*$. The initial occupancy is 0.7949617296261753. Interpolate cumulative loss to the solver schedule with exact knots at 100, 144, 800, 850 and 900 s. The 5 s schedule includes 140→144→145 and the half-step schedule includes 142.5→144→145. Use cumulative differences, including the shortened steps. See [Drive](../results/Drive.csv).

For $x=q_{\rm Rb}(t)/q_{\rm Rb}(800)$ through the join,

$$
q_{\rm M}=q_{\rm Rb}(800)[x+0.8x^2(1-x)^2],\qquad
\frac{dq_{\rm M}}{dq_{\rm Rb}}=1+1.6x(1-x)(1-2x).
$$

Copy Rb from 800 s. The cumulative signals agree there and all following interval commands are identical. The incoming step to 800 s differs. These are prescribed particle histories, independent of feedback from a cell. On D27 and D28, mirror $2q_{\rm Rb}-q_{\rm M}$ and exact repeats verified linearity before any contrast interpretation. The largest scaled component residual was $4.47\times10^{-8}$ against $10^{-5}$. Repeats gave zero.

The primary scalar in mol m⁻³ is

$$
L=c_*\left(\frac{\sum_i V_i u_i}{\sum_i V_i}
-\frac{\sum_{f\in\mathrm{external}} A_f u_{s,f}}{\sum_{f\in\mathrm{external}} A_f}\right).
$$

The exterior excludes all slot faces, even active ones. We also store the active trace, a projected exterior diagnostic, bulk SD, P90−P10, moments and flux RMS. Mixing exterior and active traces would change the observable when a wall is turned on.

## Frozen forecasts and transfer decision

At $32^3$ and 5 s define $v_k=1-\tfrac78\sum_g \phi_g 1[a_g=k]$, where $\phi_g$ is the solid grain fraction. The sum is 2.125. The three gap forecasts are $L_{32}$, $0.9696430102077334L_{32}$ and $L_{32}(w_0+\mathbf w^T\mathbf z)$. Standardize open status, $v_0-v_2$ and $v_1-v_2$ using the [24H constants](../kit/tables/frozen.json). Across the 12 network-assignment pairs per cohort, 3 primary and 8 repeat pairs extrapolate at least one of those two continuous ranges. No clipping was applied. Only the separate absolute RMS flux forecast uses 1.0183748970923594. Its reduction in scalar error cannot identify signed fluxes.

For each state form $a=|Y_h-Y_l|+|Y_{1/2}-Y_l|$ with h denoting the finer mesh, l the lower and 1/2 the lower at half step. Any linear contrast has radius $\sum_i |b_i|a_i$. A sign is unresolved if the interval touches zero. At 900 s define

$$
T_B=L_{FB}-L_{RB},\quad T_O=L_{FO}-L_{RO},\quad
I=T_O-T_B,\quad A=|T_B|-|T_O|.
$$

We also report both O−B contrasts, reversals and a zero-change baseline. A positive signed interaction is a separate claim from a positive magnitude reduction. For each network, average absolute error over its four arms for levels, or use its one absolute interaction error. Then weight the six networks equally. If $g(y)=|\hat y_b-y|-|\hat y_c-y|$ is gain over baseline, its worst value over the interval is the lesser of $g(Y_h-a)$ and $g(Y_h+a)$. Average these floors within network and then across networks. Both histories must separately have six complete networks, a positive mean gain, at least five strict network wins and a positive mean floor. Ridge must beat slope as well as raw physics. [Scored tables](../scored/) use the original kit scorer. [Parent errors](../results/Parent_error.csv), [omit-one means](../results/Leave_one_out.csv) and [per-network gains](../results/Gain_by_parent.csv) include coherent mesh and time alternatives. The radii are numerical sensitivities, without a probability interpretation.

For quarter exchange compute $C=P-(0.75B+0.25O)$ with $a_C=a_P+0.75a_B+0.25a_O$. Where $|O-B|>a_O+a_B$, evaluate $f=(P-B)/(O-B)$ at all eight interval corners, keeping the same B in numerator and denominator. Otherwise exclude the ratio. The interpolation at fine resolution assesses curvature. The two prospective estimates are direct coarse P and coarse endpoint interpolation.

## Numerical acceptance and memory

All trajectories were solved at 96³ with 5 and 2.5 s, 128³ with 5 and 2.5 s, and 160³ with 5 s. The shared 128³ solve was reused. Initial failure, vector or component movement ≥9.5% or decile intersection-over-union <0.52 triggers the upper pair for the whole matched group. Both histories move together. All three late clocks use one resolution. The P analysis links all three wall states without changing the binary reference. Additional 192³ diagnostics leave the registered scores untouched.

We intersect cell volumes exactly along each axis, use the product of overlaps and restrict the high field onto common support. [Grid tests](../results/Grid_tests.csv.gz) include coverage and both discarded fractions. Require concentration, vector, each Cartesian component and hot-decile mean movement <10%, both decile overlaps ≥0.5, component RMS above $10\times10^{-4}$ in scaled units, mass and flow discrepancies <0.1%, local residual <10⁻⁶ and occupancy in [−10⁻⁷, 1+10⁻⁷]. Missing components fail. The supplementary T-junction test eliminates rectangular grain interiors in an eigenbasis and solves the resulting Schur system on the sheet, leaving the operator and floor unchanged.

On the same ordered solid IDs subtract signed fields before taking any norm. Use $D_h=\mathbf J_{\rm M}-\mathbf J_{\rm Rb}$ for each wall, $W_h=\mathbf J_O-\mathbf J_B$ for each history and $W_{\rm M}-W_{\rm Rb}$ for the vector interaction. For any contrast $D$,

$$
\|D\|_V=\sqrt{\frac{\sum_i V_i D_i\cdot D_i}{\sum_i V_i}},\qquad
a_D=\|\mathcal R D_h-D_l\|_V+\|D_{1/2}-D_l\|_V+10^{-4}J_* .
$$

Here subscripts h and l in the allowance denote grid level. Linear restriction commutes with registered subtraction. The zero-repeat control leaves the absolute allocation unchanged. Require all contributors and a high native norm larger than the allowance. Report a restricted-norm check as well. The concentration counterpart uses $c_*$. Distances use the analytical slot box. Near means ≤0.25 µm. We tabulate native signed means, per-axis RMS, regional volumes and fractions of the squared contrast. Persistence divides the 900 s norm by the 800 s norm only if the latter resolves. Check mean occupancy difference <10⁻⁶ and nonincrease of the concentration-difference norm at 800, 850 and 900 s within allowances under the same fixed operator. Different wall operators have no such contraction requirement.

## Sources and limits

[Parameter provenance](../results/Provenance.csv) distinguishes the 0.66338 eV Li₀.₇₅CoO₂ vacancy path, unresolved diffusivity after zero persistent MD hops in 80 ps, LiFePO₄ phase-field sensitivities and a measured 50 nm NMC811 section. None establishes 3D grain kinetics here. [Measurement methods](Measurements.md) specify the independent-file test. The [scope matrix](../results/Scope_matrix.csv) keeps inverse design, five-material rankings, model acquisition and hardware work outside this checkpoint.
