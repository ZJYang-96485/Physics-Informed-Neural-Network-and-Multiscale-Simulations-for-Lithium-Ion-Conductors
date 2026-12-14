# What actually passed between methods

The [transfer manifest](../data/Multiscale_Parameter_Transfer_Manifest.csv) gives the unit, state, admission decision and missing validation for each handoff. The [physics guide](Physics_Equations_and_Sources.pdf) specifies 33 numbered equations. [Copyable citations](Physics_References.txt), [BibTeX](Physics_References.bib), [LaTeX](Physics_Equations.tex) and [implementation entries](Equation_Code_Index.md) use the same numbering conventions.

## State-matched connections

**LiCoO₂ at x = 0.75.** The relaxed initial structure seeds the potential check and repeated MD cell. The identical five images give a direct energy comparison. The climbing barrier, endpoint difference and displacement enter the reversible rate scenarios. Simulated equal-rate vacancy exchanges supply a dimensionless correlation correction. The defect ordering, collective correlations, thermodynamic factor and attempt frequencies remain open. No rate scenario populates the chemical tensor in the transport solver.

**Near-stoichiometric LiCoO₂.** A separate branch takes the two measured tracer directions at 673.15 K from [Uxa et al., Table 2](https://doi.org/10.1021/acs.chemmater.3c00359). This supplies the actual input tensor for a slab calculation and a 3D two-block control. Each different temperature has only one measured direction. Blank components in the [tensor table](../data/Diffusion_Tensor_Registry.csv) denote missing values. Basal equality follows from the crystal model. Rotating and combining two blocks checks the mapping to the continuum. The source did not measure the simulated laminate.

**LiFePO₄.** Thermodynamic priors enter a periodic conserved phase field. Cell-average restriction transfers nine states per case. A distinct linear probe reads the frozen concentration, the chosen crystal frame and a specified coefficient law. No extra current feeds back into the phase evolution. A correction learned on a particle solver raises the error on the first withheld phase series. Learning within the phase simulations reduces it on six further initializations. See [phase transfer](Phase_Field_Evolution_and_Transport_Report.md).

**NMC811-inspired particles.** Grain frames and contacts set bulk tensors and boundary equations. The coarse field and grain descriptors enter the predictors. High-resolution labels come from independently solved grids. In the acquisition study, proposals determine which simulations run. Adding the 126 new references to the learning set reduces error on 80 new parents. No LiCoO₂ fit and no LiFePO₄ clock are used. The [broader material register](../data/Material_Registry.csv) records other possible links and their present limits.

## Engineering inverse calculation

For a particle with bounding length $L$, the specified dimensionless response $t^*_{80}$ requires the following joint scales to reach 80% of a small concentration step at $t_g = 900$ s.

$$
D_{0,\mathrm{req}}=\frac{t_{80}^* L^2}{t_g},\qquad
k_s=\mathrm{Bi}\frac{D_{0,\mathrm{req}}}{L},\qquad
R_n=\frac{\beta L}{D_{0,\mathrm{req}}},\qquad
P=\tau D_{0,\mathrm{req}} L.
$$

These are algebraic inversions of equations 3, 5, 6 and 10. Keep anisotropy, geometry, normal exchange, sheet conductance and surface Biot number fixed in dimensionless form. For U12 at 4 μm, $t_{80}^*=0.302944$ gives $D_{0,\mathrm{req}}\approx5.39\times10^{-15}$ m² s⁻¹, $k_s\approx1.35\times10^{-9}$ m s⁻¹, $R_n\approx4.46\times10^7$ s m⁻¹ and $P\approx6.46\times10^{-23}$ m³ s⁻¹. Raising $D_0$ while fixing the other dimensional parameters changes the dimensionless problem and demands a new solve. These are required values under joint scaling. No dimensional coefficient has been measured for this synthetic particle.

The [nominal requirements](../data/Engineering_Requirements.csv) use the finest uptake tests. [Joint requirements](../data/Joint_Time_Audit.csv) give coarser matched perturbations with flags. These scenarios are distinct from the tracer experiment. Particle uptake here is an integrated solid inventory response. A full-cell prediction needs electrode geometry, electrolyte and electronic transport, reactions, thermal conditions, capacity balance and degradation evidence.

## Reasons for keeping errors separate

A grid change measures numerical sensitivity. The paired parent bootstrap measures test-set variation at fixed training. A spread across synthetic parameter combinations expresses dependence on the chosen ranges. Tracer uncertainty reflects the paper's reported measurement errors under the stated propagation model. Excluding a solver failure can select an easier subpopulation. Adding these different quantities as if independent Gaussian errors would misstate physical uncertainty.
