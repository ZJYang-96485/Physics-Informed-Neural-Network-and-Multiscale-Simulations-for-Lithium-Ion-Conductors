"""Concise review notebook documenting all22B workstreams and their limits."""
import sys,platform
sys.dont_write_bytecode=True
import nbformat as n
from preflight import OUT

def main():
    md=n.v4.new_markdown_cell;code=n.v4.new_code_cell
    cells=[
      md('''# Checkpoint22B · Multiscale physics feasibility

**Calculated:** finite-ROI normalized electrolyte-pore transport in one NMC532 electrode condition. **Not yet qualified:** representative electrode coefficients,real-material charge mobility,grain/particle transport or PFM evolution.

This review notebook reads the completed calculations and verifies their consistency. Reproducible scripts rerun the actual geometry/transport study;opening this notebook does not silently launch69solves. All CP17–22A files and previous notebooks remain unchanged.

[Executive report](Checkpoint22B_Executive_Report.md) · [Governing physics](Checkpoint22B_Physics_Framework.md) · [22C handoff](Checkpoint22B_Go_NoGo_Decision.md)'''),
      code('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display,Image,Markdown
AUDIT=Path.cwd()
if not (AUDIT/'pore_pilot_summary.json').exists():
    AUDIT=AUDIT/'results/ml/Checkpoint22/22B_Physics_Feasibility'
pilot=json.loads((AUDIT/'pore_pilot_summary.json').read_text())
science=json.loads((AUDIT/'scientific_assessment_summary.json').read_text())
display(pd.DataFrame({'Result':['Bounded pilot cases','Numerically accepted','Rejected loose-tolerance cases','Failed RVE checks','Accepted atomic rates','New ML training rows'],
                      'Count':[pilot['solver_cases'],pilot['accepted_numerical_cases'],science['loose_tolerance_cases_rejected'],science['failed_RVE_tests'],0,0]}))'''),
      md(r'''## 1 · Physical quantities and scale contracts

\[
\mathbf D_\sigma=\lim_{t\to\infty}\frac{\langle(\sum_i\Delta\mathbf r_i)\otimes(\sum_i\Delta\mathbf r_i)\rangle}{2Nt},\quad
\mu_{\rm iso}=\frac{|q|\operatorname{Tr}(\mathbf D_\sigma)}{3k_BT},\quad
\sigma=n|q|\mu.
\]

N counts modeled ions,not vacancies. Tracer,jump,collective charge and chemical diffusion stay separate. LiTraj's original max−min profile range is not automatically a directional free-energy barrier. Rates require compatible states/saddles,prefactors,defects,T/SOC and detailed balance.

\[
\nabla\cdot(\hat D\nabla u)=0,\qquad f_\alpha=D_{{\rm eff},\alpha}/D_0,\qquad \tau_\alpha=\epsilon_{\rm accessible}/f_\alpha.
\]

The calculated pore factor is dimensionless and normalized by total cross-section. Tau is a transport tortuosity factor,not a squared geometric path-length ratio. Pore electrolyte diffusion is separate from solid-particle Li transport.'''),
      code('''quantities=pd.read_csv(AUDIT/'quantity_contract_v1.csv')
links=pd.read_csv(AUDIT/'scale_coupling_contract_v1.csv')
display(quantities[['quantity','scale','units']])
display(links[['interface','readiness','missing_information']])
display(Image(filename=str(AUDIT/'figures/CP22B_04_scale_coupling_map.png')))'''),
      md('''## 2 · Verified geometry and the bounded pore calculation

The existing binary(613×581×367) and three-phase(252³) crops are **not registered**. Binary label0 is combined pore+CBD accessibility. Three-phase label0 is pore assigned by the reconstructed-CBD model;AM and CBD are blocked in the primary scenario. Native398nm calibration comes from the source page,not TIFF DPI.

One small omega0.99 reconstruction was acquired for the same1-UNCAL condition. Its AM mask is identical to omega0.01 at every voxel,allowing a same-domain reconstruction comparison. The two reconstructions still differ slightly in pore volume and are not experimental CBD ground truth.

Whole-volume phase fractions,6-connected components,percolation and internal voxel-face areas were audited. Halo-checked distance/bottleneck proxies remain voxel-center geometric quantities. Transport uses finite native ROIs,unit-normalized pore coefficient,AM exclusion,face reservoirs and insulating sides. Periodic sides,CBD accessibility,segmentation,ROI size/location and numerical subdivision are explicit sensitivities.'''),
      code('''g=pd.read_csv(AUDIT/'geometry_phase_connectivity.csv')
display(g[['volume','phase','accessible_fraction','components','percolates_z','percolates_y','percolates_x']])
registration=json.loads((AUDIT/'reconstruction_registration_audit.json').read_text())
assert registration['active_material_mask_identical']
assert not registration['existing_binary_vs_three_phase_registered']
display(Image(filename=str(AUDIT/'figures/CP22B_01_geometry_and_field.png')))'''),
      code('''primary=pd.read_csv(AUDIT/'primary_directional_factors.csv')
display(primary[['volume','axis','total_accessible_fraction','factor','tau_factor']].round(3))
assert primary.accepted.all()
display(Image(filename=str(AUDIT/'figures/CP22B_02_CBD_and_BC_sensitivity.png')))'''),
      md('''**Geometry result:** central96³(38.208µm) omega0.01 factors are0.238(z),0.270(y),0.252(x). Registered omega0.99 lowers factors17–21%;a small porosity change also contributes. Periodic sides increase factors3.1–7.2%. Pore-like CBD is a separate conditional accessibility comparison,not measured permeability.

Images and calculations do not supply an absolute D0,electrolyte conductivity,saturation or measured electrode conductivity. Figure sources: [NLR](https://www.nlr.gov/transportation/battery-microstructure-library-data),credit DOE/NLR/ALLIANCE;complete notice retained in `sources/`. Panel captions accompany every PNG/SVG.'''),
      md('''## 3 · Numerical convergence and representativity

The finite-volume routine passes analytic homogeneous/channel/layered limits,symmetry/conservation/energy tests and an independent direct linear-solver check. Sixty-six of69pilot cases meet numerical gates. All three1e-5 loose-CG diagnostics satisfy their solver residual target but fail flux/energy acceptance and remain rejected in the CSV.

**RVE gate fails:** nine of12 predefined size/location tests exceed5%. Native72³ pore locations vary24–26% relative to the largest response. Local2×→3× subdivision of a fixed32³ physical staircase domain changes factors0.76–1.34%,but does not establish full-image mesh convergence or recover unresolved pores. These results remain finite-ROI feasibility outputs;do not scale to seven conditions.'''),
      code('''gates=pd.read_csv(AUDIT/'pore_convergence_gates.csv')
display(gates[['gate','value','limit','passed']].round(4))
assert not pilot['RVE_all_tests_pass']
display(Image(filename=str(AUDIT/'figures/CP22B_03_sampling_and_grid.png')))
results=pd.read_csv(AUDIT/'pore_transport_results.csv')
display(results.loc[~results.accepted,['purpose','axis','rtol','flux_balance_relative','energy_flux_relative','status']])'''),
      md('''## 4 · Separate atomic mobility feasibility

Li2MnSiO4/mp-559240 has a phase-matched Pmn21 parent and two geometry-verified archived source paths. The source defect cell isLi31Mn16Si16O64:127atoms,32Li sites,31modeledLi,one vacancy. This does not calibrate an experimental SOC or stable defect ensemble.

At4.5Å the proposed graph has320 directed events and6 undirected geometric orbits;four orbits lack an archived path reference. Only4exact directed archived references exist;their winding rank is0. Accepted rates and state free energies are both zero. Parent symmetry does not prove equivalence of relaxed magnetic/polaron/defect states. Independent endpoints,saddles,phonons,prefactors and network closure are required before any material KMC.

The original CP18 conditional IS/TS plan is reused. Its7full Hessians at two displacement sizes imply10,668 unreduced force evaluations if state/saddle reuse is later justified;no jobs were launched and hardware cost is unknown.'''),
      code('''display(pd.read_csv(AUDIT/'atomic_network_completeness.csv')[['cutoff_A','candidate_directed_events','candidate_winding_dimension','exact_archived_directed_references','missing_geometric_orbits','accepted_rates']])
display(pd.read_csv(AUDIT/'atomic_input_gates.csv')[['gate','passed','evidence_or_missing_input']])
atomic=json.loads((AUDIT/'atomic_feasibility_summary.json').read_text())
assert atomic['accepted_rates']==0 and atomic['material_mobility_target'] is None
assert not atomic['real_material_KMC_executed']'''),
      md(r'''## 5 · Grain/particle and PFM interfaces

\[
\mathbf D_g^p=\mathbf R_g\mathbf D_g^c\mathbf R_g^T,\qquad
\partial_t c=\nabla\cdot(\mathbf M\nabla\mu_{\rm chem}),\qquad
\partial_t\eta=-L_\eta\delta F/\delta\eta.
\]

Rotation is tested synthetically but supplies no material tensor or orientation. Particle response still needs typed local transport,registered grains,GB partition/transfer,cracks,phase/SOC and surface BC. Electrical mobility is not PFM chemical mobility:with c in mol/m³ and mu_chem in J/mol,M has units mol²/(J·m·s).

The30,519-byte EBSD ZIP-directory probe found one compressedUP2 member and no small separate calibration/indexing files. The member's internal metadata is uninspected. Processed area2 contains rendered images only. No calibrated pattern subset,PC/tilt/phase model or numeric orientation field is verified;no IPF inversion,indexing dependency installation or full archive download was performed.

The PFM functional,molar units,elastic coupling,phase kinetics,BC and dissipation requirements are specified. Material parameters remain missing. No particle material simulation or complete PFM solver was executed.'''),
      code('''display(pd.read_csv(AUDIT/'orientation_feasibility_gates.csv'))
display(pd.read_csv(AUDIT/'PFM_parameter_registry_v1.csv')[['parameter','units','current_availability']])
orientation=json.loads((AUDIT/'orientation_feasibility.json').read_text())
assert not orientation['indexing_attempted']
assert not json.loads((AUDIT/'PFM_interface_v1.json').read_text())['solver_built']'''),
      md('''## 6 · Verification,change record and22C handoff

**All22B changes:** frozen quantity/scale contracts and bounded protocol;one small same-condition CBD image plus EBSD directory metadata;whole-image geometry and69finite-ROI transport cases;atomic source/network/gate audit;orientation feasibility;particle and PFM specifications;20new numerical tests,39unchanged CP18 tests and integration checks;eight reports;four UIUC PNG/SVG figures with captions;this executed notebook;source/output/timing manifests. Previous CP17–22A files remain unchanged.

**22C priority:** qualify larger same-condition ROIs and numerical/segmentation/CBD assumptions before expanding electrode conditions. Resolve a minimal physical electronic/vacancy/IS–TS reference before broad atomic rate acquisition. Obtain calibrated numeric orientation before particle coupling. Preserve the existing XGBoost/AIGINN pipelines;no artificial joined training population was constructed.

[Pore report](Checkpoint22B_Pore_Transport_Report.md) · [Atomic audit](Checkpoint22B_Atomic_Mobility_Feasibility.md) · [Particle physics](Checkpoint22B_Grain_Particle_Physics_Report.md) · [PFM specification](Checkpoint22B_PFM_Coupling_Specification.md) · [Generalization](Checkpoint22B_Generalization_Implications.md) · [Ten answers and22C decision](Checkpoint22B_Go_NoGo_Decision.md) · [Provenance](artifact_provenance_manifest.csv) · [Execution](execution_summary.json)'''),
      code('''verification={name:json.loads((AUDIT/name).read_text()) for name in ['new_physics_tests.json','existing_CP18_test_results.json','integration_test_results.json']}
assert all(v['successful'] for v in verification.values())
display(pd.DataFrame([{'suite':name,'tests':v['tests'],'passed':v['successful']} for name,v in verification.items()]))
print('Checkpoint22B stops at the scientific assessment. No ML training or22C campaign launched.')''')
    ]
    nb=n.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python (project .venv)','language':'python','name':'cp22b'},'language_info':{'name':'python','version':platform.python_version()},'checkpoint':'22B bounded physics feasibility'})
    n.validate(nb);n.write(nb,OUT/'Checkpoint22B_Physics_Feasibility.ipynb');print('Created',len(cells),'cells')
if __name__=='__main__':main()
