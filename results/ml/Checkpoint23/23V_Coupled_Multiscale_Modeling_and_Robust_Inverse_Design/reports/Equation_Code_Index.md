# Equation, code and evidence index
Use the equation number to find the derivation in [the guide](Physics_Equations_and_Sources.md). The last column identifies the numerical test or the boundary of application. Line numbers mark the entry point in this release. The underlying electronic solver and the ASE integrator are external engines.
[Copyable references](Physics_References.txt) · [BibTeX](Physics_References.bib) · [LaTeX](Physics_Equations.tex)

| Eq. | Quantity | Entry point | Evidence | Scope |
|---:|---|---|---|---|
| 1 | Mass balance in the active solid | [fields/hybrid.recover L105](../src/cathode_transport/fields/hybrid.py#L105) | [Directional_Qualification](../data/Directional_Qualification.csv) | Local outward currents |
| 2 | Linear perturbation used for design | [coupled/transport.pulse L53](../src/cathode_transport/coupled/transport.py#L53) | [Uptake_Audit](../data/Uptake_Audit.csv) | Linear susceptibility closure |
| 3 | Length and time scales | [fields/contract.nondimensional L22](../src/cathode_transport/fields/contract.py#L22) | [Candidate_Robustness_Table](../data/Candidate_Robustness_Table.csv) | Keep length and reference coefficients matched |
| 4 | Rotate the principal transport tensor | [fields/contract.tensors L40](../src/cathode_transport/fields/contract.py#L40) | [Apparent_Dirichlet_Tensor](../data/Apparent_Dirichlet_Tensor.csv) | Columns are physical axes |
| 5 | Normal exchange with a common boundary trace | [design/reference.check L48](../src/cathode_transport/design/reference.py#L48) | [Switch_Bracket](../data/Switch_Bracket.csv) | Half the contact jump on each side |
| 6 | Tangential sheet and junction conservation | [design/reference.system L18](../src/cathode_transport/design/reference.py#L18) | [Candidate_Robustness_Table](../data/Candidate_Robustness_Table.csv) | Joined massless sheet |
| 7 | Six half-face currents in a cubic cell | [fields/hybrid.__init__ L29](../src/cathode_transport/fields/hybrid.py#L29) | [Directional_Qualification](../data/Directional_Qualification.csv) | Project stencil |
| 8 | Half-resistance and cell conservation | [fields/hybrid.recover L105](../src/cathode_transport/fields/hybrid.py#L105) | [Release_Qualification](../data/Release_Qualification.csv) | Condensed balance |
| 9 | Outputs under two separate loadings | [coupled/transport.tensor L44](../src/cathode_transport/coupled/transport.py#L44) | [Apparent_Dirichlet_Tensor](../data/Apparent_Dirichlet_Tensor.csv) | Affine and cap loadings distinct |
| 10 | A finite reservoir exchange rate | [design/reference.system L18](../src/cathode_transport/design/reference.py#L18) | [Release_History](../data/Release_History.csv) | Accessible Robin faces |
| 11 | Response and heterogeneity | [coupled/transport.pulse L53](../src/cathode_transport/coupled/transport.py#L53) | [Uptake_Audit](../data/Uptake_Audit.csv) | Time interpolation and spread |
| 12 | Registered screening utility | [prospective.utility L15](../scripts/prospective.py#L15) | [BO_Reference](../data/BO_Reference.csv) | Registered preference weights |
| 13 | Kohn–Sham forces and local curvature | [qe.scf L37](../scripts/qe.py#L37) | [Stoichiometric_Response](../data/Stoichiometric_Response.csv) | QE supplies the self-consistent orbitals and forces |
| 14 | From path forces to a candidate saddle | [pathway.path_input L2](../scripts/pathway.py#L2) | [CI5](../data/CI5.csv) | neb.x supplies the projected forces |
| 15 | Electron-density redistribution | [charge.density L4](../scripts/charge.py#L4) | [Vacancy_Charge](../data/Vacancy_Charge.csv) | Valence density only |
| 16 | Fixed-volume molecular dynamics | [dynamics.series L47](../scripts/dynamics.py#L47) | [MD_Trajectory_Manifest](../data/MD_Trajectory_Manifest.csv) | ASE integrates the equations |
| 17 | Tracer tensor and collective correlations | [design/kinetic.tensors L12](../src/cathode_transport/design/kinetic.py#L12) | [MSD_Tensors](../data/MSD_Tensors.csv) | Finite lags only |
| 18 | Chemical transport and zero-count limit | [trajectory.diagnostic L28](../scripts/trajectory.py#L28) | [MD_Exposure](../data/MD_Exposure.csv) | Zero-count diagnostic only. Chemical identity is a transfer gate |
| 19 | Shared saddle and detailed balance | [network.links L70](../scripts/network.py#L70) | [Rate_Scenarios](../data/Rate_Scenarios.csv) | Common attempt frequency assumption |
| 20 | Residence-time sampling | [network.simulate L7](../scripts/network.py#L7) | [KMC_Replicas](../data/KMC_Replicas.csv) | Uniform eligible edge rates |
| 21 | Sensitivity of a candidate jump | [network.campaign L52](../scripts/network.py#L52) | [KMC_Correlation](../data/KMC_Correlation.csv) | Conditional vacancy fraction uses all other sites |
| 22 | Regular-solution energy density | [coupled/phase.evolve L13](../src/cathode_transport/coupled/phase.py#L13) | [Phase_Field_History](../data/Phase_Field_History.csv) | Reduced energy functional |
| 23 | Scaled variational potential | [coupled/phase.evolve L13](../src/cathode_transport/coupled/phase.py#L13) | [Phase_Field_Simulation_Manifest](../data/Phase_Field_Simulation_Manifest.csv) | Single-crystal priors |
| 24 | Conserved periodic evolution | [coupled/phase.evolve L13](../src/cathode_transport/coupled/phase.py#L13) | [Phase_Field_Convergence](../data/Phase_Field_Convergence.csv) | Dissipation and conservation |
| 25 | Fourier update at each wave vector | [coupled/phase.evolve L13](../src/cathode_transport/coupled/phase.py#L13) | [Phase_Field_History](../data/Phase_Field_History.csv) | Spectral step for uniform mobility |
| 26 | Cell-average transfer at a fixed time | [coupled/phase.block L41](../src/cathode_transport/coupled/phase.py#L41) | [Coupled_Probe](../data/Coupled_Probe.csv) | Cell-average restriction |
| 27 | Two deliberately different probe laws | [coupling.probe L5](../scripts/coupling.py#L5) | [Probe_Admission](../data/Probe_Admission.csv) | Two assumed coefficient laws |
| 28 | Temperature interpolation by direction | [experiment.measure L19](../scripts/experiment.py#L19) | [Tracer_Holdout](../data/Tracer_Holdout.csv) | Retrospective temperature interpolation |
| 29 | Two maintained faces of a slab | [experiment.slab L8](../scripts/experiment.py#L8) | [Tracer_Slab](../data/Tracer_Slab.csv) | Fixed-face isotopic slab |
| 30 | Two aligned blocks with perfect contact | [experiment.measure L19](../scripts/experiment.py#L19) | [Tracer_3D](../data/Tracer_3D.csv) | Series and parallel check |
| 31 | Residual transfer between grids | [fit.evaluate L47](../scripts/fit.py#L47) | [Model_Comparison_Table](../data/Model_Comparison_Table.csv) | Fine-grid minus coarse-grid label |
| 32 | Parent-level calibration | [fit.score L39](../scripts/fit.py#L39) | [Predictions](../data/Predictions.csv) | Marginal numerical uncertainty only |
| 33 | Expected improvement for maximization | [prospective.pick L39](../scripts/prospective.py#L39) | [Bayesian_Optimization_History](../data/Bayesian_Optimization_History.csv) | Conditional score maximization |
