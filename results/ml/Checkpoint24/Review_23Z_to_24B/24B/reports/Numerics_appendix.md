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
