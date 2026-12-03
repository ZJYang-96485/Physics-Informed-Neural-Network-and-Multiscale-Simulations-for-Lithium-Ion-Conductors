# Checkpoint22B — Phase-field input/output specification

**No PFM solver was built.** The interface specifies required quantities and units,and prevents missing parameters from being silently supplied by equations. See `PFM_interface_v1.json` and `PFM_parameter_registry_v1.csv`.

## State,free energy and governing equations

Use molar concentration c[mol/m³],a declared dimensionless phase order parameter eta,physical temperature T[K] and elastic displacement. A representative free energy is

\[
F=\int_V\left[f_{\rm chem}(c,\eta,T)
+\frac{\kappa_c}{2}|\nabla c|^2
+\frac{\kappa_\eta}{2}|\nabla\eta|^2
+\frac12(\varepsilon-\varepsilon^0):\mathsf C:(\varepsilon-\varepsilon^0)\right]dV
+F_{\rm surface}.
\]

F has units J and local density J/m³. Define

\[
\mu_{\rm chem}=\frac{\delta F}{\delta c},\quad
\mathbf j=-\mathbf M\nabla\mu_{\rm chem},\quad
\partial_t c=\nabla\cdot(\mathbf M\nabla\mu_{\rm chem}),\quad
\partial_t\eta=-L_\eta\frac{\delta F}{\delta\eta}.
\]

mu_chem is J/mol,M is mol²/(J·m·s),j is mol/(m²·s),and L_eta is m³/(J·s). The concentration gradient coefficient kappa_c is J·m⁵/mol²;the dimensionless order-parameter gradient coefficient kappa_eta is J/m. Elastic C is Pa and eigenstrain is dimensionless. If dimensionless filling is used instead of molar concentration,the free-energy derivatives,mobility and gradient coefficients must all be transformed with the site density;do not retain these molar units unchanged.

Mechanical equilibrium requires div(stress)=0 with specified tractions/displacements. Grain/phase indicator sets need their own constraints,interpolation and interfacial energies;eta is not automatically a grain-orientation field. A separate damage variable and irreversibility law would be needed for a fracture PFM;no crack dynamics is implied by the concentration/phase equations above.

For a closed isothermal system with compatible no-flux/no-work boundaries,M positive semidefinite and L_eta nonnegative:

\[
\frac{dF}{dt}=-\int_V[\nabla\mu_{\rm chem}\cdot\mathbf M\nabla\mu_{\rm chem}
+L_\eta(\delta F/\delta\eta)^2]dV\le0.
\]

Driven intercalation introduces reaction flux,electrical/chemical work and current/potential constraints;the closed-system energy-decay test is not blindly applied to a driven cell. The framework follows variational electrochemical phase-field principles in [Bazant2017](https://doi.org/10.1039/C7FD00037E) and [Ferguson–Bazant](https://arxiv.org/abs/1204.2934).

## Transport parameter interface

For a consistent single-carrier molar convention,M=c D_sigma/(R T) may be used only after charge-current normalization and thermodynamic/electronic conditions are verified. Electrical mobility mu_charge=|q|D_sigma/(kBT) is a different quantity with different units. Chemical diffusion is M times the local chemical-potential derivative in a suitable single-phase scalar limit;phase coexistence/gradient terms require the full chemical-potential formulation.

DFT can inform energies,elasticity,eigenstrain and selected interface energetics after finite-temperature/configurational treatment. Validated KMC/MD can inform specific transport and interface kinetics. Experiments constrain phase equilibria,reaction kinetics,thermodynamic factors,mechanics and uncertainty. Registered imaging supplies geometry/orientation/evolution evidence at its resolution. None of those inputs is currently accepted merely from a source citation.

## Boundary conditions and outputs

Specify particle surface reaction flux(or prescribed chemical potential),wetting/natural gradient BC,mechanical constraints,GB partition/transfer and temperature. Couple electrolyte/electronic fields only through charge/mass-conserving interface laws. CBD/pore diffusion belongs to the electrode electrolyte domain and is not a local solid PFM mobility.

Outputs would include c(x,t),phase order,stress/strain and any separately modeled geometry evolution. A subsequent electrode model additionally needs phase-specific conduction,interfacial reaction,electrolyte thermodynamics and applied current/potential. Rate capability/capacity or structural stability cannot be obtained from a standalone normalized pore factor.

## Readiness and validation requirements

Material free-energy functions,gradient coefficients,matched transport tensors,GB/reaction parameters,elasticity,eigenstrain,T/SOC dependence and parameter uncertainty are missing. The398nm CT grid cannot directly resolve nanometer GB or diffuse-interface widths. Numerical interface width must be linked to measured/DFT interface energy with a documented scaling/mesh choice,not chosen as a material value for convenience.

Before a future solver is promoted,verify concentration conservation,closed-system free-energy dissipation,known equilibria,analytic diffusion/anisotropy limits,interface partition/flux balance,mechanical conditions,mesh/time convergence and an independent experiment. This checkpoint verifies dimensional consistency and scale contracts;it reports no phase-field trajectory or predicted stability.
