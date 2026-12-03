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

Analytic tests cover fully open/closed domains,straight channels,serial harmonic layers,parallel arithmetic layers,periodic seams,isolated pockets,coefficient scaling and monotonicity. Concentration bounds,flux conservation,energy dissipation and the arithmetic coefficient bound are checked. An independent direct sparse solver on a16³ actual source ROI agrees with CG to a maximum absolute factor difference of1.4e-11;this checks the linear solve,while analytic limits separately check assembly.

## Primary finite-ROI results

All rows below use central96³ native voxels(38.208µm),insulating side faces and no absolute D0. Accessible fraction is that ROI's modeled phase fraction.

| Source scenario | Direction | Accessible fraction | D_eff / D0 | Tortuosity factor |
|---|---|---|---|---|
| binary_combined | z | 0.562 | 0.38 | 1.479 |
| binary_combined | y | 0.562 | 0.409 | 1.372 |
| binary_combined | x | 0.562 | 0.385 | 1.459 |
| three_phase_w001 | z | 0.448 | 0.238 | 1.881 |
| three_phase_w001 | y | 0.448 | 0.27 | 1.662 |
| three_phase_w001 | x | 0.448 | 0.252 | 1.777 |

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

**Numerical acceptance is not physical representativity.** 66/69 bounded solves pass acceptance;three loose-tolerance diagnostics are rejected. Tight primary cases have conservation/energy residuals much smaller than the2e-5 limits. Local grid subdivision does not recover unresolved pores and does not prove full96³ or full-volume continuum convergence. Native1×→3× discretization differences on the local test reach about5.8%,larger than the final2×→3× difference.

**RVE decision: no-go for whole-electrode coefficients.** Nine of12 prespecified size/location gates fail. Largest transport ROI spans38.208µm,while the three-phase source crop spans100.296µm and the actual coating thickness is160µm. The native full images were not solved. Do not report a representative electrode property or scale to seven NLR conditions. A larger-domain,resource-bounded same-sample RVE study is a22C priority.

## Files and limitations

`pore_transport_results.csv` preserves all69cases,settings,statuses,source hashes,ROI origins,masks,flux/energy residuals and timings. Geometry,interfacial area,distances,bottlenecks,registration,sensitivity and convergence have separate tables. Calculations used approximately134.7s of solver/assembly wall time;the full pilot took144.6s. The native full geometry analysis and transport ROIs remain distinct.

The result supports a senior-design conclusion that CBD treatment and finite-domain sampling strongly influence geometric electrolyte access. It does not establish optimized composition,solid Li mobility,measured conductivity,rate capability,or experimental synthesis/stability. Those require independent material inputs and validation.
