from common import *
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import textwrap
plt.rcParams.update({'pdf.fonttype':42,'mathtext.fontset':'stix','font.family':'DejaVu Sans','axes.unicode_minus':True})
# Each section has its own equation, interpretation and provenance.
PAGES=[
('Driving forces and conservation','What the continuum calculation predicts','transport.py  ·  fields/contract.py  ·  fields/hybrid.py',[
('Mass balance in the active solid',r'\partial_t C+\nabla\!\cdot{\bf J}=0,\qquad {\bf J}=-{\bf M}\nabla\mu',
'C is lithium content in mol m⁻³, J is outward-positive molar flux in mol m⁻² s⁻¹, and μ is chemical potential in J mol⁻¹. With this convention M has units mol² J⁻¹ m⁻¹ s⁻¹. There is no volumetric source in the design tests.','[1, 2] Continuity and linear response'),
('Linear perturbation used for design',r'u=\frac{C-C_0}{\Delta C},\quad \hat\mu=u,\quad {\bf j}=\frac{L{\bf J}}{D_0\Delta C}=-{\bf D}^{*}\nabla_* u',
'The response assumes constant local susceptibility. Reduced potential and uptake fraction coincide only for this closure. Stored μ in the design fields is a normalized variable. Absolute voltage, electrolyte limitation, stress and state-dependent activity remain outside this solve.','Project closure · fields/hybrid.py, Hybrid.recover'),
('Length and time scales',r'{\bf x}_*={\bf x}/L,\quad t_*={D_0t}/{L^2},\quad {\bf D}^*={\bf D}/{D_0},\quad t_{80}=t^*_{80}L^2/D_0',
'L is the bounding-box length in m. D₀ is the reference diffusivity in m² s⁻¹. All normalizations require the same state and observable. A 4 μm box alone cannot convert a synthetic clock to seconds. G is dimensionless conductance across the box under a unit drop.','[1] Scaling by substitution · fields/contract.py, nondimensional')]),
('Crystal axes and interfaces','How orientation and boundary properties enter','coupled/transport.py  ·  design/reference.py  ·  fields/hybrid.py',[
('Rotate the principal transport tensor',r'{\bf D}_g^*={\bf R}_g\,{\rm diag}(d_a,d_b,d_c)\,{\bf R}_g^{T}',
'Columns of R are crystal axes in the laboratory. Basal transport uses (1, 1, 1/r). Channel transport uses (1/r, 1, 1/r). The baseline ratio r = 8 is a hypothetical contrast. Surface orientation and fast-axis connectivity can both change the result.','[2] Tensor transformation · project contrast and frame conventions'),
('Normal exchange with a common boundary trace',r'\beta=\frac{R_nD_0}{L},\qquad j_{g\to b}=\frac{2}{\beta}\,(u_g^{\rm wall}-z_b)',
'Rₙ is the total contact resistance in s m⁻¹. Each side contributes half. The trace z is common to both sides, and β = 0 imposes continuity. Both currents may feed a conducting sheet. This is a linear interfacial model with unit partition ratio.','Project interface law · design/reference.py, check'),
('Tangential sheet and junction conservation',r'P=\delta D_{\parallel},\quad \tau=\frac{P}{D_0 L},\quad {\bf j}_s=-\tau\nabla_s z,\quad \nabla_s\!\cdot{\bf j}_s=\sum_g j_{g\to b}',
'P has units m³ s⁻¹. The sheet has no storage. Interfaces sharing an edge are joined by a mass-conserving node. Normal resistance and tangential sheet conductance are independent inputs. Neither follows from an EBSD angle alone.','[3] Fast boundary concept · joined discrete network developed for this project')]),
('The implemented flux solver','A reproducible definition of every current','fields/hybrid.py  ·  design/reference.py  ·  design/delta.py',[
('Six half-face currents in a cubic cell',r'{\bf H}=h[{\bf B}{\bf D}^*{\bf B}^{T}+|{\bf B}|\,{\rm diag}(D^*_{ii})|{\bf B}|^{T}]',
'B has six signed Cartesian unit rows. h = 1/n. For an axis-aligned tensor the opposite entries cancel and H becomes diagonal with entries 2hDᵢᵢ. This local matrix and the corner checks are project choices. The hybrid framework motivates the use of shared face unknowns.','[4] Method family · Hybrid.__init__ gives this exact stencil'),
('Half-resistance and cell conservation',r'{\bf q}=[{\bf H}^{-1}+{\rm diag}(\beta_f/2h^2)]^{-1}(u{\bf 1}-{\bf z}),\quad \sum_f q_f+\frac{h^3(u-u^o)}{\Delta t_*}=0',
'Each q is an integrated outward current. Pairwise tangential flux is 2τ(zᵢ − zⱼ)/m for m facets meeting at an edge. This follows by eliminating the common edge value. The steady solve drops storage. The implicit transient uses the previous cell value uᵒ.','Project derivation · Hybrid.rhs, Hybrid.recover and reference.system'),
('Outputs under two separate loadings',r'{\bf j}_{\rm cell}={\bf B}^T{\bf q}/(2h^2),\quad G_i=\frac{Q_{\rm in}+Q_{\rm out}}{2},\quad K_{ij}^{D}={\bf z}_i^T{\bf A}{\bf z}_j',
'G uses two driven caps and insulated sides. Kᴰ is an apparent energy tensor for affine values on all boundary faces. A is the condensed steady face matrix. Both use unit box volume. The two experiments have different boundary restrictions and need not yield equal diagonal values.','Project definitions · transport.steady and transport.tensor')]),
('Exchange, uptake and design','How a promising particle is selected','coupled/transport.py  ·  scripts/robust.py  ·  scripts/prospective.py',[
('A finite reservoir exchange rate',r'j_{\rm out}={\rm Bi}\,w\,(z-u_{\rm bath}),\quad {\rm Bi}=k_sL/D_0,\quad \bar u=\sum_i V_i u_i/\sum_i V_i',
'kₛ is a surface exchange velocity in m s⁻¹. The accessibility weight w ranges from zero to one. Only connected exposed surfaces exchange. The bath steps from zero to one for uptake, then back to zero for release. This does not model electrolyte migration or electrode voltage.','[1] Robin boundary condition · reference.system and transport.pulse'),
('Response and heterogeneity',r't^*_{80}=\inf\{t_*:\bar u\geq0.8\},\quad \sigma_{\max}=\max_{t_*}\sqrt{\langle(u-\bar u)^2\rangle_V}',
'Interpolate between recorded means. The release criterion is 20% of inventory at reversal. A hotspot is the upper decile of cell flux magnitudes. The flux share sums magnitudes over that set. It is a localization diagnostic and does not represent a partition of through-current.','Project metrics · Qualification tables retain local balance and grid tests'),
('Registered screening utility',r'S=\tfrac12(G_{1}+G_{3}-t^*_{80}-\sigma_{\max})+0.3(\phi-0.78)',
'G₁ and G₃ are computed at nominal and triple normal resistance. The active fraction is φ. Weights encode one project preference. Pareto dominance separately uses high G₁, G₃ and φ, low uptake time and low peak heterogeneity. Manufacturing feasibility remains unresolved.','Project decision rule · logs/Search_Registration.json')]),
('Electronic structure and migration','Which atomistic quantities can inform a jump rate','scripts/qe.py  ·  vacancy.py  ·  pathway.py  ·  sensitivity.py  ·  charge.py',[
('Kohn–Sham forces and local curvature',r'\hat H_{\rm KS}\psi_i=\epsilon_i\hat S\psi_i,\quad {\bf F}_a=-\partial E/\partial{\bf R}_a,\quad K_\alpha\simeq-F_\alpha(\delta)/\delta',
'Quantum ESPRESSO uses PBE and pseudopotentials with an overlap operator. Forces use eV Å⁻¹ and curvature uses eV Å⁻². Small displacements of stoichiometric LiCoO₂ probe stiffness. The vacancy path has a different Li fraction, 0.75.','[5–7, 23, 24] PWscf · Pseudopotential_Registry.csv records files and hashes'),
('From path forces to a candidate saddle',r'{\bf F}^{\rm NEB}_i=-\nabla E_i|_\perp+{\bf F}^{s}_{i,\parallel},\quad {\bf F}^{\rm CI}_i=-\nabla E_i+2(\nabla E_i\cdot\hat t_i)\hat t_i',
'Ordinary images use the spring force parallel to the path. The climbing image reverses the physical force along the unit tangent. The directional estimate is E‡ − Eᵢ in eV per event. Endpoint relaxation, path residual, electronic settings and alternative paths require separate checks.','[7–9, 26] CI-NEB and lattice constants · project vacancy ordering'),
('Electron-density redistribution',r'\rho({\bf r})=\sum_{\bf G}\rho_{\bf G}e^{i{\bf G}\cdot{\bf r}},\qquad N_{\Delta}=\tfrac12\int|\rho_2-\rho_1|\,dV',
'Use the same cell, valence count, grid and settings for each subtraction. Convert bohr⁻³ to Å⁻³ and check the density integral. NΔ includes density moving with nuclei. This quantity cannot establish a transported ionic charge or a diffusion coefficient.','[7] QE charge-density.dat · project Fourier and quadrature checks')]),
('Motion, residence and transport','Why a trajectory alone cannot give a reliable diffusivity','scripts/dynamics.py  ·  scripts/trajectory.py  ·  scripts/network.py',[
('Fixed-volume molecular dynamics',r'm_i\ddot{\bf r}_i=-\nabla_i E_{\rm ML},\qquad {\bf v}_{n+1}={\bf v}_n+\tfrac{\Delta t}{2}({\bf a}_n+{\bf a}_{n+1})',
'CHGNet provides the forces. Langevin thermalization precedes a velocity-Verlet production segment at fixed total energy. Periodic displacements are unwrapped in fractional coordinates. Subtract host center-of-mass displacement before evaluating Li displacements.','[10, 11, 25] CHGNet, ASE and thermal context · exact model hash in MD_environment.json'),
('Tracer tensor and collective correlations',r'D^{\rm tr}_{ij}=\lim_{t\to\infty}\frac{\langle\Delta r_i\Delta r_j\rangle}{2t},\quad D^{\rm coll}_{ij}=\lim_{t\to\infty}\frac{\langle\sum_a\Delta r_{ai}\sum_b\Delta r_{bj}\rangle}{2Nt}',
'Average tracer motion over Li and time origins, preserving replica identity. Multiply Å² ps⁻¹ by 10⁻⁸ for m² s⁻¹. Require independent site changes, stable late-window slopes and phase integrity. Correlated time origins cannot create additional independent replicas.','[2, 12] Long-time Einstein relations · trajectory.py'),
('Chemical transport and zero-count limit',r'D_{\rm chem}=D_{\rm coll}\frac{\partial\ln a}{\partial\ln C},\qquad \lambda_{95}(N_{\rm hop}=0)=\frac{-\ln(0.05)}{\sum_r N_r t_r}',
'The first identity assumes a single, isothermal, locally equilibrated mobile component and a fixed host. The activity derivative and cross terms are missing. The Poisson expression is an exposure diagnostic under independent constant rates. It does not bound correlated diffusivity.','[2] Thermodynamic factor · zero-count formula follows from P(0) = exp(−λ exposure)')]),
('Transition rates and lattice kinetics','A conditional bridge from a barrier to event statistics','scripts/network.py  ·  Migration_Path_Registry.csv',[
('Shared saddle and detailed balance',r'k_{ij}=\nu e^{-(E^\ddagger-E_i)/k_BT},\qquad \frac{k_{ij}}{k_{ji}}=e^{-(E_j-E_i)/k_BT}',
'The common saddle and attempt frequency give forward and reverse rates in s⁻¹. Use kB = 8.617333262 × 10⁻⁵ eV K⁻¹. Prefactors and defect ordering are assumptions. No vibrational determinant or activation entropy is measured here.','[8, 13] Activated hopping · equal prefactors are an explicit restriction'),
('Residence-time sampling',r'K=\sum_{e\in{\cal A}} k_e,\qquad \Delta t=-\ln U/K,\qquad {\Pr}(e)=k_e/K',
'Enumerate allowed Li-to-vacancy moves. U is uniform on (0, 1). Update particle and vacancy identities, wrapped sites and unwrapped displacements. The periodic triangular graph spans the basal plane. There are no interlayer events in this model.','[14] Continuous-time stochastic simulation · project exclusion lattice'),
('Sensitivity of a candidate jump',r'\partial\ln k/\partial E_a=-1/(k_BT),\quad D^{(0)}_{\rm 2D}=za^2 k p_v/4',
'The independent-hop reference assumes z = 6 equivalent neighbors, step length a, vacancy probability pᵥ and an isotropic in-plane random walk. Exclusion and backtracking alter the tracer result. The single ordered-cell path cannot establish a distribution of local barriers.','[2, 8] Reference random walk derived from mean-squared displacement')]),
('Phase separation in LiFePO₄','An isothermal closed system at a prescribed mean filling','coupled/phase.py  ·  scripts/evolution.py  ·  sources/lfp_literature_priors.csv',[
('Regular-solution energy density',r'f(c)=\rho_s[k_BT(c\ln c+(1-c)\ln(1-c))+\Omega c(1-c)]+\tfrac12\nabla c\cdot{\boldsymbol{\kappa}}\nabla c',
'c is a dimensionless Li site fraction. Convert Ω = 0.115 eV per site to joules here. Site density is 4/(291.76 Å³). The gradient coefficient is 5.02 × 10⁻¹⁰ J m⁻¹. The baseline uses fitted priors. Coherency elasticity, surface reactions and grain growth are absent.','[15–17] Regular solution and gradient penalty · unit-cell normalization'),
('Scaled variational potential',r'\theta=k_BT/\Omega,\quad \kappa_i^*=\kappa_i/(\rho_s\Omega L^2),\quad \mu^*=\theta\ln\frac{c}{1-c}+1-2c-\sum_i\kappa_i^*\partial_i^2 c',
'Derivatives are with respect to x/L. μ* is scaled by Ω per site. At 300 K and L = 30 nm the baseline has θ = 0.22480 and κ* = 0.0022081. The anisotropic penalty and mobility ratios are sensitivity cases. The literature fit does not calibrate this reduced model.','[15, 16] Variation for uniform diagonal gradient coefficients'),
('Conserved periodic evolution',r'\partial_s c=\nabla_*\cdot({\bf M}^*\nabla_*\mu^*),\quad \frac{dF^*}{ds}=-\int\nabla_*\mu^*\cdot{\bf M}^*\nabla_*\mu^*\,dV_*\leq 0',
'The positive constant mobility is normalized to its fast direction. Periodicity cancels the net boundary flux. s is a separate scaled evolution time. Every step is checked for mass, bounds and energy. This concentration field is a conserved order parameter.','[15, 16] Dissipation by integration by parts · phase.evolve')]),
('From phase fields to flux','What crosses the model boundary','coupled/phase.py  ·  scripts/coupling.py  ·  scripts/probe_fine.py',[
('Fourier update at each wave vector',r'\hat c^{n+1}=\frac{\hat c^n-\Delta s\,m\,\widehat{(g(c^n)-b c^n)}}{1+\Delta s\,m(K+b)},\quad m=\sum_i M_i^*k_i^2,\quad K=\sum_i\kappa_i^*k_i^2',
'g is the homogeneous part of μ*. The stabilizing split uses b = 3. The zero mode is unchanged. A positive time step does not guarantee bounds for a logarithmic potential. Failed steps are excluded and the calculation repeated on a smaller step.','[18] Stabilized semi-implicit family · explicit project update'),
('Cell-average transfer at a fixed time',r'\bar c_B=\frac{\sum_{i\in B}V_i c_i}{\sum_{i\in B}V_i},\qquad \sum_B V_B\bar c_B=\sum_i V_i c_i',
'Blocks of the 48³ concentration field feed the transport grid. Each block volume is represented exactly. The c > 0.5 interface is diagnostic. The probe reads a continuous coefficient within a single crystal. Coefficient indices have no grain resistance.','Project conservative restriction · phase.block'),
('Two deliberately different probe laws',r'a_v=0.1+0.9(1-\bar c),\quad a_m=0.1+3.6\bar c(1-\bar c),\quad {\bf D}_p^*=a\,{\rm diag}(1/8,1,1/8)',
'Permute the fast axis when the crystal rotates. At each frozen state, drive a separate linear probe with unit potential difference. It never updates the conserved field. The law choice tests sensitivity. The two clocks remain independent.','Project one-way coupling · neither coefficient law is a measurement')]),
('A measurement-linked tracer test','What a 900 s comparison can establish','scripts/experiment.py  ·  Tracer_Allocation.csv  ·  Tracer_3D.csv',[
('Temperature interpolation by direction',r'\ln D_j=\ln D_{0j}-E_j/(k_BT),\qquad \min_b\sum_i[(\ln D_i-{\bf x}_i^T b)/(\delta D_i/D_i)]^2',
'Use seven near-stoichiometric single-crystal tracer measurements. Omit 573.15 K in the basal plane and 773.15 K along c. Quoted relative errors serve as log-scale weights. Same-publication checks address interpolation only.','[19] Table 2 · SIMS data, weighted fit by project'),
('Two maintained faces of a slab',r'\frac{M(t)}{M_\infty}=1-\frac{8}{\pi^2}\sum_{m=0}^{\infty}\frac{\exp[-(2m+1)^2\pi^2 D t/L^2]}{(2m+1)^2}',
'L is the full thickness. The slab is initially tracer-free. At short times use 4√(Dt/πL²). Setting the series to 0.8 gives Dt/L² = 0.141791. The original experiment supplied D, while the constant-face scenario is a separate forward calculation.','[1, 19] Plane sheet · independent tridiagonal finite-volume check'),
('Two aligned blocks with perfect contact',r'D_{\rm series}=\frac{2}{1/D_{ab}+1/D_c},\qquad D_{\rm parallel}=\frac{D_{ab}+D_c}{2}',
'At 673.15 K the tracer inputs are 1.7 × 10⁻¹⁵ and 6.0 × 10⁻²⁰ m² s⁻¹. Equal lengths in series add resistance. Equal parallel areas add currents. The 3D solver recovers these limiting cases. The values cannot be used as room-temperature charging rates.','[19] Directional inputs · project analytical laminate controls')]),
('Prediction and acquisition','How the simulations update the model','scripts/fit.py  ·  coupled/grain.py  ·  scripts/prospective.py',[
('Residual transfer between grids',r'\hat G_{32}=G_8+\hat f({\bf x}),\quad {\bf w}_\lambda=\arg\min_{\bf w}\{\|{\bf y}-{\bf Xw}\|^2+\lambda\|{\bf w}\|^2\}',
'The target y is the fine response minus the 8³ response. Ridge uses standardized features and λ = 8 with a free intercept. The Gaussian process uses a Matérn 5/2 kernel, length 4 and diagonal regularization 0.01 on normalized residuals. Direct prediction is a separate baseline.','[20] Regression · measured inputs masked where unavailable'),
('Parent-level calibration',r'r_i=|G_i-\hat G_i|,\quad k=\lceil(n+1)(1-\alpha)\rceil,\quad I({\bf x})=[\hat G-r_{(k)},\hat G+r_{(k)}]',
'Use the 30th smallest absolute error among 32 separate calibration parents for nominal 90% marginal coverage. Exchangeability is required. Mechanism shifts, one-specimen reconstructions and parameter uncertainty are evaluated separately.','[21] Split conformal calibration · fit.score'),
('Expected improvement for maximization',r'{\rm EI}=(m-S_{\rm best})\Phi(z)+s\varphi(z),\qquad z=(m-S_{\rm best})/s',
'm and s are the Gaussian surrogate mean and standard deviation, Φ and φ are the standard normal CDF and density. Hybrid search adds the coarse score to a residual GP. Proposals are written before observations. A separate two-objective area uses (G₃, −t₈₀*) and reference (0, −0.6).','[20, 22] EI · project prospective controls and area definition')])]
REFS=[
('J. Crank (1975). The Mathematics of Diffusion, 2nd ed., ch. 4. Plane sheets and exchange.','https://people.bath.ac.uk/ensdasr/PAPERS/Crank-The-Mathematics-of-Diffusion.pdf#page=64'),
('A. Van der Ven et al. (2001). Ionic diffusion with nondilute carriers. Phys. Rev. B 64, 184307.','10.1103/PhysRevB.64.184307'),
('J. C. Fisher (1951). Surface and grain-boundary diffusion. J. Appl. Phys. 22, 74–77.','10.1063/1.1699825'),
('J. Droniou, R. Eymard, T. Gallouët and R. Herbin. Mimetic and hybrid finite volumes.','https://arxiv.org/abs/0812.2097'),
('W. Kohn and L. J. Sham (1965). Self-consistent equations. Phys. Rev. 140, A1133.','10.1103/PhysRev.140.A1133'),
('J. P. Perdew, K. Burke and M. Ernzerhof (1996). PBE. Phys. Rev. Lett. 77, 3865.','10.1103/PhysRevLett.77.3865'),
('Quantum ESPRESSO. neb.x input variables. Run inputs are in electronic/.','https://www.quantum-espresso.org/Doc/INPUT_NEB.html'),
('A. Van der Ven and G. Ceder (2001). Li migration mechanisms in layered hosts.','10.1016/S0378-7753(01)00638-3'),
('G. Henkelman, B. P. Uberuaga and H. Jónsson (2000). Climbing-image NEB. JCP 113, 9901.','10.1063/1.1329672'),
('B. Deng et al. (2023). CHGNet. Nat. Mach. Intell. 5, 1031–1041. Weights v0.3.0.','10.1038/s42256-023-00716-3'),
('Atomic Simulation Environment. Velocity Verlet, Langevin dynamics and initial conditions.','https://docs.ase-lib.org/ase/md.html'),
('J. T. Bullerjahn, S. von Bülow and G. Hummer (2020). Diffusion estimates from MD.','https://arxiv.org/abs/2003.09193'),
('G. H. Vineyard (1957). Frequency factors and isotope effects in solid-state rate processes.','10.1016/0022-3697(57)90059-8'),
('D. T. Gillespie (1977). Exact stochastic simulation. J. Phys. Chem. 81, 2340–2361.','10.1021/j100540a008'),
('J. W. Cahn and J. E. Hilliard (1958). Interfacial free energy. J. Chem. Phys. 28, 258.','10.1063/1.1744102'),
('D. A. Cogswell and M. Z. Bazant (2012). Coherency strain and phase separation in LFP.','10.1021/nn204177u'),
('LiFePO₄ unit-cell refinement (2015). Phys. Rev. B 92, 024404, Table I.','10.1103/PhysRevB.92.024404'),
('J. Shen and X. Yang (2010). Numerical approximations of Allen–Cahn and Cahn–Hilliard equations.','10.3934/dcds.2010.28.1669'),
('D. Uxa et al. (2023). Near-stoichiometric LiCoO₂. Chem. Mater. 35, 3307–3315, Table 2.','10.1021/acs.chemmater.3c00359'),
('C. E. Rasmussen and C. K. I. Williams (2006). Gaussian Processes for Machine Learning, ch. 2.','https://gaussianprocess.org/gpml/chapters/RW2.pdf'),
('A. N. Angelopoulos and S. Bates. A Gentle Introduction to Conformal Prediction.','https://arxiv.org/abs/2107.07511'),
('D. R. Jones, M. Schonlau and W. J. Welch (1998). Efficient global optimization. J. Global Optim. 13.','10.1023/A:1008306431147'),
('Quantum ESPRESSO. PWscf variables, units, convergence and fixed-spin constraints.','https://www.quantum-espresso.org/Doc/INPUT_PW.html'),
('Materials Cloud. SSSP Precision PBE 1.3.0 archive used in 23J and verified again here.','https://archive.materialscloud.org/records/gvag2-y0636'),
('Thermal stability of partially delithiated lithium cobalt oxide. Temperature selection context.','10.1016/j.electacta.2025.147707'),
('H. J. Orman and P. J. Wiseman (1984). LiCoO₂ neutron refinement. Acta Cryst. C40, 12–14.','10.1107/S0108270184002833')]
def render():
    navy='#112d48';teal='#00675f';gray='#425772'
    root=V/'reports';name='Physics_Equations_and_Sources'
    rows=[];md=['# Physics equations and sources','Checkpoint 23V, cathode transport and microstructure design. Each section identifies the implementation and the scope of the calculation.']
    def page(index,a,b,path):
        fig=plt.figure(figsize=(8.5,11),dpi=120)
        def put(x,y,s,size=10,color=navy,weight='normal',**kw):
            return fig.text(x,y,s,fontsize=size,color=color,weight=weight,**kw)
        put(.08,.945,'CATHODE TRANSPORT     /     PHYSICS FRAMEWORK                                      23V',9,teal,'bold')
        put(.08,.882,a,20,navy,'bold')
        put(.08,.845,b,12,gray)
        put(.08,.05,path,8.6,gray)
        put(.93,.05,'%02d'%index,10,teal,'bold',ha='right')
        return fig,put
    def finish(fig):
        fig.canvas.draw();r=fig.canvas.get_renderer()
        for artist in fig.texts:
            box=artist.get_window_extent(renderer=r).transformed(fig.transFigure.inverted())
            if box.x1>.966 or box.y0<.023:raise ValueError((artist.get_text(),box))
        pdf.savefig(fig);plt.close(fig)
    with PdfPages(root/(name+'.pdf'),metadata={'Title':'Cathode transport | Physics equations and sources','Author':'Checkpoint 23V'}) as pdf:
        for i,(a,b,path,blocks) in enumerate(PAGES):
            fig,put=page(i+1,a,b,path)
            md.extend(['## '+a,b,'Implementation in '+path])
            for j,(title,eq,body,ref) in enumerate(blocks):
                no=3*i+j+1;y=.788-.245*j
                eq=eq.replace(r'\tfrac',r'\frac').replace(r'\frac12',r'\frac{1}{2}')
                md.extend([f'### {no}. {title}','$$\n'+eq+r'\tag{'+str(no)+'}\n$$',body,ref])
                rows.append(dict(eq_id=no,title=title,latex=eq,context=body,source=ref,file=path))
                put(.08,y,f'{no:02d}',10,teal,'bold');put(.138,y,title,12.2,navy,'bold')
                fig.add_artist(Rectangle((.078,y-.081),.848,.062,color='#eff5f6',zorder=-1))
                art=put(.102,y-.05,'$'+eq+'$',15.7,navy,va='center')
                while art.get_window_extent().width>.81*fig.bbox.width:art.set_fontsize(art.get_fontsize()-.5)
                lines=textwrap.wrap(body,width=96)
                assert len(lines)<=5
                put(.08,y-.099,'\n'.join(lines),9.75,navy,va='top',linespacing=1.34)
                put(.08,y-.203,ref,9,teal)
            finish(fig)
        md.append('## References and reproducible inputs')
        entries=[]
        for pageid,chunk in enumerate([REFS[:13],REFS[13:]]):
            fig,put=page(len(PAGES)+1+pageid,'Sources and implementation','Select any link below to open its source. Short descriptions identify the topic.','Source data and implementation details accompany the equations in the review folder.')
            for j,(desc,link) in enumerate(chunk):
                idx=13*pageid+j+1
                if link.startswith('10.'):link='https://doi.org/'+link
                md.append(f'{idx}. [{desc}]({link})')
                y=.785-.056*j
                put(.08,y,'[%d]'%idx,9.6,teal,'bold');put(.138,y,desc,9.1)
                put(.138,y-.021,link,8.3,teal,url=link)
                entries.append(dict(id=idx,reference=desc,url=link))
            finish(fig)
    tab('Physics_Equations',rows);tab('Physics_Sources',entries)
    (root/(name+'.md')).write_text('\n\n'.join(md)+'\n',encoding='utf8')
if __name__=='__main__':render()
