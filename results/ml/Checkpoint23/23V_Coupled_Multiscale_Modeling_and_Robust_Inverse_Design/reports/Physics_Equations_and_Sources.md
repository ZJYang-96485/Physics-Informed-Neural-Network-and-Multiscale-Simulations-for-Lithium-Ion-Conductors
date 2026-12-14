# Physics equations and sources

Checkpoint 23V, cathode transport and microstructure design. Each section identifies the implementation and the scope of the calculation.

## Driving forces and conservation

What the continuum calculation predicts

Implementation in transport.py  ·  fields/contract.py  ·  fields/hybrid.py

### 1. Mass balance in the active solid

$$
\partial_t C+\nabla\!\cdot{\bf J}=0,\qquad {\bf J}=-{\bf M}\nabla\mu\tag{1}
$$

C is lithium content in mol m⁻³, J is outward-positive molar flux in mol m⁻² s⁻¹, and μ is chemical potential in J mol⁻¹. With this convention M has units mol² J⁻¹ m⁻¹ s⁻¹. There is no volumetric source in the design tests.

[1, 2] Continuity and linear response

### 2. Linear perturbation used for design

$$
u=\frac{C-C_0}{\Delta C},\quad \hat\mu=u,\quad {\bf j}=\frac{L{\bf J}}{D_0\Delta C}=-{\bf D}^{*}\nabla_* u\tag{2}
$$

The response assumes constant local susceptibility. Reduced potential and uptake fraction coincide only for this closure. Stored μ in the design fields is a normalized variable. Absolute voltage, electrolyte limitation, stress and state-dependent activity remain outside this solve.

Project closure · fields/hybrid.py, Hybrid.recover

### 3. Length and time scales

$$
{\bf x}_*={\bf x}/L,\quad t_*={D_0t}/{L^2},\quad {\bf D}^*={\bf D}/{D_0},\quad t_{80}=t^*_{80}L^2/D_0\tag{3}
$$

L is the bounding-box length in m. D₀ is the reference diffusivity in m² s⁻¹. All normalizations require the same state and observable. A 4 μm box alone cannot convert a synthetic clock to seconds. G is dimensionless conductance across the box under a unit drop.

[1] Scaling by substitution · fields/contract.py, nondimensional

## Crystal axes and interfaces

How orientation and boundary properties enter

Implementation in coupled/transport.py  ·  design/reference.py  ·  fields/hybrid.py

### 4. Rotate the principal transport tensor

$$
{\bf D}_g^*={\bf R}_g\,{\rm diag}(d_a,d_b,d_c)\,{\bf R}_g^{T}\tag{4}
$$

Columns of R are crystal axes in the laboratory. Basal transport uses (1, 1, 1/r). Channel transport uses (1/r, 1, 1/r). The baseline ratio r = 8 is a hypothetical contrast. Surface orientation and fast-axis connectivity can both change the result.

[2] Tensor transformation · project contrast and frame conventions

### 5. Normal exchange with a common boundary trace

$$
\beta=\frac{R_nD_0}{L},\qquad j_{g\to b}=\frac{2}{\beta}\,(u_g^{\rm wall}-z_b)\tag{5}
$$

Rₙ is the total contact resistance in s m⁻¹. Each side contributes half. The trace z is common to both sides, and β = 0 imposes continuity. Both currents may feed a conducting sheet. This is a linear interfacial model with unit partition ratio.

Project interface law · design/reference.py, check

### 6. Tangential sheet and junction conservation

$$
P=\delta D_{\parallel},\quad \tau=\frac{P}{D_0 L},\quad {\bf j}_s=-\tau\nabla_s z,\quad \nabla_s\!\cdot{\bf j}_s=\sum_g j_{g\to b}\tag{6}
$$

P has units m³ s⁻¹. The sheet has no storage. Interfaces sharing an edge are joined by a mass-conserving node. Normal resistance and tangential sheet conductance are independent inputs. Neither follows from an EBSD angle alone.

[3] Fast boundary concept · joined discrete network developed for this project

## The implemented flux solver

A reproducible definition of every current

Implementation in fields/hybrid.py  ·  design/reference.py  ·  design/delta.py

### 7. Six half-face currents in a cubic cell

$$
{\bf H}=h[{\bf B}{\bf D}^*{\bf B}^{T}+|{\bf B}|\,{\rm diag}(D^*_{ii})|{\bf B}|^{T}]\tag{7}
$$

B has six signed Cartesian unit rows. h = 1/n. For an axis-aligned tensor the opposite entries cancel and H becomes diagonal with entries 2hDᵢᵢ. This local matrix and the corner checks are project choices. The hybrid framework motivates the use of shared face unknowns.

[4] Method family · Hybrid.__init__ gives this exact stencil

### 8. Half-resistance and cell conservation

$$
{\bf q}=[{\bf H}^{-1}+{\rm diag}(\beta_f/2h^2)]^{-1}(u{\bf 1}-{\bf z}),\quad \sum_f q_f+\frac{h^3(u-u^o)}{\Delta t_*}=0\tag{8}
$$

Each q is an integrated outward current. Pairwise tangential flux is 2τ(zᵢ − zⱼ)/m for m facets meeting at an edge. This follows by eliminating the common edge value. The steady solve drops storage. The implicit transient uses the previous cell value uᵒ.

Project derivation · Hybrid.rhs, Hybrid.recover and reference.system

### 9. Outputs under two separate loadings

$$
{\bf j}_{\rm cell}={\bf B}^T{\bf q}/(2h^2),\quad G_i=\frac{Q_{\rm in}+Q_{\rm out}}{2},\quad K_{ij}^{D}={\bf z}_i^T{\bf A}{\bf z}_j\tag{9}
$$

G uses two driven caps and insulated sides. Kᴰ is an apparent energy tensor for affine values on all boundary faces. A is the condensed steady face matrix. Both use unit box volume. The two experiments have different boundary restrictions and need not yield equal diagonal values.

Project definitions · transport.steady and transport.tensor

## Exchange, uptake and design

How a promising particle is selected

Implementation in coupled/transport.py  ·  scripts/robust.py  ·  scripts/prospective.py

### 10. A finite reservoir exchange rate

$$
j_{\rm out}={\rm Bi}\,w\,(z-u_{\rm bath}),\quad {\rm Bi}=k_sL/D_0,\quad \bar u=\sum_i V_i u_i/\sum_i V_i\tag{10}
$$

kₛ is a surface exchange velocity in m s⁻¹. The accessibility weight w ranges from zero to one. Only connected exposed surfaces exchange. The bath steps from zero to one for uptake, then back to zero for release. This does not model electrolyte migration or electrode voltage.

[1] Robin boundary condition · reference.system and transport.pulse

### 11. Response and heterogeneity

$$
t^*_{80}=\inf\{t_*:\bar u\geq0.8\},\quad \sigma_{\max}=\max_{t_*}\sqrt{\langle(u-\bar u)^2\rangle_V}\tag{11}
$$

Interpolate between recorded means. The release criterion is 20% of inventory at reversal. A hotspot is the upper decile of cell flux magnitudes. The flux share sums magnitudes over that set. It is a localization diagnostic and does not represent a partition of through-current.

Project metrics · Qualification tables retain local balance and grid tests

### 12. Registered screening utility

$$
S=\frac{1}{2}(G_{1}+G_{3}-t^*_{80}-\sigma_{\max})+0.3(\phi-0.78)\tag{12}
$$

G₁ and G₃ are computed at nominal and triple normal resistance. The active fraction is φ. Weights encode one project preference. Pareto dominance separately uses high G₁, G₃ and φ, low uptake time and low peak heterogeneity. Manufacturing feasibility remains unresolved.

Project decision rule · logs/Search_Registration.json

## Electronic structure and migration

Which atomistic quantities can inform a jump rate

Implementation in scripts/qe.py  ·  vacancy.py  ·  pathway.py  ·  sensitivity.py  ·  charge.py

### 13. Kohn–Sham forces and local curvature

$$
\hat H_{\rm KS}\psi_i=\epsilon_i\hat S\psi_i,\quad {\bf F}_a=-\partial E/\partial{\bf R}_a,\quad K_\alpha\simeq-F_\alpha(\delta)/\delta\tag{13}
$$

Quantum ESPRESSO uses PBE and pseudopotentials with an overlap operator. Forces use eV Å⁻¹ and curvature uses eV Å⁻². Small displacements of stoichiometric LiCoO₂ probe stiffness. The vacancy path has a different Li fraction, 0.75.

[5–7, 23, 24] PWscf · Pseudopotential_Registry.csv records files and hashes

### 14. From path forces to a candidate saddle

$$
{\bf F}^{\rm NEB}_i=-\nabla E_i|_\perp+{\bf F}^{s}_{i,\parallel},\quad {\bf F}^{\rm CI}_i=-\nabla E_i+2(\nabla E_i\cdot\hat t_i)\hat t_i\tag{14}
$$

Ordinary images use the spring force parallel to the path. The climbing image reverses the physical force along the unit tangent. The directional estimate is E‡ − Eᵢ in eV per event. Endpoint relaxation, path residual, electronic settings and alternative paths require separate checks.

[7–9, 26] CI-NEB and lattice constants · project vacancy ordering

### 15. Electron-density redistribution

$$
\rho({\bf r})=\sum_{\bf G}\rho_{\bf G}e^{i{\bf G}\cdot{\bf r}},\qquad N_{\Delta}=\frac{1}{2}\int|\rho_2-\rho_1|\,dV\tag{15}
$$

Use the same cell, valence count, grid and settings for each subtraction. Convert bohr⁻³ to Å⁻³ and check the density integral. NΔ includes density moving with nuclei. This quantity cannot establish a transported ionic charge or a diffusion coefficient.

[7] QE charge-density.dat · project Fourier and quadrature checks

## Motion, residence and transport

Why a trajectory alone cannot give a reliable diffusivity

Implementation in scripts/dynamics.py  ·  scripts/trajectory.py  ·  scripts/network.py

### 16. Fixed-volume molecular dynamics

$$
m_i\ddot{\bf r}_i=-\nabla_i E_{\rm ML},\qquad {\bf v}_{n+1}={\bf v}_n+\frac{\Delta t}{2}({\bf a}_n+{\bf a}_{n+1})\tag{16}
$$

CHGNet provides the forces. Langevin thermalization precedes a velocity-Verlet production segment at fixed total energy. Periodic displacements are unwrapped in fractional coordinates. Subtract host center-of-mass displacement before evaluating Li displacements.

[10, 11, 25] CHGNet, ASE and thermal context · exact model hash in MD_environment.json

### 17. Tracer tensor and collective correlations

$$
D^{\rm tr}_{ij}=\lim_{t\to\infty}\frac{\langle\Delta r_i\Delta r_j\rangle}{2t},\quad D^{\rm coll}_{ij}=\lim_{t\to\infty}\frac{\langle\sum_a\Delta r_{ai}\sum_b\Delta r_{bj}\rangle}{2Nt}\tag{17}
$$

Average tracer motion over Li and time origins, preserving replica identity. Multiply Å² ps⁻¹ by 10⁻⁸ for m² s⁻¹. Require independent site changes, stable late-window slopes and phase integrity. Correlated time origins cannot create additional independent replicas.

[2, 12] Long-time Einstein relations · trajectory.py

### 18. Chemical transport and zero-count limit

$$
D_{\rm chem}=D_{\rm coll}\frac{\partial\ln a}{\partial\ln C},\qquad \lambda_{95}(N_{\rm hop}=0)=\frac{-\ln(0.05)}{\sum_r N_r t_r}\tag{18}
$$

The first identity assumes a single, isothermal, locally equilibrated mobile component and a fixed host. The activity derivative and cross terms are missing. The Poisson expression is an exposure diagnostic under independent constant rates. It does not bound correlated diffusivity.

[2] Thermodynamic factor · zero-count formula follows from P(0) = exp(−λ exposure)

## Transition rates and lattice kinetics

A conditional bridge from a barrier to event statistics

Implementation in scripts/network.py  ·  Migration_Path_Registry.csv

### 19. Shared saddle and detailed balance

$$
k_{ij}=\nu e^{-(E^\ddagger-E_i)/k_BT},\qquad \frac{k_{ij}}{k_{ji}}=e^{-(E_j-E_i)/k_BT}\tag{19}
$$

The common saddle and attempt frequency give forward and reverse rates in s⁻¹. Use kB = 8.617333262 × 10⁻⁵ eV K⁻¹. Prefactors and defect ordering are assumptions. No vibrational determinant or activation entropy is measured here.

[8, 13] Activated hopping · equal prefactors are an explicit restriction

### 20. Residence-time sampling

$$
K=\sum_{e\in{\cal A}} k_e,\qquad \Delta t=-\ln U/K,\qquad {\Pr}(e)=k_e/K\tag{20}
$$

Enumerate allowed Li-to-vacancy moves. U is uniform on (0, 1). Update particle and vacancy identities, wrapped sites and unwrapped displacements. The periodic triangular graph spans the basal plane. There are no interlayer events in this model.

[14] Continuous-time stochastic simulation · project exclusion lattice

### 21. Sensitivity of a candidate jump

$$
\partial\ln k/\partial E_a=-1/(k_BT),\quad D^{(0)}_{\rm 2D}=za^2 k p_v/4\tag{21}
$$

The independent-hop reference assumes z = 6 equivalent neighbors, step length a, vacancy probability pᵥ and an isotropic in-plane random walk. Exclusion and backtracking alter the tracer result. The single ordered-cell path cannot establish a distribution of local barriers.

[2, 8] Reference random walk derived from mean-squared displacement

## Phase separation in LiFePO₄

An isothermal closed system at a prescribed mean filling

Implementation in coupled/phase.py  ·  scripts/evolution.py  ·  sources/lfp_literature_priors.csv

### 22. Regular-solution energy density

$$
f(c)=\rho_s[k_BT(c\ln c+(1-c)\ln(1-c))+\Omega c(1-c)]+\frac{1}{2}\nabla c\cdot{\boldsymbol{\kappa}}\nabla c\tag{22}
$$

c is a dimensionless Li site fraction. Convert Ω = 0.115 eV per site to joules here. Site density is 4/(291.76 Å³). The gradient coefficient is 5.02 × 10⁻¹⁰ J m⁻¹. The baseline uses fitted priors. Coherency elasticity, surface reactions and grain growth are absent.

[15–17] Regular solution and gradient penalty · unit-cell normalization

### 23. Scaled variational potential

$$
\theta=k_BT/\Omega,\quad \kappa_i^*=\kappa_i/(\rho_s\Omega L^2),\quad \mu^*=\theta\ln\frac{c}{1-c}+1-2c-\sum_i\kappa_i^*\partial_i^2 c\tag{23}
$$

Derivatives are with respect to x/L. μ* is scaled by Ω per site. At 300 K and L = 30 nm the baseline has θ = 0.22480 and κ* = 0.0022081. The anisotropic penalty and mobility ratios are sensitivity cases. The literature fit does not calibrate this reduced model.

[15, 16] Variation for uniform diagonal gradient coefficients

### 24. Conserved periodic evolution

$$
\partial_s c=\nabla_*\cdot({\bf M}^*\nabla_*\mu^*),\quad \frac{dF^*}{ds}=-\int\nabla_*\mu^*\cdot{\bf M}^*\nabla_*\mu^*\,dV_*\leq 0\tag{24}
$$

The positive constant mobility is normalized to its fast direction. Periodicity cancels the net boundary flux. s is a separate scaled evolution time. Every step is checked for mass, bounds and energy. This concentration field is a conserved order parameter.

[15, 16] Dissipation by integration by parts · phase.evolve

## From phase fields to flux

What crosses the model boundary

Implementation in coupled/phase.py  ·  scripts/coupling.py  ·  scripts/probe_fine.py

### 25. Fourier update at each wave vector

$$
\hat c^{n+1}=\frac{\hat c^n-\Delta s\,m\,\widehat{(g(c^n)-b c^n)}}{1+\Delta s\,m(K+b)},\quad m=\sum_i M_i^*k_i^2,\quad K=\sum_i\kappa_i^*k_i^2\tag{25}
$$

g is the homogeneous part of μ*. The stabilizing split uses b = 3. The zero mode is unchanged. A positive time step does not guarantee bounds for a logarithmic potential. Failed steps are excluded and the calculation repeated on a smaller step.

[18] Stabilized semi-implicit family · explicit project update

### 26. Cell-average transfer at a fixed time

$$
\bar c_B=\frac{\sum_{i\in B}V_i c_i}{\sum_{i\in B}V_i},\qquad \sum_B V_B\bar c_B=\sum_i V_i c_i\tag{26}
$$

Blocks of the 48³ concentration field feed the transport grid. Each block volume is represented exactly. The c > 0.5 interface is diagnostic. The probe reads a continuous coefficient within a single crystal. Coefficient indices have no grain resistance.

Project conservative restriction · phase.block

### 27. Two deliberately different probe laws

$$
a_v=0.1+0.9(1-\bar c),\quad a_m=0.1+3.6\bar c(1-\bar c),\quad {\bf D}_p^*=a\,{\rm diag}(1/8,1,1/8)\tag{27}
$$

Permute the fast axis when the crystal rotates. At each frozen state, drive a separate linear probe with unit potential difference. It never updates the conserved field. The law choice tests sensitivity. The two clocks remain independent.

Project one-way coupling · neither coefficient law is a measurement

## A measurement-linked tracer test

What a 900 s comparison can establish

Implementation in scripts/experiment.py  ·  Tracer_Allocation.csv  ·  Tracer_3D.csv

### 28. Temperature interpolation by direction

$$
\ln D_j=\ln D_{0j}-E_j/(k_BT),\qquad \min_b\sum_i[(\ln D_i-{\bf x}_i^T b)/(\delta D_i/D_i)]^2\tag{28}
$$

Use seven near-stoichiometric single-crystal tracer measurements. Omit 573.15 K in the basal plane and 773.15 K along c. Quoted relative errors serve as log-scale weights. Same-publication checks address interpolation only.

[19] Table 2 · SIMS data, weighted fit by project

### 29. Two maintained faces of a slab

$$
\frac{M(t)}{M_\infty}=1-\frac{8}{\pi^2}\sum_{m=0}^{\infty}\frac{\exp[-(2m+1)^2\pi^2 D t/L^2]}{(2m+1)^2}\tag{29}
$$

L is the full thickness. The slab is initially tracer-free. At short times use 4√(Dt/πL²). Setting the series to 0.8 gives Dt/L² = 0.141791. The original experiment supplied D, while the constant-face scenario is a separate forward calculation.

[1, 19] Plane sheet · independent tridiagonal finite-volume check

### 30. Two aligned blocks with perfect contact

$$
D_{\rm series}=\frac{2}{1/D_{ab}+1/D_c},\qquad D_{\rm parallel}=\frac{D_{ab}+D_c}{2}\tag{30}
$$

At 673.15 K the tracer inputs are 1.7 × 10⁻¹⁵ and 6.0 × 10⁻²⁰ m² s⁻¹. Equal lengths in series add resistance. Equal parallel areas add currents. The 3D solver recovers these limiting cases. The values cannot be used as room-temperature charging rates.

[19] Directional inputs · project analytical laminate controls

## Prediction and acquisition

How the simulations update the model

Implementation in scripts/fit.py  ·  coupled/grain.py  ·  scripts/prospective.py

### 31. Residual transfer between grids

$$
\hat G_{32}=G_8+\hat f({\bf x}),\quad {\bf w}_\lambda=\arg\min_{\bf w}\{\|{\bf y}-{\bf Xw}\|^2+\lambda\|{\bf w}\|^2\}\tag{31}
$$

The target y is the fine response minus the 8³ response. Ridge uses standardized features and λ = 8 with a free intercept. The Gaussian process uses a Matérn 5/2 kernel, length 4 and diagonal regularization 0.01 on normalized residuals. Direct prediction is a separate baseline.

[20] Regression · measured inputs masked where unavailable

### 32. Parent-level calibration

$$
r_i=|G_i-\hat G_i|,\quad k=\lceil(n+1)(1-\alpha)\rceil,\quad I({\bf x})=[\hat G-r_{(k)},\hat G+r_{(k)}]\tag{32}
$$

Use the 30th smallest absolute error among 32 separate calibration parents for nominal 90% marginal coverage. Exchangeability is required. Mechanism shifts, one-specimen reconstructions and parameter uncertainty are evaluated separately.

[21] Split conformal calibration · fit.score

### 33. Expected improvement for maximization

$$
{\rm EI}=(m-S_{\rm best})\Phi(z)+s\varphi(z),\qquad z=(m-S_{\rm best})/s\tag{33}
$$

m and s are the Gaussian surrogate mean and standard deviation, Φ and φ are the standard normal CDF and density. Hybrid search adds the coarse score to a residual GP. Proposals are written before observations. A separate two-objective area uses (G₃, −t₈₀*) and reference (0, −0.6).

[20, 22] EI · project prospective controls and area definition

## References and reproducible inputs

1. [J. Crank (1975). The Mathematics of Diffusion, 2nd ed., ch. 4. Plane sheets and exchange.](https://people.bath.ac.uk/ensdasr/PAPERS/Crank-The-Mathematics-of-Diffusion.pdf#page=64)

2. [A. Van der Ven et al. (2001). Ionic diffusion with nondilute carriers. Phys. Rev. B 64, 184307.](https://doi.org/10.1103/PhysRevB.64.184307)

3. [J. C. Fisher (1951). Surface and grain-boundary diffusion. J. Appl. Phys. 22, 74–77.](https://doi.org/10.1063/1.1699825)

4. [J. Droniou, R. Eymard, T. Gallouët and R. Herbin. Mimetic and hybrid finite volumes.](https://arxiv.org/abs/0812.2097)

5. [W. Kohn and L. J. Sham (1965). Self-consistent equations. Phys. Rev. 140, A1133.](https://doi.org/10.1103/PhysRev.140.A1133)

6. [J. P. Perdew, K. Burke and M. Ernzerhof (1996). PBE. Phys. Rev. Lett. 77, 3865.](https://doi.org/10.1103/PhysRevLett.77.3865)

7. [Quantum ESPRESSO. neb.x input variables. Run inputs are in electronic/.](https://www.quantum-espresso.org/Doc/INPUT_NEB.html)

8. [A. Van der Ven and G. Ceder (2001). Li migration mechanisms in layered hosts.](https://doi.org/10.1016/S0378-7753(01)00638-3)

9. [G. Henkelman, B. P. Uberuaga and H. Jónsson (2000). Climbing-image NEB. JCP 113, 9901.](https://doi.org/10.1063/1.1329672)

10. [B. Deng et al. (2023). CHGNet. Nat. Mach. Intell. 5, 1031–1041. Weights v0.3.0.](https://doi.org/10.1038/s42256-023-00716-3)

11. [Atomic Simulation Environment. Velocity Verlet, Langevin dynamics and initial conditions.](https://docs.ase-lib.org/ase/md.html)

12. [J. T. Bullerjahn, S. von Bülow and G. Hummer (2020). Diffusion estimates from MD.](https://arxiv.org/abs/2003.09193)

13. [G. H. Vineyard (1957). Frequency factors and isotope effects in solid-state rate processes.](https://doi.org/10.1016/0022-3697(57)90059-8)

14. [D. T. Gillespie (1977). Exact stochastic simulation. J. Phys. Chem. 81, 2340–2361.](https://doi.org/10.1021/j100540a008)

15. [J. W. Cahn and J. E. Hilliard (1958). Interfacial free energy. J. Chem. Phys. 28, 258.](https://doi.org/10.1063/1.1744102)

16. [D. A. Cogswell and M. Z. Bazant (2012). Coherency strain and phase separation in LFP.](https://doi.org/10.1021/nn204177u)

17. [LiFePO₄ unit-cell refinement (2015). Phys. Rev. B 92, 024404, Table I.](https://doi.org/10.1103/PhysRevB.92.024404)

18. [J. Shen and X. Yang (2010). Numerical approximations of Allen–Cahn and Cahn–Hilliard equations.](https://doi.org/10.3934/dcds.2010.28.1669)

19. [D. Uxa et al. (2023). Near-stoichiometric LiCoO₂. Chem. Mater. 35, 3307–3315, Table 2.](https://doi.org/10.1021/acs.chemmater.3c00359)

20. [C. E. Rasmussen and C. K. I. Williams (2006). Gaussian Processes for Machine Learning, ch. 2.](https://gaussianprocess.org/gpml/chapters/RW2.pdf)

21. [A. N. Angelopoulos and S. Bates. A Gentle Introduction to Conformal Prediction.](https://arxiv.org/abs/2107.07511)

22. [D. R. Jones, M. Schonlau and W. J. Welch (1998). Efficient global optimization. J. Global Optim. 13.](https://doi.org/10.1023/A:1008306431147)

23. [Quantum ESPRESSO. PWscf variables, units, convergence and fixed-spin constraints.](https://www.quantum-espresso.org/Doc/INPUT_PW.html)

24. [Materials Cloud. SSSP Precision PBE 1.3.0 archive used in 23J and verified again here.](https://archive.materialscloud.org/records/gvag2-y0636)

25. [Thermal stability of partially delithiated lithium cobalt oxide. Temperature selection context.](https://doi.org/10.1016/j.electacta.2025.147707)

26. [H. J. Orman and P. J. Wiseman (1984). LiCoO₂ neutron refinement. Acta Cryst. C40, 12–14.](https://doi.org/10.1107/S0108270184002833)
