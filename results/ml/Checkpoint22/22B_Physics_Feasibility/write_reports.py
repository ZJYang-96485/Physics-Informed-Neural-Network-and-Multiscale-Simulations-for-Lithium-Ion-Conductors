"""Eight scientific reports,generated from completed bounded CP22B outputs."""
import sys,json
sys.dont_write_bytecode=True
import pandas as pd
from preflight import OUT,verify

def write(name,body):(OUT/name).write_text(body.strip()+'\n')
def table(d):
    def text(x):return str(x).replace('|','/').replace('\n',' ')
    return '| '+' | '.join(d.columns)+' |\n|'+'|'.join('---' for c in d.columns)+'|\n'+'\n'.join('| '+' | '.join(text(x) for x in row)+' |' for row in d.itertuples(index=False,name=None))

def main():
    verify();s=json.loads((OUT/'scientific_assessment_summary.json').read_text());pilot=json.loads((OUT/'pore_pilot_summary.json').read_text());atomic=json.loads((OUT/'atomic_feasibility_summary.json').read_text());old=json.loads((OUT/'existing_CP18_test_results.json').read_text());new=json.loads((OUT/'new_physics_tests.json').read_text());d=pd.read_csv(OUT/'pore_transport_results.csv');primary=pd.read_csv(OUT/'primary_directional_factors.csv');sensitivity=pd.read_csv(OUT/'pore_sensitivity_summary.csv');gates=pd.read_csv(OUT/'pore_convergence_gates.csv');net=pd.read_csv(OUT/'atomic_network_completeness.csv');paths=pd.read_csv(OUT/'atomic_source_path_audit.csv')
    p=primary[['volume','axis','total_accessible_fraction','factor','tau_factor']].copy();p.columns=['Source scenario','Direction','Accessible fraction','D_eff / D0','Tortuosity factor'];p.iloc[:,2:]=p.iloc[:,2:].round(3)
    recon=sensitivity[sensitivity.comparison=='omega0.99 versus0.01'];bc=sensitivity[sensitivity.comparison=='periodic versus insulating side faces'];stress=sensitivity[sensitivity.comparison=='one-voxel stress scenario'];loose=d[(d.purpose=='solver_tolerance')&(~d.accepted)]
    write('Checkpoint22B_Executive_Report.md',f'''
# Checkpoint22B — Executive report

**A defensible bounded pore-transport result is available. A representative whole-electrode coefficient and real-material charge-mobility target remain unavailable.** This checkpoint implements scale-specific quantity contracts,reuses CP18 physics tools,and stops at the scientific handoff to22C. No ML training,DFT/NEB job,material KMC,MD campaign or PFM solver was run.

For the central96³ native-voxel ROI of the NLR NMC532 three-phase omega0.01 reconstruction,the dimensionless directional factors are **0.238 through thickness,0.270 and0.252 in plane**, with impermeable AM/CBD and insulating side faces. The domain is38.208µm on each side;these are finite-volume geometry results under assumed complete pore accessibility/saturation,not measured diffusivity or conductivity.

The small alternative omega0.99 reconstruction was acquired for the same1-UNCAL condition. Its AM mask matches all252³ voxels exactly,permitting a registered reconstruction comparison. Its normalized transport is **17–21% lower** on the same96³ ROI,with a small simultaneous porosity change. Pore-like CBD instead of impermeable CBD increases the baseline response by approximately52–63% under that explicit conditional accessibility scenario. These sensitivities cannot be inferred by subtracting the unrelated binary crop from the three-phase crop. [NLR source and label definitions](https://www.nlr.gov/transportation/battery-microstructure-library-data).

**RVE gate failed:** {s['failed_RVE_tests']} of{s['total_RVE_tests']} predefined size/location checks exceeded5%. Three predetermined72³ pore ROIs vary by approximately24–26% relative to their largest response. The native whole252³/613×581×367 volumes were analyzed geometrically but not solved in full. Do not scale to all seven NLR conditions or present these ROI values as a material property.

Numerical checks were stronger than a linear-solver stopping flag. {pilot['accepted_numerical_cases']} of{pilot['solver_cases']} planned solves passed conservation/energy/maximum-principle gates;three loose-tolerance diagnostics failed physical numerical gates and remain in the outputs. Local refinement of one fixed32³ staircase geometry changes results by0.76–1.34% from2× to3× subdivision,below the predefined3% criterion. This verifies a bounded local discretization study,not convergence of an entire native electrode image or recovery of subvoxel pores.

Li2MnSiO4/mp-559240 still has **zero accepted rates or state free energies**. At4.5Å the geometric source-cell graph has320 directed events and6 undirected orbits;only4 exact directed archived references and2 referenced orbits exist. Stable vacancy basins,saddle modes,prefactors,finite-SOC stability and kinetic closure are unverified. No mobility prediction was fabricated.

The bounded EBSD ZIP-directory inspection fetched30,519bytes and found one large compressedUP2 member,no separate small calibration/indexing files. No calibrated local pattern subset or numeric orientation map was verified;indexing remains blocked. Tensor rotation and phase-field coupling are specified and synthetically tested,with missing material parameters explicit.

**Verification:** {new['tests']} new synthetic physics tests and{old['tests']} unchanged CP18 tests passed. Additional result/provenance checks and actual elapsed timing are recorded in `integration_test_results.json` and `execution_summary.json`. All prior CP17–22A files remain unchanged. Review the executed notebook,the eight reports,source/quantity contracts,CSV results,figures and manifests. No commit or push was made.
''')
    write('Checkpoint22B_Physics_Framework.md',r'''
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
''')
    write('Checkpoint22B_Pore_Transport_Report.md',f'''
# Checkpoint22B — NLR pore-transport feasibility

## Source,calibration and physical scope

Use only NMC5321-UNCAL. Original binary and three-phase files remain in22A. Binary shape is613×581×367 in x,y,z;the three-phase file is252³. Native spacing is398nm in each direction,from the [original NLR documentation](https://www.nlr.gov/transportation/battery-microstructure-library-data);TIFF72dpi is ignored. x/y are the source's in-plane axes,z is through thickness. The two existing crops are not registered. Their transport values are reported independently and their difference is not attributed solely to CBD.

Binary label0 represents **pore plus CBD**. It is a combined geometric accessibility scenario,not the true pore network. Three-phase labels0/1/2 are segmented pore/AM/numerically reconstructed CBD. Primary transport makes AM and CBD impermeable and assumes all segmented pore is accessible to the same unit-normalized electrolyte diffusivity. Wetting/saturation and intrinsic D0 are not measured by these images. No absolute diffusivity or ionic conductivity is reported.

To assess actual reconstruction sensitivity,one4,112,398-byte omega0.99 TIFF for the same source condition was retrieved under the preserved NLR notice. Shape matches and all AM voxels are bitwise identical to omega0.01;1,896,404 non-AM voxels change labels. This verifies a shared reconstruction domain. It does not verify the CBD model experimentally. Both reconstruction and pore fraction vary slightly,so the response difference cannot isolate placement from porosity completely.

## Geometry analysis

Whole acquired volumes were analyzed for phase fractions,6-neighbor connected components,largest-component fractions,directional face-to-face connectivity and internal voxel-face interfacial areas. All primary accessible domains percolate in x,y,z. Whole-volume pore fractions are0.4698 for omega0.01 and0.4662 for omega0.99;the combined binary fraction is0.6029. Recipe fractions from the source table are retained separately and are not equated to these cropped image measurements.

Distance transforms and widest-path clearance proxies were calculated on central96³ ROIs with40-native-voxel halos. All analyzed accessible core voxels pass the boundary-censor check. Distances are to nearest excluded **voxel centers**;they are geometric proxies rather than physical hydraulic radii. Directional bottlenecks are the largest clearance threshold retaining a6-connected path. Interfacial area counts internal voxel faces and is orientation-biased;no smooth true surface or subvoxel GB area is inferred. Component count(beta0) and spanning connectivity are reported;higher Betti numbers and an Euler-characteristic reconstruction were not calculated.

## Method and verification

Solve steady scalar diffusion with conservative cell-centered finite volumes. Adjacent cells use harmonic face conductance;Dirichlet reservoirs lie at domain faces,so boundary conductance uses the correct half-cell distance. Nonspanning isolated components are excluded from the flux solve,without reclassifying their porosity. A symmetric graph Laplacian is solved by Jacobi-preconditioned CG. Physical-domain length is N_alpha times voxel spacing;normalization uses the full cross-section.

Primary BC: unit normalized concentration difference across normal faces and insulating transverse faces. Sensitivity: periodic transverse faces with the same normal reservoirs. This is not a full3D periodic homogenization corrector and does not establish a complete effective diffusion tensor. The factor convention is f_alpha=D_eff,alpha/D0,tau_alpha=epsilon_accessible/f_alpha. [Method/convention reference](https://doi.org/10.1016/j.softx.2016.09.002).

Analytic tests cover fully open/closed domains,straight channels,serial harmonic layers,parallel arithmetic layers,periodic seams,isolated pockets,coefficient scaling and monotonicity. Concentration bounds,flux conservation,energy dissipation and the arithmetic coefficient bound are checked. An independent direct sparse solver on a16³ actual source ROI agrees with CG to a maximum absolute factor difference of{s['independent_direct_reference_max_difference']:.2g};this checks the linear solve,while analytic limits separately check assembly.

## Primary finite-ROI results

All rows below use central96³ native voxels(38.208µm),insulating side faces and no absolute D0. Accessible fraction is that ROI's modeled phase fraction.

{table(p)}

For omega0.01,the ratio of largest to smallest apparent directional response is approximately1.13. These three scalar boundary responses are not full tensor eigenvalues. The binary scenario's similar-looking factors must not be treated as a registered CBD-removal experiment.

## Sensitivity and convergence

| Question | Observed result | Interpretation |
|---|---|---|
| Paired CBD reconstruction | omega0.99 factors17–21% below omega0.01 | Same AM mask/domain;modest simultaneous porosity change;model sensitivity |
| CBD accessibility | Pore-like CBD factors52–63% above impermeable CBD | Conditional comparison under0<=D_CBD/D0<=1;not a measured CBD permeability or universal bound |
| Side BC | Periodic sides increase omega0.01 factors3.1–7.2% | Finite-domain boundary sensitivity |
| Native ROI size |48³,72³,96³ nested central domains |3 of6 size-direction checks exceed5%;no RVE promotion |
| ROI location | Three predetermined72³ locations | All6 source-direction location checks fail5%;three-phase spread24–26%,binary8–11% |
| Numerical subdivision | Same32³ physical staircase domain subdivided1×,2×,3× |2×→3× changes0.76–1.34%;local3% gate passes |
| Linear stopping tolerance |1e-5 versus1e-8/1e-10 | Loose CG residuals meet their solver target but all3 fail conservation/energy gates;retained as failures |
| Segmentation stress | One398nm voxel occlusion/dilation | Large changes;deterministic stress scenarios,not measured confidence intervals |

The three-phase dilation changes pore/CBD assignment only;original AM remains impermeable. Binary dilation is explicitly a changed segmentation hypothesis,not permeability assigned to original AM. All original masks remain unchanged. No omega sweep or condition expansion was performed.

**Numerical acceptance is not physical representativity.** {pilot['accepted_numerical_cases']}/{pilot['solver_cases']} bounded solves pass acceptance;three loose-tolerance diagnostics are rejected. Tight primary cases have conservation/energy residuals much smaller than the2e-5 limits. Local grid subdivision does not recover unresolved pores and does not prove full96³ or full-volume continuum convergence. Native1×→3× discretization differences on the local test reach about5.8%,larger than the final2×→3× difference.

**RVE decision: no-go for whole-electrode coefficients.** Nine of12 prespecified size/location gates fail. Largest transport ROI spans38.208µm,while the three-phase source crop spans100.296µm and the actual coating thickness is160µm. The native full images were not solved. Do not report a representative electrode property or scale to seven NLR conditions. A larger-domain,resource-bounded same-sample RVE study is a22C priority.

## Files and limitations

`pore_transport_results.csv` preserves all69cases,settings,statuses,source hashes,ROI origins,masks,flux/energy residuals and timings. Geometry,interfacial area,distances,bottlenecks,registration,sensitivity and convergence have separate tables. Calculations used approximately{pilot['solver_seconds']:.1f}s of solver/assembly wall time;the full pilot took{pilot['total_seconds']:.1f}s. The native full geometry analysis and transport ROIs remain distinct.

The result supports a senior-design conclusion that CBD treatment and finite-domain sampling strongly influence geometric electrolyte access. It does not establish optimized composition,solid Li mobility,measured conductivity,rate capability,or experimental synthesis/stability. Those require independent material inputs and validation.
''')
    netview=net[['cutoff_A','candidate_directed_events','candidate_components','candidate_winding_dimension','exact_archived_directed_references','geometric_undirected_orbits','missing_geometric_orbits','accepted_rates']]
    write('Checkpoint22B_Atomic_Mobility_Feasibility.md',f'''
# Checkpoint22B — Li2MnSiO4 atomic mobility feasibility

**Decision: no real-material KMC or charge-mobility target.** Existing CP17–18 TST,KMC,periodic graph and detailed-balance implementations are reused unchanged. Parent phase identity is useful preparation evidence,but it does not qualify a finite-vacancy physical system.

## Verified source identity and carrier basis

The [Pmn21 Li2MnSiO4 parent](https://doi.org/10.1107/S1600536812035040) retains its existing full-coordinate phase match. The exact archived source supercell is2×2×1 relative to the stored32-atom parent:128 pristine atoms,32Li sites. Removing oneLi gives127 atoms,31 modeledLi and nominalLi31Mn16Si16O64. The vacancy fraction is1/32. An experimental SOC or stable finite-SOC phase is **not** inferred from that nominal defect count.

Two original DFT source paths were read independently from the existing archive. Atom identities/order,PBC,127-atom composition and source member SHA256s agree;original max−min range labels reproduce without alteration. Source path ranges are approximately0.4973 and0.7505eV. Endpoint max forces span{atomic['endpoint_fmax_min_eV_A']:.4f}–{atomic['endpoint_fmax_max_eV_A']:.4f}eV/Å. These residuals and missing stable-mode evidence prevent promotion to independently verified equilibrium basins. The sampled highest-energy image is not certified as a converged transition state.

## Network completeness: geometry versus kinetics

Current source-cell events were re-audited using CP18's existing periodic-edge/topology implementation,retaining explicit reverse edges and winding vectors.

{table(netview)}

At4Å,one of3 geometric undirected orbits lacks an archived reference;at4.5Å,four of6 lack one. Only4 directed source references exist:3.125% of128 candidate events at4Å and1.25% of320 at4.5Å. Those percentages describe **exact source geometry references**,not accepted rates. Parent-symmetry-expanded coverage must not become actual finite-defect event evidence. The exact-reference subgraph has periodic winding rank0,although the larger proposed graph has rank2/3 at the two cutoffs.

All32 ideal vacancy states have no accepted G,no accepted stable-mode spectrum and unresolved relaxed/electronic basin identity. Accepted physical rates remain zero. Adding a geometric edge can restore dimensional connectivity but does not establish a physically accessible route;distance cutoff saturation cannot bound omitted rates.

## Required calculations and unresolved physics

1. Resolve a common electronic/magnetic/polaron protocol,charge state,smearing/k-point treatment and finite-SOC phase stability. The source nonspin PBE reference is not proof of an appropriate Mn ground-state network. VASP smearing free energy is not automatically an ionic node Gibbs energy.
2. Independently relax and verify compatible vacancy endpoints;identify distinct relaxed/electronic basins before applying symmetry reuse. At0.01Å geometric tolerance the ideal source cell has1vacancy class/6event orbits at4.5Å;at0.001Å it has8classes/40geometric orbits. This is tolerance sensitivity,not proof that forty physical saddles exist.
3. Refine the2 archived mechanisms and establish the4 missing4.5Å orbit mechanisms under the accepted protocol. Preserve forward/reverse direction and common-state energies. Verify kinetic closure or physically justified omission bounds,not only geometric reachability.
4. Calculate compatible initial-state and saddle spectra,explicitly handling masses,constraints,zero modes,eigenvectors and exactly one saddle unstable mode. Check displacement size,supercell/q sampling and phonon uncertainty. No arbitrary10^13s^-1 prefactor is assigned.
5. Enforce detailed balance from common free energies/prefactors and an explicit configuration ensemble;then reuse the periodic corrector and guarded KMC with finite-time/replica checks. Only after all physical gates pass can a charge-mobility target be accepted.

The existing conditional plan contains1initial-state plus6saddle full Hessians for this127-atom candidate,two displacement sizes and10,668 unreduced displaced-force evaluations. One IS+TS two-size reference alone requires3,048. These are conditional accounting floors assuming later-validated state/saddle reuse;they exclude relaxations,NEB steps,reference forces,electronic/cell convergence,restarts and additional basins. Hardware time is unknown. Zero jobs or force evaluations were launched here.

`atomic_network_completeness.csv`,`atomic_orbit_requirements.csv`,`atomic_source_path_audit.csv`,`atomic_input_gates.csv`,`atomic_calculation_requirements.csv` and `atomic_symmetry_tolerance_audit.csv` preserve exact identifiers and evidence. The original CP18 calculation manifest remains untouched.

## Reuse conclusion

The synthetic TST/detailed-balance,KMC,periodic corrector,unit/carrier conversion and geometric topology tests pass in the existing environment. This validates those numerical invariants,not the candidate's rates. A future single-vacancy exact corrector can cross-check KMC after input qualification. Material mobility remains unavailable;no zero or guessed diffusivity is substituted for missing physics.
''')
    write('Checkpoint22B_Grain_Particle_Physics_Report.md',r'''
# Checkpoint22B — Grain orientation and particle transport

## What the imaging evidence supports

The source namespace remains explicit:gallery scan14 isEDS;[Zenodo dataset14](https://zenodo.org/records/17944360) is raw3D-EBSD **slice14** from gallery scan98/sample52,pristine NMC811. The previously verified catalogue gives0.1µm scan spacing and512×512×100 nominal scan dimensions,not a reconstructed numeric orientation field.

A bounded byte-range inspection now parses the actual ZIP directory. Only30,519bytes were fetched from the1,706,587,959-byte archive. It contains one compressed member,`3D_EBSD_CathodeParticle_RawPatterns_Slice (14).up2`,with uncompressed size2,215,383,106bytes. There are no separate small ANG/CTF/XML/JSON calibration files in this ZIP directory. The UP2 member itself was not fully downloaded or inspected;do not conclude that all possible calibration information is absent from it or from other source records. Source MD5/CRC metadata is retained,but no full ZIP hash or member CRC verification is claimed from a directory-only probe.

The locally inspected processed2D area2 archive has rendered IPF/FSD/band-contrast images,with no numeric orientation/phase/confidence array. Area1 is uninspected. RGB colours are not inverted into Euler angles or quaternions. Public availability of raw patterns does not by itself establish a calibrated indexing input.

**Indexing decision: blocked on current verified inputs.** No calibrated local pattern subset,phase/symmetry model,PC/tilt convention or confidence data is verified. The optional kikuchipy/PyEBSDIndex/h5py packages are not installed,and no extensive dependencies or full raw archive were acquired. No guessed70° tilt,pattern center or lattice constant was used. Numeric orientation extraction requires the exact metadata listed in `orientation_feasibility_gates.csv`,or an indexed orientation file from the data owners. Calibration and convention requirements follow the [kikuchipy reference-frame](https://kikuchipy.org/en/stable/tutorials/reference_frames.html) and [indexing](https://kikuchipy.org/en/stable/tutorials/hough_indexing.html) documentation.

A feasible future indexing pilot first obtains a few source patterns plus detector/sample geometry,PC convention,phase/lattice/point group and grid coordinates. Validate the indexing by experimental/simulated pattern agreement,confidence and independent region checks. Only then estimate grain segmentation/misorientation;serial-slice registration and FIB distortions must pass before3D grain connectivity or GB area can be calculated.

## Crystal-to-particle transport specification

\[
\mathbf D_g^p=\mathbf R_g\mathbf D_g^c\mathbf R_g^T,\qquad
\mathbf R_g\mathbf R_g^T=\mathbf I,\quad\det\mathbf R_g=1.
\]

The implementation validates a finite,real,symmetric positive-semidefinite D and a proper rotation. Synthetic anisotropic/blocked-direction tests preserve trace/eigenvalues and reject reflections or negative eigenvalues. No material D or grain orientation is assigned. The tensor quantity must be typed:tracer,collective charge and chemical tensors cannot be mixed merely because all have m²/s units.

For chemical transport,solve molar conservation with j=−M grad(mu_chem). A Fickian j=−D_chem grad(c) form requires its own thermodynamic and phase assumptions. Within each grain,the tensor is rotated into the same particle frame. Across GBs,normal molar flux is conserved and a declared chemical-potential/segregation/transfer law is needed. A simple partition-free concentration example is j_n=P_c(c1−c2),with P_c in m/s and R_c=1/P_c in s/m. In a chemical-potential transfer law the coefficient has different units,mol²/(J·m²·s);these coefficients are not interchangeable.

For an ideal layered scalar test with perfect interfaces,normal D is the harmonic mean and tangential D the volume-weighted arithmetic mean. With partition-free interface resistances,R_c,the normal coefficient is L/[sum(L_g/D_g)+sum(R_c)]. The existing finite-volume tests reproduce the perfect-interface series/parallel limits. This is an analytical specification and synthetic verification,not an implemented general anisotropic grain/GB finite-element solver.

## Material inputs still required

| Mechanism | Required evidence | Consequence if missing |
|---|---|---|
| Lattice anisotropy | Validated tensor at matched phase,SOC,T and quantity definition | Cannot calculate particle diffusion from orientation alone |
| Grain architecture | Registered numeric orientations,grain labels,size/shape and boundary network | Morphological radial axes cannot replace lattice axes |
| GB transport | GB character,chemistry,segregation,thickness and normal/tangential kinetics | Bulk DFT hops cannot stand in for GB resistance |
| Particle surface | Particle geometry,wetting,intercalation kinetics and mechanical conditions | Effective response depends on boundary driving |
| Cracks | Measured geometry,connectivity and whether dry/electrolyte-wetted/electronically isolating | Cracks may block solid paths or create electrolyte access;no universal sign |
| Phase boundaries | Partition/free-energy/transfer rules and evolving geometry | A single constant tensor cannot span arbitrary phase coexistence |
| SOC and stability | Matched concentration/phase/T,defect chemistry and structural stability | No synthesis-qualified or operating-state material prediction |

The Fuchs virtual-grain source describes morphology rather than a verified lattice-orientation field,and the NLR CT cannot resolve crystallographic orientation. NMC811 grain images are not matched to NMC532 electrode images or the separate Li2MnSiO4 atomic candidate. Conditional simulations may eventually combine independently sourced parameters,but must retain that assumption status. `particle_transport_spec_v1.json` is the current deliverable;real-particle transport remains blocked.
''')
    write('Checkpoint22B_PFM_Coupling_Specification.md',r'''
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
''')
    write('Checkpoint22B_Generalization_Implications.md',f'''
# Checkpoint22B — Implications for later ML

## What the physics results change

The normalized pore factors are useful conditional computational outputs for **one NMC532 electrode condition**. They do not enlarge the61-path cathode DFT population or create matched atomic-to-electrode labels. The69 pilot cases include correlated directions,ROIs,reconstructions,BC,mesh and solver diagnostics. A successful calculation is not a new independent specimen;the six small direct/CG reference runs are numerical verification only. `new_ML_training_rows` remains zero.

The strongest current design insight is sensitivity:registered CBD reconstructions change normalized pore transport17–21%,while local porosity changes only modestly. Because reconstruction also changes pore volume,this does not isolate placement as the sole cause. BC sensitivity and failed RVE checks show that finite image sampling is a major limit. Segmentation stress ranges are not calibrated experimental error bars. The data do not yet rank synthesizable cathode compositions or predict stability/rate performance.

## Preserve distinct prediction tasks

| Future task | Appropriate inputs/target | Current boundary |
|---|---|---|
| Atomic migration-range prediction | Existing exact phase/path composition,geometry and original DFT range;verified paired BVSE as separate input | Retain frozen CP21 target and grouped validation;no automatic mobility conversion |
| Physical atomic charge mobility | Complete rate/state model,carrier basis,T,SOC and accepted D_sigma | Li2MnSiO4 rates/free energies absent;no target |
| Geometry-to-pore transport | Same-specimen phase masks,connectivity,orientation-to-electrode axes,BC and validated normalized factors | One condition,non-RVE ROIs;no training performed |
| Grain/particle effective transport | Verified local tensors,orientations,GB/cracks/phase/surface physics | Missing quantitative orientation and material parameters |
| Coupled electrochemical performance | Matched scale-specific transport,thermodynamics,reactions,electronic contacts and cell protocol | No verified matched cross-scale tuples |

Do not attach NLR porosity/CBD to an MP or DFT material simply because the formulas are similar. NMC532,NMC811 and Li2MnSiO4 are different materials without verified atomic/specimen correspondence. A heterogeneous“conductivity”target would mix different mechanisms,units,temperature/SOC and physical systems.

## Validation and leakage

All patches,crops,directions,omega reconstructions and solver/refinement views of one source electrode belong to one outer sample family. Shared source images or synthetic descendants cannot appear in both train/test. Future RVE-level labels must pass mesh/BC/segmentation gates before inclusion;the three rejected loose-tolerance outputs cannot be selected as valid labels. Their failures remain visible for reproducibility.

Atomic paired BVSE/DFT inputs and equivalent parents retain CP21 blocking. The existing61 cathode paths still have only4 conservative dependency components. Additional independent cathode frameworks,phase-verified states and external source specimens offer more generalization value than more correlated paths/patches. New untouched studies are needed after repeated historical model selection.

Keep source/sample identifiers,validation/review flags and computation status out of predictors. Post-target transport,tortuosity or sensitivity derived from the same target calculation is explanatory output,not a predictive input. A migration barrier cannot use target-saddle structure at inference unless the prediction task explicitly supplies that calculation.

## XGBoost and AIGINN/IonPath-ALIGNN

Retain both independent pipelines,exact source labels,existing feature-stage registry,nested grouped preprocessing,OOF interfaces and negative results. XGBoost's validated local structural descriptors and verified BVSE correction remain useful atomic controls. Preserve median/GP/RF comparators. Retain AIGINN/IonPath endpoint/virtual-midpoint graph conventions,frozen embeddings and training-only PCA/readouts. No new graph architecture,backbone unfreezing or full BVSE pretraining is justified by these single-electrode physics results.

Future physics-informed constraints should enforce valid target quantity,units,symmetry/PSD,conservation,rate detailed balance and input provenance **when the needed variables are present**. They should not force an Arrhenius/conductivity relationship onto unlabeled or mismatched systems. An additional geometry head,if eventually developed,is a separately validated task rather than an artificial join to current atomistic rows.

## Senior-design priority

Improve same-sample RVE/segmentation/CBD parameter evidence first,then acquire a few genuinely independent specimens or verify a complete small atomic kinetic pilot. Reserve experimental validation before training. Particle/PFM coupling remains a specification until its material inputs exist. This checkpoint supplies a defensible quantitative geometry sensitivity result and an explicit atomic no-go,not a promoted multiscale ML model.
''')
    write('Checkpoint22B_Go_NoGo_Decision.md',f'''
# Checkpoint22B — Scientific decision and22C handoff

**GO:** retain the bounded normalized pore-transport feasibility result and the validated scale-specific numerical tools. **NO-GO:** representative electrode material coefficients,real-material charge mobility,calibrated grain/particle predictions or PFM evolution with the current inputs. Stop at22B;no22C campaign is launched.

## Answers to the ten scientific questions

1. **Defensible pore factor?** Yes,for explicitly defined finite source ROIs with calibrated voxels,verified phase masks,unit-normalized intrinsic pore coefficient and declared reservoir/side BC. Central omega0.01 factors are0.238(z),0.270(y),0.252(x). No independent D0 is supplied,so no absolute D or measured conductivity follows.
2. **Sensitivity?** Registered omega0.99 reconstruction lowers factors17–21% with a small porosity change;periodic side faces increase factors3.1–7.2%;pore-like CBD instead of impermeable CBD increases factors52–63% under that conditional comparison. One-voxel stress and location effects are large. Nine of12 predefined RVE checks fail. These are scenario effects,not confidence intervals or independent samples.
3. **Enough Li2MnSiO4 physics for mobility?** No. Parent/source geometry and vacancy normalization are verified,but accepted rates,state free energies,prefactors,stable basins and finite-SOC validity are missing.
4. **What blocks the atomic target?** At4.5Å,four ofsix geometric orbits lack source paths;only4/320 directed events have exact archived references and none has an accepted rate. The referenced graph has winding rank0. Geometric3D connectivity cannot replace common-state kinetics,magnetic/polaron treatment,saddle spectra or closure.
5. **Can quantitative orientation be recovered now?** Not from the current verified inputs. The raw slice directory contains one compressedUP2 member and no separate small calibration/indexing files;the member's internal metadata is uninspected. Processed area2 contains RGB images only. Acquire calibrated patterns or numeric orientations,phase/symmetry,PC/tilts,conventions,confidence and registration before indexing/grain reconstruction.
6. **What connects grain anisotropy to particles?** Typed local transport tensors at matched phase/T/SOC,proper crystal-to-particle rotations,registered grain/particle geometry,GB partition/transfer,crack/phase behavior and surface kinetics. Rotation alone does not homogenize a particle.
7. **Which CP18 tools can be reused?** TST/mode conventions,detailed-balance identities,guarded KMC,periodic graph/corrector and unit/carrier/target contracts passed{old['tests']} unchanged tests. Their physical acceptance gates remain mandatory;test success does not certify material inputs.
8. **Ready/conditional/blocked interfaces?** Finite-ROI scalar pore operator is numerically validated. Absolute electrolyte/representative electrode transport is conditional on missing material/sampling evidence. Atomic real-material mobility,orientation-driven particle transport and PFM material evolution are blocked. Tensor rotation and PFM dimensional contracts are mathematical specifications with synthetic verification.
9. **Highest-value next calculations?** First same-condition larger-ROI/refinement/segmentation studies under resource limits and independent CBD/saturation evidence;then electronic/vacancy-basin protocol and a minimal converged IS/TS/phonon reference for the atomic pilot. Do not launch all missing mechanisms before establishing that protocol and cost. Indexed orientation/GB evidence precedes material particle calculations.
10. **How does this affect models?** Preserve existing atomic XGBoost/AIGINN pipelines and controlled comparisons. Do not retrain on artificial cross-scale joins or promote a conductivity head. Future pore-transport prediction is a separate same-specimen task requiring RVE-qualified labels and independent specimen validation.

## Prioritized22C plan

| Priority | Work package | Acceptance criterion |
|---|---|---|
| P0 | Preserve typed input/output and missing-data gates | No label conversion or cross-scale join without phase/specimen/T/SOC/quantity evidence |
| P1 | Same1-UNCAL RVE and numerical qualification | Larger native ROIs/whole representative domain if resource-feasible;predeclared size/location/BC/refinement thresholds;report failures |
| P1 | CBD and segmentation evidence | Paired source variants grouped as one specimen;independent constraints on CBD permeability and wetting;separate reconstruction effects from porosity |
| P2 | Atomic minimum physical reference | Confirm stable defect/SOC/electronic/magnetic basins and common protocol;converged endpoint/saddle modes and costs before expanding rates |
| P2 | Quantitative orientation access | Obtain numeric indexed data or a calibrated small raw subset;validate indexing/conventions/confidence and slice registration |
| P3 | Conditional grain/particle verification | Only after typed local tensors,GB/surface rules and orientations exist;test layered/anisotropic conservation and mesh limits |
| P4 | Independent specimen/experimental validation | Reserve unseen source/specimen groups;establish electrolyte properties and matched electrochemical context before material-level claims |

If the larger ROI remains nonrepresentative,retain the finite-volume study and its limits. Do not expand to all seven NLR conditions until the first condition passes the relevant gates. A PFM implementation and any new ML training require a separate reviewed scope.

## Execution boundaries and outputs

The main pore pilot executed{pilot['solver_cases']} cases in{pilot['total_seconds']:.1f}s,of which{pilot['accepted_numerical_cases']}passed all numerical gates. Three loose-tolerance diagnostics were intentionally preserved as rejected;local mesh and RVE failures are reported separately. Existing synthetic CP18 tests and new analytical tests were run without material parameter invention. The EBSD probe fetched30,519bytes;the only added image was a4.1MB same-condition CBD reconstruction. No full EBSD archive or extensive dependency installation was performed.

All CP17–22A files remain unchanged. Exact overall elapsed wall time,tests,source/output checksums,versions and no-commit status are in `execution_summary.json` and provenance manifests. The review notebook documents every workstream and points to all settings/results. No XGBoost,AIGINN/ALIGNN,BVSE pretraining,DFT/NEB,real-material KMC,MD or complete PFM run was performed. No commit/push was made.
''')
    write('README.md',r'''
# Checkpoint22B physics feasibility

Start with [the executive report](Checkpoint22B_Executive_Report.md) or the executed [review notebook](Checkpoint22B_Physics_Feasibility.ipynb). Original inputs remain in CP17–22A;this folder contains only the bounded22B work. The new normalized pore study and separate atomic no-go are not a joined ML dataset.

Run from the repository root with the existing `.venv`,using `PYTHONDONTWRITEBYTECODE=1`,and one numeric thread for reproducible resource use:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/preflight.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/freeze_contracts.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/test_physics.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/pore_pilot.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/atomic_and_interfaces.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/run_existing_tests.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/summarize_results.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/write_reports.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/make_figures.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/test_integration.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/create_notebook.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/execute_notebook.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/finalize.py
```

`bounded_source_probe.py` is optional online verification for one same-condition CBD variant and at most2MiB of the existing EBSD source. The obtained variant and cached ZIP-directory metadata allow offline reruns. It never downloads the full EBSD archive. Source license/credit notice is retained;large inputs are referenced without duplication.

The notebook reads the completed calculation outputs and verifies consistency;it does not silently rerun69solves. `physics_protocol_v1.json` declares every ROI,BC,scenario,accuracy gate and time/unknown bound. One source volume is stored in z,y,x order;398nm comes from the source page,not TIFF display resolution. CSV output numbers retain numerical precision,but material conclusions must respect failed RVE and physical-input gates. Rejected cases remain visible.

No new packages are required: existing numpy,scipy,Pillow,pandas,threadpoolctl,matplotlib,ASE,pymatgen,nbformat/nbclient/ipykernel plus standard-library modules. Optional EBSD indexing dependencies are absent and were not installed. Jupyter execution may require localhost kernel socket permission;all caches stay in this checkpoint's ignored `runtime/` directory. No old notebook or source is edited. Figures are PNG/SVG with captions and source attribution.
''')
    print('Wrote eight reports and README')

if __name__=='__main__':main()
