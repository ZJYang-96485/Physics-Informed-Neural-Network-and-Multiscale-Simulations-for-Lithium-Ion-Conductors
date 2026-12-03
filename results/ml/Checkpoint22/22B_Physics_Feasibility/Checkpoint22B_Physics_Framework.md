# Checkpoint22B — Scale-separated physics framework

`quantity_contract_v1.csv` and `scale_coupling_contract_v1.csv` freeze21 separate quantities and8 interfaces before the physical pilot. Their units,input requirements and forbidden shortcuts are part of the calculation contract. The existing CP18 ontology,TST,periodic graph,corrector and target-acceptance code remains unchanged.

## Atomic transport and carrier normalization

For N explicitly modeled identical monovalent mobile ions,use unwrapped displacements with any mean drift removed when required:

\[
\Delta\mathbf R=\sum_{i=1}^{N}\Delta\mathbf r_i,\qquad
\mathbf D_\sigma=\lim_{t\to\infty}\frac{\langle\Delta\mathbf R\otimes\Delta\mathbf R\rangle}{2Nt}.
\]

Tracer diffusion retains only the individual-particle terms:

\[
\mathbf D^*=\lim_{t\to\infty}\frac{\sum_i\langle\Delta\mathbf r_i\otimes\Delta\mathbf r_i\rangle}{2Nt}.
\]

Cross-particle correlations distinguish the two. The state-averaged jump tensor,one half of the rate-weighted squared jump vectors,is only an uncorrelated instantaneous moment;relaxation/back-correlation can change long-time diffusion. A Haven ratio is explicitly defined as D*/D_sigma for a stated scalar/directional convention. It is neither assumed one nor confused with every experimental jump-correlation factor.

\[
\boldsymbol\mu_{\rm charge}=\frac{|q|\mathbf D_\sigma}{k_BT},\qquad
\mu_{\rm iso}=\frac{|q|}{3k_BT}\operatorname{Tr}(\mathbf D_\sigma),\qquad
\boldsymbol\sigma_{\rm ion}=\frac{nq^2\mathbf D_\sigma}{k_BT}.
\]

SI units are m²/s,m²/(V·s),m⁻³ and S/m. CP18's mobility helper explicitly multiplies by10⁴ to return cm²/(V·s);S/cm converts to S/m by100. Full3D scalarization includes blocked directions. Vacancy-normalized and all-ion mobility cannot be interchanged without a proven shared current and density normalization. For the exact one-vacancy configuration process only,sum(dr_ion)=−dr_vacancy event by event and D_sigma,ions=D_vacancy/N_ions;this is not a general tracer relation.

Chemical diffusion describes concentration relaxation. In the stated single-phase scalar limit,j=−M grad(mu_chem) gives D_chem=M(dmu_chem/dc). With a consistent ideal/dilute carrier convention,M=c D_sigma/(R T),but a thermodynamic factor,electronic/ambipolar constraints and phase/T/SOC matching must justify any chemical-to-charge transformation. GITT chemical diffusion is not directly D_sigma.

## Directional kinetics and physical gates

\[
k_{i\to j}=\nu_{ij}\exp[-\Delta G^\ddagger_{i\to j}/(k_BT)],\qquad
p_i^{\rm eq}k_{i\to j}=p_j^{\rm eq}k_{j\to i}.
\]

A consistent electronic-barrier plus Vineyard-prefactor convention can be used,or a transition-state free-energy convention with kappa kBT/h. Do not add vibrational entropy twice. Stable minima require accepted mode signs;saddles require exactly one verified unstable reaction mode with compatible mass/constraint/zero-mode spaces. T,defect ensemble,polaron/magnetic basins,prefactor convergence and network closure must be established independently. Ideal lattice symmetry does not authorize defect rate/spectrum reuse.

The LiTraj training label stays max(E_images)−min(E_images). It is not automatically G_saddle−G_initial. Even separately calculated max(E)−E_endpoint values are sampled-profile diagnostics until stable basins and saddles are verified. No barrier prediction is converted directly into a material mobility label.

## Grain and particle physics

\[
\mathbf D_g^{\rm particle}=\mathbf R_g\mathbf D_g^{\rm crystal}\mathbf R_g^T.
\]

R_g must be a proper orthogonal crystal-to-particle rotation with a declared convention. Each tensor must be explicitly typed as tracer,charge or chemical transport at the same phase/T/SOC. Rotation preserves symmetry,positive semidefiniteness,trace and eigenvalues;it does not supply a missing tensor or orientation. For chemical driving,solve conservation with the consistent Onsager tensor and chemical potential,including interface partition/transfer and surface reaction conditions. Arithmetic orientation averaging alone is not generally a particle effective diffusion calculation.

## Electrolyte pore transport: calculated here

\[
\nabla\cdot(\hat D(\mathbf x)\nabla u)=0,\qquad
f_\alpha=\frac{D_{{\rm eff},\alpha}}{D_0}
=\frac{\overline J_\alpha}{D_0\Delta C/L_\alpha},\qquad
\tau_\alpha=\frac{\epsilon_{\rm accessible}}{f_\alpha}.
\]

The normalized concentration perturbation u has a unit boundary difference;this is not an operating cell with physically depleted salt at an outlet. Dhat=1 on the chosen accessible mask and0 in impermeable phases. Average flux is normalized by the **total** sample cross-section,so a straight pore bundle has f=epsilon and tau=1. Tau is a transport tortuosity factor,not a squared path-length ratio. If f=0 at positive porosity,tau is infinite;missing tau is explicitly distinguished from a healthy zero.

Cell-centered finite volumes use harmonic face conductance and half-cell boundary resistances. Opposing normal faces impose u=1/0;transverse faces are insulating,with periodic transverse pairing as a sensitivity. These are finite-domain apparent directional responses,not a full-periodic infinite-medium tensor. Absolute D0 or electrolyte conductivity is not assigned. The same geometry factor applies to conductivity only if the conduction operator,phase coefficients,saturation and boundary model actually match. Solid-particle diffusion remains a separate physical process.

The tortuosity convention and image-based steady transport approach follow [Cooper et al.2016](https://doi.org/10.1016/j.softx.2016.09.002) and [TauFactor2](https://doi.org/10.21105/joss.05358). The implementation is a small independently tested finite-volume routine,not a claim to have executed TauFactor or copied its solver.

## Phase-field and electrode-performance interfaces

\[
\partial_t c=\nabla\cdot[M(c,\eta,T)\nabla\mu_{\rm chem}],\qquad
\partial_t\eta=-L_\eta\,\delta F/\delta\eta.
\]

These equations require free energy,mobility,elasticity,phase/interface kinetics,BC and uncertainty. They define an interface,not a solved material model. Rate capability additionally requires electrolyte/electronic potential,charge-transfer and cell constraints. A pore factor alone does not predict capacity,voltage,cycle life or structural stability. Variational chemical/phase coupling is motivated by [Bazant2017](https://doi.org/10.1039/C7FD00037E) and [Ferguson–Bazant](https://arxiv.org/abs/1204.2934);all missing parameters remain explicit.

No experimentally matched cross-scale training tuple is created. The NLR geometry cases are conditional single-sample scenarios;the independent Li2MnSiO4 atomic audit is not an atomistic match to NMC532 imaging.
