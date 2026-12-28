# From a grain map to a surface-concentration response

## What is being predicted

The primary quantity is the difference $\ell=\bar c-c_s$ between volume-mean lithium concentration and the area-weighted **solid-side** trace on the wetted surface. A positive lag means that the exposed solid has less lithium than the bulk. Positive current extracts Li. The secondary quantity $\mathbf H$ is a signed local interaction between two histories and two wall states. It is useful for testing transport mechanisms. Only $\ell$ enters the compact response.

This is a linear transport simulation at a fixed nominal 298.15 K. The inputs do not determine a temperature law, migration barrier, equilibrium potential, exchange current, phase-field growth law or an experimentally measured crystallographic texture. DFT, MD and earlier cell fits cannot independently identify these transport parameters. The parameters are inherited simulation assumptions. A particle response cannot establish a 10–80% cell charge. In the separate 5.1532 Ah reference, $0.7Q=3.60724$ Ah exceeds $10(900/3600)=2.50$ Ah, an ideal upper endpoint of 58.51% SOC from 10%. This arithmetic applies only to that specified capacity and current limit.

## Geometry, material and common bath

Distances in the following geometric definition are in µm. The domain is bounded by $|x|\le2$ and $|y|^{2.4}+|z|^{2.4}<1.94^{2.4}$. The slot removes $|x|<1.5,\ y>-0.25,\ |z|<0.125$. B and O share the same void. B blocks exchange, O opens the slot, Q keeps the full area at quarter exchange and P activates just the positive-x side. I retains the initial solid. The paired F and R textures assign one slow Cartesian axis per grain. They share a nine-site Voronoi map using distances after multiplying $x$ by 0.45. F uses the coordinate with smallest absolute seed coordinate. R uses the archived randomization. See `src/shape.py` and the independent [area and capacity audit](../geometry_audit/Report.md).

The scale $L=4\times10^{-6}$ m and $D_0=4\times10^{-15}$ m²/s give $t_D=L^2/D_0=4000$ s. With $u=c/c_*$ and $c_*=63104$ mol/m³, the initial $u_0=0.7949617296261753$. Within each grain,

$$
\mathbf D_i=D_0(\mathbf I-\tfrac78\mathbf a_i\mathbf a_i^\mathsf T),\qquad
\mathbf J=-c_*\mathbf D_i\nabla u,\qquad
c_*\partial_t u=-\nabla\cdot\mathbf J .
$$

Dimensionless volumes $v_i$ and face areas $A$ use $L^3$ and $L^2$ respectively. Dimensionless outward rates $q$ use $Q_*=c_*D_0L=1.009664\times10^{-15}$ mol/s. With $\Delta\hat t=\Delta t/t_D$, each implicit step satisfies

$$
v_i\frac{u_i^{n+1}-u_i^n}{\Delta\hat t}+\sum_j q_{ij}^{n+1}=0,\qquad
q_{ij}=g_{ij}(u_i-u_j)=-q_{ji}.
$$

For a face at dimensionless normal distance $d_i$ from a cell center, $r_i=d_i/[A(\mathbf n^\mathsf T\mathbf D_i\mathbf n/D_0)]$. Ordinary interfaces use $g=(r_i+r_j)^{-1}$. At a grain boundary, each side has a separate contact with a zero-storage sheet $s$,

$$
g_{is}^{-1}=r_i+\frac{\beta}{2A},\quad
u_i-r_iq_{is}-u_s=\frac{\beta}{2A}q_{is},\quad
-q_{is}-q_{js}+\sum_m g_{sm}(u_s-u_m)=0.
$$

Here $\beta=0.06$. At shared sheet edges the half-link is $k_s=2(0.003)l_{\mathrm{edge}}/w_s$ and $g_{sm}=k_sk_m/\sum k$. The two normal currents can differ if the sheet carries lateral current. Clipped sheet widths use their host-cell width. All exterior and slot faces connect to a single bath potential $u_b$. With coefficient $\eta=1$ on exterior, $0,1,1/4$ on B, O, Q and a 0/1 mask on P,

$$
q_{ib}=\frac{u_i-u_b}{r_i+1/(\eta A)},\quad
u_{f,i}=u_i-r_iq_{ib},\quad
\sum q_{ib}=\frac{\sum v_i}{\Delta\hat t}\Delta q_{\rm frac}.
$$

Inactive faces have zero flux and zero contribution to the wetted mean. The rate constraint is solved simultaneously with the field. Zero net current during rest permits equal and opposite local currents through this bath. A closed solid with pointwise insulating faces would be a different experiment. The wall already imposes an effective transfer resistance. The cell model should use the solid trace for OCP and reaction kinetics and account for this resistance once.

## Geometry integration and numerical tests

The nominal Cartesian meshes have two placements, unshifted and shifted by half a spacing in all axes. Insert the fixed slot planes and clip cells at the boundary. The cross section is integrated by splitting the polar outline at cell intersections. A 32-point Gauss rule on each arc supplies its length and normal. The divergence theorem gives area $\oint y n_y\,ds$ and moments $\oint y^2 n_y/2\,ds$ and $\oint z^2 n_z/2\,ds$ in the cross section. Multiply by the true x interval for volume. Adjacent cells share a clipped aperture. Keep positive tiny cells and no fictitious storage in voids. For native mesh comparisons, independent chord integration splits cells at both sets of planes. A first-moment flux reconstruction,

$$
\mathbf J_i=\frac{Q_*}{L^2v_i}\sum_f q_{if}(\hat{\mathbf x}_f-\hat{\mathbf x}_i),
$$

uses outward signs and dimensionless positions. It recovers arithmetic opposing-face averages on regular cubes. Angular and hotspot comparisons depend on the field discretization. The two-point approximation trades tangential consistency for a symmetric conservative operator at curved faces. The grain assigned at the clipped centroid leaves a staircase internal interface. Do not infer a verified continuum limit from preserved volume or from a small residual.

The state is stored relative to the prescribed moving mean. If $\mathcal L$ is the complete conductance Laplacian including sheets and bath and $M$ contains cell volumes and zeros elsewhere, solve

$$
(\mathcal L+M/\Delta\hat t)y_{n+1}
=M(y_n+\Delta q_{\rm frac}\mathbf1)/\Delta\hat t
-\mathbf e_b(\sum v_i)\Delta q_{\rm frac}/\Delta\hat t .
$$

The direct CPU solver uses diagonal scaling and conjugate gradients with a solver stopping tolerance of $1.5\times10^{-13}$. It checks the physical equations after each step. The accelerated formulation uses a 48-column rational subspace to construct candidates for the original equations. For each accelerated step, reconstruct the full state and check the full incidence, constraints and scaled residual from that trajectory's preceding state. Corrections use the original operator and must meet the same residual tolerance. This space is independent of the seven response poles. The earlier [probe](../results/controls.json) includes zero drive, planar and resistive crossings, step and rest, independent sparse factorization, and four faults in the inherited junction. The [paired fault test](../results/paired_faults.csv) checks this run's global operator with its proper predecessor. See the [protocol](../Protocol.md) and [native comparison plan](../Fine_protocol.md) for thresholds.

P initially used the sign of the face-center x coordinate. On a shifted mesh a face may straddle the prescribed wet-dry boundary. The [split-face rerun](../results/split_face.csv) divides that area at zero. Its results are a post-inspection sensitivity with the original predictor held fixed.

For native fine-mesh checks let $w_{ij}$ be the exact shared volume of coarse cell $i$ and fine cell $j$, and $w_i=\sum_jw_{ij}$. The inherited method compares $X_i$ with $Y_i^\circ=\sum_jw_{ij}Y_j/w_i$. The [two definitions](../Comparison_addendum.md) obey

$$
\sum_{ij} w_{ij}\|X_i-Y_j\|^2
=\sum_i w_i\|X_i-Y_i^\circ\|^2
+\sum_{ij}w_{ij}\|Y_j-Y_i^\circ\|^2 .
$$

The last term is variation removed before scoring by the inherited method. Recompute upper and lower decile sets for the field used in each test. Select whole cells within the first 10% by volume after a stable sort on magnitude. Use volume-weighted intersection over union for both sets. Require both overlaps at least 0.50, less than 10% movement in vector RMS, each resolved Cartesian component, concentration and the hot-region mean. The flux component reference RMS must exceed 0.063104 µmol m⁻² s⁻¹. Escalate the entire late parent for failure, movement of at least 9.5% in the vector or any component, or overlap below 0.52 on either definition. The admission table retains individual and joint selections for each clock. The stricter overall result also requires consistency across placements and late times. The registered H test is separate.

## Physical forcing and observables

The [historical replay](../history/Historical_reassessment.md) traces Rb to an exposed D17R cell calculation. For $t<800$ s, set $x=q_{Rb}(t)/q_{Rb}(800)$ and $q_M=q_{Rb}+0.8 q_{Rb}(800)x^2(1-x)^2$. The histories meet at 800 s with loss 0.2512555477668181 and finish at 0.2830484609181938. The last incoming increments differ. Subsequent increments agree. The calibration and held profiles are independent numerical commands in `src/wave.py`.

With $F=96485.33212$ C/mol, physical solid volume $V$, and total true wet area $A_w$,

$$
I_p=F Q_*\sum q_{ib}=-FV\frac{\Delta\bar c}{\Delta t},
\quad j=I_p/A_w,\quad r=\frac{A_w j}{VF},
\quad c_s=c_*\frac{\sum_{\eta>0} A_i u_{f,i}}{\sum_{\eta>0}A_i}.
$$

A depth with represented active volume $V_\ell$ uses $I_\ell=j(A_w/V)V_\ell$. The requested molar loss per active volume is identical on each mesh. This avoids a second multiplication by packing or depth weight. Native steps export the separate exterior and slot currents, surface quantiles, concentration limits, defect checks, signed negative inward current and weighted boundary means. Mixed exchange requires direct averaging of traces. For a spatially varying reaction proxy $g(u)=\sqrt{u(1-u)}$, the analysis reports $\langle g(u_f)\rangle_A/g(\langle u_f\rangle_A)-1$. This omits electrochemical heterogeneity and carries no measured kinetics.

For the signed interaction,

$$
\mathbf H=[\mathbf J(M,O)-\mathbf J(Rb,O)]-[\mathbf J(M,B)-\mathbf J(Rb,B)].
$$

Register each vector by solid overlap volume before subtraction. Score the entire solid and bins centered within 0.25 µm of the slot. With weighted RMS $\|X\|_v^2=\sum v_i|X_i|^2/\sum v_i$, define $R=\|H_h\|_v$, $e=\|\hat H-H_h\|_v$ and $u=\|H_h-H_l\|_v+\|H_{l,1/2}-H_l\|_v+0.0063104$ in µmol m⁻² s⁻¹. A reference must be admitted before interpreting $(e+u)/(R-u)<0.10$. If $R\le11u$ there is no positive room and the test is unresolved. Mesh and half-step changes are sensitivity allowances, not confidence intervals or guaranteed error bounds.

## Seven-state model and out-of-sample design

Choose $\tau^*=(0.0004,0.002,0.006,0.018,0.05,0.14,0.4)$. Exact integration for interval-mean $j$ gives

$$
E_k=\exp[-\Delta t/(t_D\tau_k^*)],\quad
z_{k,n+1}=E_k z_{k,n}+(1-E_k)b_k t_D r_n,\quad
\bar c_{n+1}=\bar c_n-r_n\Delta t,\quad
\hat c_{s,n+1}=\bar c_{n+1}-\sum_k z_{k,n+1}.
$$

Fit $b\ge0$ by nonnegative least squares on a 180 s small step, 8 s pulse and multiple pulses ending at 720 s with a 3200 s rest. Each history contributes total weight one, distributed by interval duration. Memory persists during rests. Refit after dropping each history to assess identifiability. The 1.6 s pole is probed at 0.125 s initially. The 1600 s mode has only two time constants of terminal rest. Sensitivity to omitted pulses, mesh and placement is reported separately from prediction accuracy.

Use a sphere of radius $R_s=3V/A_w$ as an equal-area-density control. For a radial diffusion mode the zero-normal-gradient condition on $\sin(\lambda r/R_s)/r$ gives $\tan\lambda=\lambda$. The constant-flux step surface lag is a sum of $1-\exp(-\lambda^2D_0t/R_s^2)$ terms with dimensionless weights $2(R_s/L)^2/(3\lambda^2)$. The steady lag $r R_s^2/(15D_0)$ sets the sum. Use 400 roots and put the remaining steady weight at the first positive interval. The area-only comparator averages development responses with matching $A_w/V$. The inherited response comes from the historical 24D fits. Q without an F fit uses historical R. P uses an O proxy. Neither substitution is a matched reference.

Time-weighted RMS uses the duration of every reported interval. Let $u_\ell$ be the sum of RMS mesh and step changes plus 0.01 mol/m³. Require $(\mathrm{RMSE}+u_\ell)/(\mathrm{RMS}(\ell)-u_\ell)<0.10$ and absolute endpoint error plus pointwise changes and floor below 631.04 mol/m³. Unresolved cases stay in the denominator. The held observational unit is the network. The [cohort lock](../Cohort.md) specifies the ridge comparisons and the separate role of exposed D48. In `src/parents.py`, ridge fits centered responses with a unit penalty on standardized development predictors. Project coefficient predictions to the nonnegative orthant. No test labels inform the standardization or regularization. Bootstrap paired differences on complete networks. A small cohort limits inference. Numerical waveform accuracy at a fixed temperature cannot validate the actual electrode or its charging behavior.
