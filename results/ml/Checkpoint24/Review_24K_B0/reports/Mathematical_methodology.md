# 24K-B0 | Signed fields, reconstruction and validation

## 1. What the archive supports

This is a retrospective study of numerical solutions for prescribed lithium extraction from an idealized nine-grain particle with a slot. The transport scale, resistance and sheet mobility are inherited scenario parameters. No experimental diffusion tensor, kinetic boundary coefficient or charging limit was identified here. All directions remain in the original specimen frame.

| Source | 900 s 3D states used | Scope of the recovered comparison |
|---|---:|---|
| 24G | 12 | D21F and D26R, N1 relative to Rb, plus a separate D21F Fb/Fo diagnostic at 128³ |
| 24H | 48 | D27-D32, R and F, N2 relative to Rb, both walls, 128³ except D30 at 160³ |
| 24I | 6 | D33R M and Rb under B at 128³, B and O at 160³ |
| 24J | 2 | D45R M and Rb under B at 160³ |

The [state inventory](../results/state_inventory.csv) contains the 68 paths, NPY hashes, numerical payload hashes, occupancy extrema and absolute flux RMS. Original event receipts hash the float32 payload in C index order. A file digest also covers its header and on-disk order. The two digests serve different purposes. The [33 numerical checks](../results/crosschecks.csv) use 24G scalar decompositions, 24H matched wall differences and 24I-J signed reference statistics. The largest absolute discrepancy was below $1.2\times10^{-10}$ in the respective reported units. The extra D21F Fb/Fo records are diagnostic only. A digest match or reproducible computation does not overturn an earlier qualification failure. Previously excluded and aborted cases stay excluded.

The 24J learning analysis pairs 12 parents D45-D56 with both texture assignments. D45-D50 use the original natural rule. D51-D56 use count-preserving changes. For each case there are two stored cuts, at 128³ and 160³, and true 32³ forecasts for Rb and M under both wall conditions. Geometry is available on the fine lattice and used as a covariate, so the reconstructions require the specified geometry as well as the coarse physics. No high-resolution solution values are predictors in the direct comparisons. The older full-volume transfer diagnostic uses true means, explicitly identified below.

**Sampling.** The cut contains the boundary of the half solid $x<0$, including the new planar face and exposed external and slot surfaces. It is not a random sample of the volume. We checked the saved integer IDs against a 6-neighbor erosion of the geometry. Score only fine voxels whose containing 32³ cell is solid. At 160³ this retains 66,916 of 86,720 per case (77.16%), including 18,832 on the central plane. At 128³ it retains 43,744 of 55,310 (79.09%). Missing coarse support is excluded and counted, never filled by zero flux. Covered voxels have equal physical volume within a mesh. A cut score is not an area quadrature. A grain-boundary voxel touches at least one different solid grain through a face. The near subset uses a coarse cell center within 0.25 µm of the slot box, following 24J. A tile crossing is the more restrictive event that the two voxels on opposite sides of the evaluated seam belong to different grains.

## 2. Physics, coordinates and observables

For a concentration $c$ in mol m$^{-3}$ and a bulk molar flux $\mathbf J$ in mol m$^{-2}$ s$^{-1}$, the inherited relations are

$$
\frac{\partial c}{\partial t}+\nabla\cdot\mathbf J=0,\qquad
\mathbf J=-D_g\nabla c,\qquad
D_g=D_0\left(I-\frac78\mathbf a_g\mathbf a_g^\mathsf{T}\right).
$$

Here $\mathbf a_g$ is the grain's cardinal slow axis. We checked the stored axis against the third column of the orientation matrix. In the simulation $D_0=4\times10^{-15}$ m² s$^{-1}$, $\ell=4$ µm and $c_*=63{,}104$ mol m$^{-3}$. Thus $t_*=\ell^2/D_0=4000$ s and $J_*=c_*D_0/\ell=63.104$ µmol m$^{-2}$ s$^{-1}$. The four native columns store $u=c/c_*$ and $\mathbf j=\mathbf J/J_*$. All subsequent flux numbers are in µmol m$^{-2}$ s$^{-1}$ unless dimensionless. Plotting concentration in kmol m$^{-3}$ introduces a separate factor of $10^{-3}$.

For B (blocked slot) and O (open slot), define

$$
\mathbf D_w=\mathbf J_{M,w}-\mathbf J_{Rb,w},\qquad
\mathbf H=\mathbf D_O-\mathbf D_B.
$$

M and Rb designate the archived modified and reference histories. Use the stored drive and clock definitions. Earlier N1 and N2 comparisons use their own histories and are reported separately. Subtract Cartesian vectors at matching voxel IDs before taking norms, averaging or projecting. The sign of a scalar RMS difference cannot recover this field. The main 24J endpoint here is $\mathbf H$ at 900 s. $\mathbf D_B$ is the available full-volume 24J witness. We did not substitute one for the other.

**Memory of extraction history.** The [drive check](../results/drive_check.csv) compares the 5 and 2.5 s schedules independently. M and Rb differ in cumulative extraction by as much as 0.01256 before 800 s. They coincide at 800 s. Every interval ending strictly after 800 s has the same rate in both histories. The interval ending at 800 s still differs. In [24J selected whole-solid records](../results/history_memory.csv), the interaction RMS decreases at both subsequent clocks in all 24 assignments. The parent means are 0.3750, 0.2428 and 0.1702 µmol m$^{-2}$ s$^{-1}$ at 800, 850 and 900 s. After averaging R and F within each parent, 41.3–51.9% of the initial amplitude remains at 900 s (mean 45.4%). This is consistent with relaxation of internal concentration gradients left by earlier forcing. These three points do not identify a kinetic time constant. The selected meshes differ between cases and stay fixed within a case. This diagnostic uses archived scalar norms, separate from the learned cut scores.

## 3. Spatial and numerical error

For each output voxel $C_i$, compute exact occupied overlap $w_{ij}=|C_i\cap V_j\cap\Omega|$ with native voxel $V_j$. The separable 1D sparse operator uses input-length fractions. With input resolution $n$ and output $m$, row $i$ and column $j$ have weight

$$
T_{ij}=\frac{[\min((i+1)n,(j+1)m)-\max(in,jm)]_+}{m}.
$$

Products of the three operators act on the mask and on masked components. The weighted mean $\bar{\mathbf y}_i=\sum_jw_{ij}\mathbf y_j/\sum_j w_{ij}$ minimizes squared error among all constants per cell. Integrating the squared field separately preserves subcell variance, including for non-nested grids. With $\langle\cdot\rangle$ a common-volume mean,

$$
\underbrace{\langle|\mathbf y-\mathbf p_i|^2\rangle}_{\mathrm{native\ error}}
=\underbrace{\langle|\mathbf y-\bar{\mathbf y}_i|^2\rangle}_{\mathrm{representation}}
+\underbrace{\langle|\bar{\mathbf y}_i-\mathbf p_i|^2\rangle}_{\mathrm{cell\ mean}}.
$$

The oracle error is the square root of the first term divided by the RMS of the native field. It is a best-case representation bound for the specified native raster. Different non-nested grids cut different grains and fine voxels. An 80³ partition aligns with a 160³ witness, whereas a 96³ partition splits native cells. The apparent increase for D33R from 8.48% to 8.76% therefore does not establish worsening continuum convergence. [Dense and streaming results](../results/streaming.csv) agree at all shared targets. The full-volume curves include the entire native solid. In contrast, 24J registered scores intersect the coarse, lower and upper solids.

**Numerical allowance.** Let $\|\cdot\|_w$ denote the volume-weighted RMS vector norm on the common 32³ registration. For high, lower, and lower half-step fields $Y_h,Y_l,Y_{l/2}$, use

$$
R=\|Y_h\|_w,\quad e=\|\widehat Y-Y_h\|_w,\quad
a=\|Y_h-Y_l\|_w+\|Y_{l/2}-Y_l\|_w+0.0063104.
$$

The original admissibility requirements remain in force. For $R>a$, the conservative test $(e+a)/(R-a)<0.10$ requires $e<0.10R-1.10a$. Nonpositive room means no nonnegative error can pass. These allowances bound sensitivity according to the historical rule and are not independent sources of squared error. Do not add them to the orthogonal representation terms in quadrature. Recomputed norms, allowances and error identities for [3,456 registered rows](../results/registered_budget.csv.gz) include diagnostics at 800, 850 and 900 s across the available grids. The 24J reduced operator is retained as an independent comparator. The original selected mesh and admission flags remain unchanged.

| Near-slot H | Selected 128³ room | 160³ room | 160³ actual error | 160³ conservative error |
|---|---:|---:|---:|---:|
| D48F | -0.001343 | 0.003464 | 0.028831 | 24.47% |
| D51F | -0.000044 | 0.004610 | 0.025703 | 21.50% |
| D56R | -0.003043 | 0.001441 | 0.026570 | 26.49% |

The 160³ comparisons restore numerical room by reducing mesh sensitivity. The prediction errors do not follow that reduction. The [D51F extension](../results/three_cases.csv) at 192³ gives 21.55%, still unresolved for the target. No new high-resolution calculation was run. At 900 s, across both 24J cohorts, all 24 selected global H records have a 32³ constant-cell representation floor above 10% on the native support. This is a distinct question from predicting the registered means.

**Witness.** On D45R B, recomputing overlap of the 160³ solid with 128³ geometry and 32³ support gave 47.511875 µm³. The [registered volume calculation](../results/volume_registration.json) gives $R=0.385583$, $e=0.050052$, $a=0.017542$ and conservative error 18.37%. The within-cell component is 65.02% of direct native squared error on this support. Separately, the D45R full-volume lift uses the 160³ and 32³ solids without imposing the 128³ mask. The comparable volume fraction is 97.82%. A perfect zero-mean subcell correction would still leave 12.78% relative error from the 32³ means. The [error partition](../results/D45R_error_partition.csv) records these terms for every method.

**Earlier full-volume evidence.** At 900 s, all 15 available N1, N2 or M interaction cases in 24G–I have a best-case 32³ constant representation error above 10% on their full native solids. The [native interaction and projection table](../results/oracle.csv) gives 19.21% and 17.34% for D21F and D26R, 13.27–20.91% for the 12 assignments of D27–D32, and 14.95% for D33R. These 15 cases cover nine parent geometries and different forcing amplitudes. In [covered-volume diagnostics with exact means](../results/conditional_by_parent.csv), ordinary gradients outperform the transferred residual at D21 and D32. At D21, error is 13.57% with gradients and 14.09% with the transferred fit. This counterexample cautions against assuming transfer across histories.

**Historical comparator.** On the 24J selected registered 900 s global H endpoint, coarse and reduced mean conservative errors are respectively 20.21% and 20.41% in the natural cohort, and 20.44% and 20.59% under count preservation. No parent passed in both orientations. These [registered comparisons](../results/registered_summary.csv) use a coarser support and an uncertainty penalty. They cannot be compared directly with the following fine section scores.

## 4. Conservative means and residual learning

Coarse cell $i$ is divided into $r^3$ fine voxels, $r=n/32$. Let $\boldsymbol\xi$ be a fine center in coarse-cell units. Recenter all correction functions on the entire fine solid in that cell using $P_i f=f-\langle f\rangle_i$. Never center on the observed cut alone. Direct reconstruction is constant. Local slopes use centered neighbor differences, a one-sided difference if only one neighbor is available, or zero otherwise. Grain-limited slopes use only same-grain neighbors.

For concentration, $u_j=u_i+\alpha_i P_i(\nabla u_i\cdot\boldsymbol\xi_j)$. With $m_i$ the maximum absolute centered slope contribution, set $\alpha_i=\min(1,\min(u_i,1-u_i)/\max(m_i,10^{-30}))$. This preserves the mean occupancy on the local solid and $0\le u_j\le1$. It does not manufacture the missing volume of cells excluded by the 32³ geometry. For the absolute open M state on the 160³ cuts, mean concentration RMSE fell from 405.69 to 277.07 mol m$^{-3}$.

The linear vector model uses shared coefficients in the Cartesian frame,

$$
\widehat{\mathbf D}_{w,j}=\mathbf D_{w,i}^{32}+\sum_b\theta_b P_i\boldsymbol\phi_{b,w,j},
\qquad \widehat{\mathbf H}=\widehat{\mathbf D}_O-\widehat{\mathbf D}_B.
$$

The 22 vector bases in lift.py use ordinary and grain-restricted slopes, componentwise and transposed gradients, directional mobility, the coarse concentration gradient, missing-neighbor normals, grain contact direction and resistance, and distance to grain, exterior and slot faces. A distance of $d$ fine grid steps gives taper $\exp(-32d/n)$ based on Manhattan distance. Accessible faces include the slot only for O. Normal damping uses the conductance ratio of an interface with and without the inherited normal jump resistance. The concentration-gradient scale is $-32J_*/c_*=-0.032$ per coarse cell when concentration is stored in mol m$^{-3}$. The limited and unrestricted baselines, fitted slopes, ablations, cross-cohort and penalty variants remain separate. The reduced-feature ablation removes explicit boundary damping and several distance products but retains same-grain slopes and axis information.

Fit the stacked residuals with weights 0.25, 0.25, 0.50 for B, O and H. Divide each case contribution by its number of matched voxels, then average orientations and parents. With $G=X^\mathsf TWX$ and $b=X^\mathsf TW(y-D^{32})$, solve $(G+\lambda\,\mathrm{diag}(\max(G_{kk},10^{-14})))\theta=b$. The primary penalty is 0.01. Penalties 0.001 and 0.1 yield 20.30% and 20.34% at 160³. Sufficient statistics are fitted separately for 128³ and 160³. Both textures and both walls of one parent are held out together. The cross-cohort comparison trains only on the opposite six parents, yielding 20.45% on the 160³ cuts. No parent identity or reference solution is a model feature.

| Matched 160³ H cuts | Relative error | Vector cosine | Point error P90 | Top-decile overlap |
|---|---:|---:|---:|---:|
| Direct constant | 25.04% | 0.9680 | 0.04814 | 85.66% |
| Local gradient | 22.96% | 0.9731 | 0.04665 | 87.71% |
| Grain restricted | 23.04% | 0.9728 | 0.04438 | 87.65% |
| Fitted slopes | 22.37% | 0.9745 | 0.04263 | 87.64% |
| Physics-informed residual | 20.30% | 0.9791 | 0.04152 | 88.36% |

Reference and predicted top-decile sets have equal counts. Ties use deterministic array partitioning, which can affect constant predictions. Direction opposition is evaluated only when both magnitudes exceed 0.063104. Vector cosine uses the full inner product. [Parent-level results](../results/cut_parent.csv) average orientation-specific ratios. Intervals resample the 12 held-out parent differences 20,000 times with replacement. They describe variability among these fixed predictions, excluding refit uncertainty. Folds overlap in training, model choices are retrospective, and the networks are synthetic. The 12 improvements are evidence for follow-up, not a population superiority claim.

In the [older-volume diagnostic](../results/volume_scores.csv), the inputs for G, H and I use exact 32³ averages of their own fine solutions. These are explicitly labeled `oracle_means` and used to diagnose attainable representation quality conditional on correct means. For example, D33R H drops from 14.87% to 8.90% on covered voxels using those means and the 24J fit. That value is not a new prediction or a conservative pass. D45R is the only direct full-volume test and only for B. Centered vector lifts preserve averages, but average preservation alone does not ensure discrete continuity. The next section tests a separate conservative construction.
