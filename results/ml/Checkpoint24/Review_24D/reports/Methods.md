# Methods | From grain orientation to a voltage-controlled charge

### What counts as evidence

The design variable is a cut through a synthetic particle. The reference is a simulated cell. The experimental test is a cell from a different development source. No registered electrode connects all three. [The evidence table](../results/Physical_provenance.csv) distinguishes scales and identifies unmeasured quantities. [The experimental analysis](Experimental_evidence.md) gives the cell split, program, censoring and errors. [The protocol](../Protocol.md) records the prospective gates.

## 1. Charge accounting and empirical forecasts

External current $I>0$ denotes charge. Charge and full-cell state are related by

$$Q(t)=\frac{1}{3600}\int_0^t I(s)\,ds,\qquad S(t)=S_0+\eta Q(t)/Q_{\rm use}.$$

$Q$ is in Ah and the time variable is in seconds. Current integration uses the recorded step clock. We checked one-to-one auxiliary-channel keys and dates. Repeated integer seconds are resolved with the last sample. At exactly 900 s all high-rate held steps have unique 1 s samples. The voltage event is the first sample at or above 4.1995 V. The measured current drives only the retrospective replay. Experimental $Q_{\rm use}$, $S_0$ and $\eta$ are unresolved. A normalized integral is therefore a charge fraction on a declared basis.

**Rate extrapolation.** We scale the two development CC branches at 1C and 1.5C by their individual median charge at the voltage limit. The baseline extrapolates those capacities and voltage curves linearly in rate. It uses an exponential current decay with time scale $3600(Q_{\rm end,1.5C}-Q_{\rm sw})/(I_{\rm req}-0.175)$ and a simple rise and decay of temperature. It is an empirical program predictor. A fixed-voltage interval has no independent voltage accuracy. The repeated-program alternative takes the median of the four development profiles at each elapsed second.

**Polarization models.** The positive-current C/20 trace supplies an effective baseline $U(Q)$ with Gaussian smoothing over 3 mAh and an explicit terminal linear extension beyond 3.30 Ah to 3.65 Ah. It includes polarization. For $m$ modes we use

$$z_{j,k+1}=z_{j,k}e^{-1/\tau_j}+(1-e^{-1/\tau_j})I_k,$$

$$V_k=U(Q_k)+b+R_p\sum_j w_j z_{j,k}+I_k[R_0+R_T e^{-(T_k-T_0)/20}],$$

$$T_{k+1}-T_k=a I_k^2+b_T I_k+c(T_0-T_k).$$

The one-second recurrence measures $z$ in A, $R$ in ohms and temperature differences in K. $T_0$ is a pooled development median. A bounded least-squares fit uses 30 s temperature differences sampled every 15 s. Voltage fitting gives each included development charge equal total weight and samples every 6 s. A constant voltage-origin correction $b$ is fitted on development data. The one-RC response chooses one time constant from 30, 100, 300, 600 and 1200 s. The spectrum fixes relative weights to nonnegative unit-response coefficients from D01R intact, with scale chosen from 300, 1000, 3000, 6000, 12000 and 24000 s. Both choose the smallest training residual. Neither uses future cell traces. This is a reduced predictor of polarization with a surface-temperature proxy. It is not a calibrated electrochemical or thermal reconstruction.

We calculate the current allowed by the algebraic voltage equation and take the lesser of that current and the request, stopping at 0.175 A, one hour or the support endpoint. We score all methods over shared CC and CV intervals and report each predicted end separately. The empirical uncertainty estimate is limited to the span of the four separate development fits. The [fitted values](../results/unseen_rate_fit.json) and the archived script `scripts/forecast.py` define each forecast.

## 2. Directional transport

We use the 24C superelliptic cross-section and nine anisotropically spaced Voronoi grains. The generators are fixed before cutting. In the lab frame the reference axis runs along $x$. A 0.25 µm cut spans 3 µm along $x$ and penetrates 2.19 µm along $y$ within the 4 µm box. Both blocked and accessible cuts remove the same solid voxels. The untouched comparator uses the same sites, crystal frames and outside dimensions. The three synthetic c-axis controls are random Cartesian assignment, a choice minimizing the absolute projection of the c-axis onto the radial direction from the box center to each site, and a permutation at fixed orientation distribution. These are discrete tests of [Wegener et al.](https://doi.org/10.1016/j.ensm.2021.11.025). No misorientation distribution or continuous 3D texture was fitted. Site spacing is fixed within the texture contrast.

$$\mathbf D_g=D_0\mathbf R_g\operatorname{diag}(1,1,1/8)\mathbf R_g^\mathsf T,\qquad \mathbf J=-\mathbf D_g\nabla c,\qquad \partial_t c=-\nabla\cdot\mathbf J.$$

$\mathbf R$ maps crystal coordinates to sample coordinates. $D_0=4.0\times10^{-15}$ m² s⁻¹ is an assumed scale. In normalized coordinates each half boundary has a concentration jump $(\beta/2)J_n^*$, with $\beta=0.06$ in the nominal model. Interior half-cell resistances are in series with these jumps. Conservative sheet currents connect face traces tangentially with dimensionless conductance 0.003 at 4 µm. The normal and tangential parameters are separate. Exterior faces follow a unit Robin transfer law except where sealed or assigned a finite conductance. Wet area means positive wall conductance under that law. A slow wall and a dry wall have different area and exchange implications. See [Ruess et al.](https://doi.org/10.1149/1945-7111/ab9a2c), [Tu et al.](https://doi.org/10.1002/aenm.202506427) and [Luza-Vega et al.](https://doi.org/10.1016/j.jpowsour.2026.240307).

The unit-drop conductance $G$ is the mean absolute net flow across the two contacted ends of an insulated particle, normalized by $D_0L$ times the imposed concentration jump. We use the first and last occupied planes in each orientation. Axial contacts reproduce the 24C convention. The transverse contacts on the curved particle shrink and move with raster resolution. Their conductances mix contact geometry and material response. Rotation into the axial solver cyclically permutes coordinates and tensor rows. Contact on a cut wall is relevant to extraction. In steady transmission the cut wall is insulated. Mesh qualification of axial retention cannot certify the two transverse contacts.

### Learning and verification

D01–08 train the transport comparison on random axes, D09–12 calibrate and D13–16 remain held as whole networks. We checked pre-cut hashes against 42 prior geometry hashes. The direction-only baseline maps volume-weighted $\langle D_{kk}/D_0\rangle$, direction, their interactions and mask identity to $G_{96}$. This follows the idea of an orientation-average control motivated by [Hoffman et al.](https://doi.org/10.1149/1945-7111/aeae77). The coarse solver supplies $G_{32}$. A ridge fit learns $G_{96}-G_{32}$ with normalized coarse conductance, orientation average, radial projection, retained volume, mask and direction indicators, with penalty 1 and an intercept. All models are scored within held families on the same six outcomes per parent. Use parent-level errors, support and the within-direction ordering. Six directions and masks per network are repeated measurements.

The residual band takes the largest absolute error within each of four calibration parents and uses the maximum of the four scores. This is a capped empirical 90th percentile. Four parents cannot give a nontrivial distribution-free 90% split-conformal guarantee. The [prior ridge audit](../results/Prior_texture.csv) separately retains the 24C envelope failures.

The development policy experiment starts with six matched pairs from three parents, then allows one additional high-resolution pair per method. The target is axial retention at the capacity screen. One method adds a unit posterior SD bonus to the residual GP mean, using an RBF length of 2 on standardized features, prior variance 0.0004 and diagonal noise 0.000004. Ridge uses its residual-adjusted point estimate. The random rule uses seed 241216. Verification cost is two steady solves per rule. Regret is restricted to the union of verified choices. We refit once and retained the next choice, without feeding held labels back. This is a small design-screening exercise. It does not demonstrate a policy advantage at the full-cell endpoint.

## 3. Electrolyte, kinetics and validity

The [parameter dictionary](../results/C_parameter_dictionary.csv) records the functions in the PyBaMM 26.9.0.0 [Chen2020 reference](https://doi.org/10.1149/1945-7111/ab9050). Write $u=c_e/1000$ for salt molarity in mol/L with input $c_e$ in mol/m³. The concentration-only reference is

$$D_e=8.794\,10^{-11}u^2-3.972\,10^{-10}u+4.862\,10^{-10},\qquad
\kappa=0.1297u^3-2.51u^{3/2}+3.329u.$$

The respective units are m²/s and S/m. The functions take temperature arguments but the polynomials do not vary with temperature. [Nyman et al.](https://doi.org/10.1016/j.electacta.2008.04.023) studied LiPF₆ in EC/EMC 3:7 at 25 °C over 0.2–2 M. The cell model holds the solvent-frame cation transport number at 0.2594 and uses $\chi=1$. Neither is established for the held MJ1 cells. PyBaMM internally evaluates $D_e$ and $\kappa$ at a minimum argument of 10 mol/m³. This evaluates the property at a floor below 0.010 M without repairing the underlying state. We monitor the unmodified states. Other settings include $10^{-10}$ for solid OCP and diffusion fractions and a separate logarithmic regularization. A positive state alone cannot establish support.

The [Landesfeind and Gasteiger study](https://doi.org/10.1149/2.0571912jes) reports the matched EC/EMC 3:7 by mass system. At $T$ in kelvin use Table II and Eqs. 15 and 18,

$$\kappa=0.0521(1+T-228)u\frac{1-1.06\sqrt u+0.353(1-0.00359e^{1000/T})u}{1+0.00148u^4e^{1000/T}},$$
$$D_e=1010\,10^{-10}\exp(1.01u-1560/T-487u/T).$$

The conductivity conversion is 0.1 S/m per mS/cm. The diffusivity conversion is $10^{-10}$ m²/s per $10^{-6}$ cm²/s. Eqs. 19–20 use the same polynomial basis for $\chi=1+\partial\ln f_{\pm}/\partial\ln c_e$ and $t_+^0$. This uses the concentrated-solution solvent-reference convention of the model. An independent frame conversion or cell-specific composition is unavailable. The study excluded the unstable 0.1 M EC/EMC measurements for these last two quantities. We use 0.35–3 M and 0–50 °C as a conservative common outer screen, excluding the highly uncertain subzero results. The conductivity screen spans −10 to 50 °C and the diffusivity screen −7.5 to 50 °C, both starting at 0.1 M. These rectangles do not imply dense calibration.

**Rounding matters.** At 1 M, 20 °C the rounded transport-number coefficients give 0.1596 while the paper reports a fit near 0.22 and a measurement near 0.16. We read the actual line coordinates in vector Figure 8 and fitted only the published polynomial functions in panels h and k on a better-scaled basis. All 1 M and 20 °C samples were excluded from that fit. The recovered line at this anchor gives 0.2232. Independent of the electrochemical outcomes, we locked these coefficients and retained the printed-coefficient comparison. The reconstruction tests fidelity to the plotted curves. It supplies no new observations. The [quantitative figure audit](../results/Liquid_figure8.csv) supersedes the rough first visual readings. The column used holds the reconstructed relation for panels h and k and the literal printed equations for b and e. With $v=(T-273.15)/50$, the [coefficient file](../results/Graph_fits.json) is ordered as $1,u,v,u^2,uv,v^2,u^3,u^2v,uv^2$.

### Cell conservation

The through-plane electrolyte balance and charge equations are

$$\epsilon_e\partial_t c_e=-\partial_x N_e+a_sj/F,\quad N_e=-D_e\epsilon_e^b\partial_x c_e+t_+^0 i_e/F,\quad
i_e=\kappa\epsilon_e^b[-\partial_x\phi_e+2RT(1-t_+^0)\chi\partial_x\ln c_e/F].$$

Use $b=1.5$ before the packing sensitivity, $\partial_x i_e=a_sj=-\partial_x i_s$ and $i_s=-\sigma_{\rm eff}\partial_x\phi_s$. The normal points from solid to electrolyte. Interfacial $j$ in A/m² is positive for positive-electrode delithiation. At the negative electrode the sign reverses. The integrated positive and negative currents are $+I$ and $-I$ on the reported positive charge convention. Symmetric Butler–Volmer kinetics give $j=2i_0\sinh(F(\phi_s-\phi_e-U)/(2RT))$. The exchange prefactor follows an Arrhenius factor times $\sqrt{c_e c_s(c_{\max}-c_s)}$ in the reference. The lumped thermal law is $C_{th}\dot T=\dot Q_{\rm ohm}+\dot Q_{\rm rxn}+\dot Q_{\rm rev}-hA_{\rm cool}(T-T_\infty)$. Heat transfer and heat capacity remain scenario inputs. Negative $\min_x(\phi_{s,-}-\phi_{e,-})$ relative to Li/Li⁺ is a warning. There is no independently validated plating model.

The cathode replacement uses the direct unit-flux lag $q(\bar c^*-c_{\rm surf}^*)/r$. The scale $q$ is retained volume, $r$ is normalized extraction per intact volume and $a^*$ is wetted area divided by active volume on the unit domain. Fit nonnegative coefficients $b_j$ multiplying $1-\exp(-t^*/\tau_j)$ at seven fixed 24C poles. With $t_D=L^2/D_0=4000$ s, the conservative replacement is

$$\dot{\bar c}=-(a^*/L)j_+/F,\quad \tau_jt_D\dot z_j=b_jt_D(-\dot{\bar c})-z_j,\quad c_{\rm surf}=\bar c-\sum_j z_j.$$

The equivalent radius $3L/a^*$ preserves area in the volume balance. Area, kinetics and diffusivity enter separately. Layer means and active-face surface concentrations give $L_{\rm lag}=\sum w_i(\bar c_i-c_{s,i})$ and $S_{\rm layer}=[\sum w_i(\bar c_i-\sum w_j\bar c_j)^2]^{1/2}$, in mol/m³. Here $w_i$ is normalized thickness times solid fraction. Uniform layers use equal weights. The common 0.4 Ah checkpoint occurs at 90 s while the cells share 16 A. Differences across cell controllers after switching require separate time integrals.

## 4. Pairing, support and uncertainty

The reference fraction 0.665 plus porosity 0.335 leaves no explicit carbon/binder budget. At fixed particle count $q<1$ reduces active loading. Replacing particles by a count ratio $1/q$ restores modeled mass. If an equivalent share $f$ of the recovered void is unavailable for through-plane conduction, connected porosity is $0.335-f(0.665)(1/q-1)$. The archived penalty changes the transport factor to this value raised to 1.5 while retaining nominal storage porosity. It is an effective mobility sensitivity. It cannot reproduce a fully resolved isolated-pore mass balance. A separate thickness increase divides thickness by $q$ at constant packing. Physical density, binder fraction, swelling and measured usable loading all need independent measurements.

For a 10% start and ideal coulombic efficiency, $Q_{\rm req}=0.7(5.1531983)=3.60724$ Ah. The ideal request gives 4.000 Ah, leaving 0.39276 Ah of allowable taper loss. Integrate each current on the native event clock, adding interpolated shared endpoints. Split the matched difference into common CC, unequal control and common CV intervals. A gain relative to the intact deficit is reported only with a positive, numerically resolved denominator.

For each endpoint sum movements from particle mesh, particle step and electrode mesh, then add per-twin floors of 5 s, 0.5 SOC point and 5 mV. Add paired bounds. These are deterministic resolution checks. Sign maps outside the full refinement subset use floor-only screens. An unsupported property, missing physical limit or unresolved classification blocks a validated claim. The detailed acceptance tests are in the [protocol](../Protocol.md).
