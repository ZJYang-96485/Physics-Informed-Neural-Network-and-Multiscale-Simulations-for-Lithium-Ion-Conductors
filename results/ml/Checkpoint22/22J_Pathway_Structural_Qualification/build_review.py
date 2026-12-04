"""Review-only structural report, reproducible figures and executed notebook."""
import os,sys,json,argparse
import numpy as np,pandas as pd
from cp22j_common import *
environment()
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,ListedColormap,BoundaryNorm
import nbformat as nbf
N='#13294B';O='#E84A27';GREY='#707372';BLUE='#5A83AD'
LABELS={'CP22I_P08':'0 → 8','CP22I_P16':'0 → 16','CP22I_P18':'0 → 18','CP22I_P25':'0 → 25'}
def csv(name):return pd.read_csv(OUT/name)
def table(d):return d.to_markdown(index=False,floatfmt='.6f')
def save(fig,name,caption):
    (OUT/'figures').mkdir(exist_ok=True)
    for ext in ['png','svg']:fig.savefig(OUT/'figures'/f'{name}.{ext}',dpi=300,facecolor='white')
    plt.close(fig);(OUT/'figures'/f'{name}_caption.md').write_text(caption+'\n')

def figures():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':N,'axes.labelcolor':N,
       'axes.titlecolor':N,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
    identity=csv('pathway_identity_geometry.csv').set_index('candidate_id');ends=csv('endpoint_structural_diagnostics.csv')
    fig=plt.figure(figsize=(11.3,5.4));left=fig.add_axes([.03,.23,.40,.64],projection='3d');right=fig.add_axes([.58,.23,.39,.64])
    for cid,color in zip(CANDIDATES,[N,O,BLUE,GREY]):
        v=np.array(json.loads(identity.loc[cid,'vacancy_Cartesian_displacement_A']))
        left.quiver(0,0,0,*v,color=color,lw=2,arrow_length_ratio=.12,label=f'{LABELS[cid]}  ({np.linalg.norm(v):.3f} Å)')
    left.scatter(0,0,0,c='black',s=24)
    left.set(xlim=(-4,4),ylim=(-4,4),zlim=(-4,4),xticks=[-3,0,3],yticks=[-3,0,3],zticks=[-3,0,3],
       xlabel='Cartesian x (Å)',ylabel='Cartesian y (Å)',zlabel='Cartesian z (Å)',title='A   Verified vacancy displacement vectors')
    for axis in [left.xaxis,left.yaxis,left.zaxis]:axis.label.set_size(8)
    left.tick_params(labelsize=8);left.set_box_aspect([1,1,1]);left.view_init(elev=24,azim=-55)
    left.legend(loc='upper left',bbox_to_anchor=(-.02,-.10),fontsize=8,ncols=2,frameon=False)
    values=[]
    for i,cid in enumerate(CANDIDATES):
        for endpoint,color,offset in [('initial',N,-.12),('final',O,.12)]:
            row=ends[(ends.candidate_id==cid)&(ends.endpoint==endpoint)].iloc[0]
            radii=np.array(json.loads(row.four_nearest_O_distances_A));values.extend(radii)
            right.plot([i+offset]*2,[radii.min(),radii.max()],color=color,lw=1.2)
            right.scatter(np.repeat(i+offset,4),radii,c=color,s=30,label=endpoint.capitalize()+' endpoint' if i==0 else None,zorder=3)
    right.set(xticks=range(4),xticklabels=[LABELS[c] for c in CANDIDATES],ylabel='Four nearest moving-Li–O distances (Å)',
       title='B   Unrelaxed endpoint first-shell geometry',ylim=(min(values)-.012,max(values)+.020))
    right.legend(frameon=False,fontsize=8,loc='upper left');right.grid(axis='y',alpha=.15)
    save(fig,'CP22J_01_verified_vectors_and_endpoint_shells',
       'Independent reconstruction of vacancy vectors in the actual 2×2×1 source cell and the four nearest O neighbors of the moving Li at both unrelaxed endpoints. The Li displacement is opposite to the vacancy vector. Four marks per endpoint are four neighbor distances; connecting segments are their ranges, not statistical error bars. All moving Li have geometric O counts of four within both 2.5 and 3.0 Å, increasing to six at 3.5 Å. Similar endpoint shells do not establish path equivalence or stable defect basins. Source: pathway_identity_geometry.csv and endpoint_structural_diagnostics.csv. No structures were relaxed.')
    images=csv('existing_image_geometry.csv');fig,axes=plt.subplots(2,2,figsize=(10.6,7.0),sharex=True,sharey=True,layout='constrained')
    contact_limits=(min(1.15,images.min_interatomic_distance_A.min()-.06),images.nearest_moving_Li_O_A.max()+.08)
    for number,(ax,cid) in enumerate(zip(axes.flat,CANDIDATES)):
        for kind,color,style,marker,label in [('linear',N,'--','o','Stored linear: nearest Li–O'),('IDPP_only',O,'-','s','Stored IDPP: nearest Li–O')]:
            g=images[(images.candidate_id==cid)&(images.trajectory_kind==kind)].sort_values('CP22I_oriented_image')
            ax.plot(g.CP22I_oriented_image,g.nearest_moving_Li_O_A,ls=style,marker=marker,c=color,lw=1.6,ms=4,label=label)
            if kind=='IDPP_only':ax.plot(g.CP22I_oriented_image,g.min_interatomic_distance_A,':',c=GREY,lw=1.3,label='Stored IDPP: shortest atom pair')
        ax.set(title=f'{chr(65+number)}   Vacancy {LABELS[cid]}',xticks=range(7),ylim=contact_limits)
        ax.grid(alpha=.15)
        if number%2==0:ax.set_ylabel('Periodic contact distance (Å)')
        if number>=2:ax.set_xlabel('Existing image index (CP22I direction)')
    handles,labels=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside upper center',ncols=3,fontsize=8,frameon=False)
    save(fig,'CP22J_02_existing_initializer_contacts',
       'Contact diagnostics from the existing seven-image linear and seven-image IDPP-only files for each path, reversed in order to express the accepted CP22I vacancy direction. No images are generated, interpolated or optimized in CP22J. IDPP increases the nearest moving-Li–O distances relative to the linear proposals, but the shortest total pair becomes Si–O and nonmover atoms can shift by about 0.31–0.37 Å. These are surrogate geometry changes, not electronic-energy, force, transition-state or NEB-convergence evidence. Image index is not a validated reaction coordinate. Source: existing_image_geometry.csv and existing_trajectory_geometry.csv.')
    sym=csv('symmetry_tolerance_audit.csv');net=csv('symmetry_tolerance_network_sensitivity.csv')
    tolerances=[.0001,.001,.003,.01]
    counts=sym.pivot(index='candidate_id',columns='symmetry_tolerance_A',values='explicit_with_reverse_members').loc[CANDIDATES,tolerances]
    ranks=net[net.assumption.eq('archived_orbits_geometry_only')].pivot(index='candidate_id',columns='symmetry_tolerance_A',values='after_winding_rank').loc[CANDIDATES,tolerances]
    fig,axes=plt.subplots(1,2,figsize=(10.7,4.4),layout='constrained')
    for ax,array,title,cmap,norm in [(axes[0],counts,'A   Geometric orbit members, with reverses',LinearSegmentedColormap.from_list('navy',['#f5f6f8',N]),None),
       (axes[1],ranks,'B   Winding rank after added orbit',ListedColormap(['#f0f1f3','#9AB3CD',N,O]),BoundaryNorm([-.5,.5,1.5,2.5,3.5],4))]:
        image=ax.imshow(array,cmap=cmap,norm=norm,aspect='auto')
        ax.set_xticks(range(4),['0.0001','0.001','0.003','0.01']);ax.set_yticks(range(4),[LABELS[c] for c in CANDIDATES])
        ax.set(xlabel='Full-species symmetry tolerance (Å)',title=title)
        for i in range(4):
            for j in range(4):
                value=int(array.iloc[i,j]);color='white' if (ax is axes[0] and value>40) or (ax is axes[1] and value>=2) else N
                ax.text(j,i,str(value),ha='center',va='center',color=color,fontsize=12)
    save(fig,'CP22J_03_symmetry_and_coverage_sensitivity',
       'Numerical-tolerance sensitivity on the unchanged full-species pristine 128-atom cell. Allowed operations increase from 4 to 32 over 0.0001–0.01 Å; the four candidate representatives remain pairwise distinct, but orbit multiplicities and inferred winding closure change. The right panel uses the separately symmetry-expanded archived-orbit geometric baseline at each tolerance, so its reference graph also changes. At the registered 0.01 Å convention, 0→25 adds the third winding direction and joins two components. Tighter-tolerance differences are not evidence of a physical phase transition, and no tolerance establishes magnetic/polaron or rate equivalence. Source: symmetry_tolerance_audit.csv and symmetry_tolerance_network_sensitivity.csv.')

def report():
    identity=csv('pathway_identity_geometry.csv');readiness=csv('DFT_readiness_matrix.csv')
    endpoint=csv('endpoint_structural_diagnostics.csv');traj=csv('existing_trajectory_geometry.csv')
    sym=csv('symmetry_tolerance_audit.csv');network=csv('independent_network_priority_audit.csv')
    runtime=js(OUT/'geometry_audit_execution.json')
    text=f'''# Checkpoint 22J — Li₂MnSiO₄ pathway geometry and structural qualification

**Decision: all four pathways are qualified with limitations for further structural/DFT input preparation. None is ready for directional NEB or physical barrier interpretation.** All source identities, endpoint correspondence and canonical periodic vectors are verified independently. No current path is rejected as a duplicate or an inconsistent endpoint pair; no equilibrium, saddle, energy, force or kinetic evidence is manufactured.

| Decision category | Number of pathways |
|---|---:|
| Structurally qualified without outstanding limitations | 0 |
| Qualified with limitations | 4 |
| Not qualified | 0 |
| Insufficient information for geometric identity | 0 |

Definitions are frozen in [the scope file](qualification_scope.json). “Qualified with limitations” means useful, traceable geometric inputs exist, while unrelaxed structures and initializer-only paths prevent physical acceptance. Missing energetic evidence is listed separately from missing geometric identity. Start with the [executed review notebook](Checkpoint22J_Review.ipynb) and [readiness matrix](DFT_readiness_matrix.csv).

## 1. Preservation and source inspection

The starting HEAD is `0a15b69911153199280777998f621bcc91ad0c53`, with a clean working tree. The fresh [baseline](preservation_baseline.json) includes inherited and tracked CP18–22I artifacts, frozen models/datasets and ignored PP identities. Prior reports and notebook narratives were inspected without executing their training or simulation cells. All new outputs are isolated in CP22J; [preservation verification](preservation_verification.json) and [source hashes](source_provenance_manifest.csv) document the boundary.

Exact CP22I endpoint requests are recovered from their frozen hashes, then converted into eight [reviewable structure JSONs](structures/) without changing coordinates. The CP18 parent, G native/supercell mapping, CP18 linear and IDPP files, F six-orbit index and I accepted image clarification provide independent cross-checks. No formula-only correspondence or unmatched structures are substituted.

## 2. Exact identity and the original-plan discrepancy

{table(identity[['candidate_id','native_parent_target','parent_image','vacancy_FS_site','supercell_vacancy_image','hop_length_A']])}

All endpoints contain the same ordered 127 atoms, Li31Mn16Si16O64, in one common cell. Vacancy motion is 0→target, while the sole moving Li travels oppositely. CP18 stored the reverse convention: Li 0→target, vacancy target→0. CP22I exchanged the endpoints and preserved the same Li atom UID; an atom identity is not the identity of its currently occupied site. Species-aware site assignment independently recovers vacancy 0 initially and vacancy 8/16/18/25 finally.

The original 22I brief paired supercell target 18 with image (1,0,0). That translation is already embedded in site 18. Literal addition would give a 13.147476 Å edge instead of 4.463038 Å. The user explicitly approved parent 0→4 image (1,0,0) → supercell 0→18 image (0,0,0) during CP22I. CP22J verifies and preserves that resolution; it introduces no new correction. See [plan reconciliation](screening_plan_reconciliation.json), [fractional/Cartesian vectors](pathway_identity_geometry.csv) and [atom correspondence](atom_correspondence.csv). The proposal suffixes 00/01/02/03 map to source-cell orbit IDs SCF00/SCF02/SCF03/SCF05; those naming schemes are not interchangeable.

With row-vector cell convention and supercell matrix M=diag(2,2,1), Lₛ=M Lₚ and a supercell image nₛ lifts to parent image t_target−t_source+nₛM. Both bases reconstruct the same Cartesian vacancy vector; its negative matches the requested Li vector. This explicitly handles 0→25 crossing the b boundary as well as the clarified 0→18 edge.

## 3. Endpoint structural checks

{table(endpoint[['candidate_id','endpoint','nearest_O_distance_A','O_CN_2.5A','O_CN_3.0A','O_CN_3.5A','four_O_CV','four_O_angle_RMS_from_tetrahedron_deg']])}

Every endpoint has a minimum interatomic distance of approximately 1.653053 Å (Si–O) and nearest moving-Li–O distance about 1.967 Å. No coincident atoms are found. Nonmoving atoms agree with the pristine parent-derived site positions to source serialization precision, confirming that these vacancy configurations have **not** undergone defect relaxation. All moving Li have four O neighbors at 2.5 and 3.0 Å, and six at 3.5 Å; coordination therefore retains its stated cutoff.

The four-nearest-O radial CV is about 0.0117–0.0118, with six-angle RMS deviation about 2.34° from the ideal tetrahedral angle. These are descriptive geometric measures, not force convergence, oxidation states, equilibrium proof or bond assignments. Nearly identical endpoint shells do not imply equivalent migration edges.

## 4. Independent periodic and symmetry audit

A new periodic-image search uses a singular-value completeness bound rather than assuming fractional rounding is exact. If reduced fractions lie in [−1/2,1/2], every unsearched offset outside [−R,R]³ is at least σ_min(L)(R+1/2) away in Cartesian length. R is chosen so that this bound exceeds all initial candidates. Pair distances are independently compared with pymatgen's periodic distance implementation for all **{runtime['complete_pair_distance_matrices_validated']}** endpoint/initializer structural images; maximum difference is **{runtime['maximum_PBC_reference_difference_A']:.2e} Å**. The independent endpoint values agree with CP22I, so no corrected historical descriptor file is needed. See [PBC validation](periodic_distance_validation.csv) and [descriptor comparison](comparison_to_CP22I_endpoint_descriptors.csv).

Full-species symmetry operations use bijective Hungarian site correspondence and explicit integer image lifts, with no inherited orbit/topology routine. At the retained 0.01 Å convention, 32 operations reproduce all six source-cell orbits and all 320 directed 4.5 Å candidate edges. The four screened representatives are pairwise distinct, including reversal/symmetry checks, at every tested tolerance. 0→16 and 0→18 have nearly equal lengths but are not duplicate finite-cell geometric paths. Each candidate endpoint vacancy belongs to the same ideal site orbit at 0.01 Å; this does not certify relaxed/electronic basin or forward/reverse kinetic equivalence. Only 0→8 has its reverse in the same directed operation orbit at that convention.

**Additional limit:** operations increase from 4 at 0.0001/0.001 Å, to 8 at 0.003 Å, to 32 at 0.01 Å. Orbit sizes and expanded-network winding closure consequently change. This is numerical symmetry sensitivity of the unchanged coordinates, not evidence of a phase transition. [Pairwise path relations](pairwise_path_symmetry.csv), [site equivalence](endpoint_vacancy_site_symmetry.csv), [full operation/image mappings](full_species_symmetry_maps.json) and [tolerance/network sensitivity](symmetry_tolerance_network_sensitivity.csv) retain the details. Re-enumeration after an accepted relaxation is essential before physical event/rate reuse.

## 5. Available intermediates and potentially problematic contacts

{table(traj[['candidate_id','trajectory_kind','minimum_Li_O_contact_A','minimum_all_pair_distance_A','maximum_nonmover_displacement_from_IS_A']])}

There are seven existing linear and seven existing IDPP-only images per path, with five interior configurations in each. The stored order is reversed solely to align with the CP22I vacancy direction. Common cells, atom ordering, endpoint agreement and the accumulated moving-Li image displacement are checked throughout. No new intermediate is interpolated or optimized.

Linear images compress moving-Li–O contacts to about 1.264–1.639 Å, versus about 1.967 Å at the endpoints. The existing IDPP configurations increase those contacts to about 1.725–1.939 Å, but other atoms move by up to about 0.307–0.369 Å and the minimum overall contacts become Si–O, about 1.557–1.596 Å. Both the moving-ion neighborhood and framework therefore need future physical review. No universal rejection bond length or barrier is inferred from these distances. The [concern registry](structural_concern_registry.csv) separates short contacts, surrogate distortions, unrelaxed endpoints and symmetry limits.

The inspected files contain no electronic energies or DFT force arrays. IDPP's historical surrogate stopping metric is not DFT force convergence. No transition-state structure or highest-electronic-energy image is established for these four missing orbits; a geometric midpoint cannot supply it. The two archived DFT reference paths belong to different orbits and are not substitutes. See [image-by-image diagnostics](existing_image_geometry.csv), [trajectory qualification](existing_trajectory_geometry.csv) and [availability](intermediate_structure_availability.csv).

## 6. DFT priorities under the two retained assumptions

{table(network[['candidate_id','assumption','base_winding_rank','after_winding_rank','base_components','after_components']])}

Under **exact-reference coverage**, 0→16 and 0→18 remain the shared highest tier: their ideal candidate-orbit additions raise rank 0 to 2 relative to the four literal archived directed events. Structure does not resolve this pair. CP22I's tiny model-disagreement tie-break is preserved as history, not used as a structural ordering.

Under **geometric archived-orbit expansion**, 0→25 remains the leading missing link at 0.01 Å: it joins two components and raises rank 2 to 3. No structural integrity failure changes either registered tier. However, these priorities are conditional on their symmetry-expansion assumptions. The third-direction closure is not reproduced across all tighter tolerances, and even the primary scenario assumes ideal expansion of the new candidate orbit. Integer winding rank is checked exactly, but no physical rates, energies or symmetry transfers are accepted. The full unweighted geometric graph is not a qualified kinetic network.

The [ranked investigations](ranked_investigations.csv) preserve both scenarios independently: top pair → 0→25 → short 0→8 for exact references; 0→25 → the paired long paths → short 0→8 for ideal orbit closure. No lowest-ML-range selection, new model result or relative runtime estimate is introduced.

## 7. Readiness and next investigation

{table(readiness[['candidate_id','structural_qualification_status','geometric_input_preparation_possible','independent_DFT_stable_endpoints_available','transition_state_available','directional_NEB_ready']])}

All four are meaningful, independent geometric candidate edges and suitable for further **input preparation with limitations**. Reliable directional barriers require accepted common-cell defect minima, endpoint energies/forces, consistent electronic/magnetic/polaron branches and an accepted saddle/path. Current endpoints alone do not supply these quantities. CP22H's archived QE/build qualification remains pending; no WSL2 probe, installation, configuration or physical job occurs here.

The next scientific investigation is to qualify the parent/electronic cohort, then independently establish the intended vacancy basins in one common accepted cell after separate authorization. Track occupancy, force convergence, local distortions and electronic states; rebuild atom/image/symmetry maps if relaxation changes them. Only then propose directional NEB and compatible reverse barriers. No phonon, mobility, conductivity or synthesis-stability label is generated in this checkpoint.

All changes are documented in the new executed notebook and full [source/artifact manifests](artifact_provenance_manifest.csv). [Tests](verification_tests.json) and [actual work time](execution_summary.json) record the scope. Previous frozen checkpoints remain unchanged. **Stop for review.**
'''
    (OUT/'Checkpoint22J_Structural_Qualification_Report.md').write_text(text)

def notebook():
    md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
    cells=[md('''# Checkpoint 22J — Li₂MnSiO₄ structural pathway qualification
**Decision: four pathways qualified with limitations.** Exact geometric identity is verified; independent stable defect minima and physical transition states remain unavailable.

This notebook documents all CP22J changes: fresh preservation; source/label reconciliation; copied endpoint geometry; independent complete periodic-image distances; full-species/image-aware symmetry; existing linear/IDPP intermediate inspection; contact and framework-distortion diagnostics; symmetry-tolerance sensitivity; two independent DFT priority scenarios; explicit readiness statuses and reproducibility. No previous notebook is edited, no model is fitted/queried, and no new structure optimization or physical simulation is run.'''),
      code('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display,Image,Markdown
P=Path.cwd()
def csv(n): return pd.read_csv(P/n)
def js(n): return json.loads((P/n).read_text())
def figure(name):
    display(Image(filename=str(P/'figures'/(name+'.png'))))
    display(Markdown((P/'figures'/(name+'_caption.md')).read_text()))
display(js('qualification_decision.json'))
assert not js('qualification_decision.json')['physical_calculation_authorized']'''),
      md('''## 1. Recover exact pathway identities
All four endpoint pairs contain the same ordered 127 atoms and 31 Li, with one moving Li and one vacancy. The vacancy moves 0→target while Li moves oppositely. The preserved moving atom UID is distinct from its occupied site. Parent 0→4 image (1,0,0) already maps to supercell site 18; its accepted supercell image is (0,0,0). The user resolved the original brief's double-counted translation during CP22I. No new identity correction is made here.'''),
      code('''display(csv('pathway_identity_geometry.csv')[['candidate_id','native_parent_target','parent_image','vacancy_FS_site','supercell_vacancy_image','Li_fractional_displacement','Li_Cartesian_displacement_A','hop_length_A','literal_brief_length_A']])
display(js('screening_plan_reconciliation.json'))
assert csv('pathway_identity_geometry.csv').accepted_22I_identity_verified.all()'''),
      md('''## 2. Independently verify endpoint geometry
The shortest overall pair is Si–O near 1.653 Å; nearest moving-Li–O distances are near 1.967 Å. Coordination counts are explicitly cutoff-dependent (four at 2.5/3.0 Å; six at 3.5 Å). Four-nearest-O radial/angle descriptors are descriptive geometry, not equilibrium or oxidation-state evidence. Nonmoving coordinates still match the parent-derived positions: vacancy endpoints have not been relaxed.'''),
      code('''display(csv('endpoint_structural_diagnostics.csv')[['candidate_id','endpoint','vacancy_site','min_interatomic_distance_A','nearest_O_distance_A','O_CN_2.5A','O_CN_3.0A','O_CN_3.5A','four_O_CV','four_O_angle_RMS_from_tetrahedron_deg']])
display(csv('comparison_to_CP22I_endpoint_descriptors.csv'))
display(js('geometry_audit_execution.json'))
figure('CP22J_01_verified_vectors_and_endpoint_shells')'''),
      md('''## 3. Periodic images and path independence
A new image search uses a smallest-singular-value bound to prove that unsearched images cannot be nearer; it is cross-checked against pymatgen over all 64 endpoint/initializer images. Full-species symmetry uses bijective atom assignment plus integer image lifts. All four paths are distinct, including reverse/path tests, at all four numerical tolerances. At the preserved 0.01 Å convention, all six orbits and CP22I network results are independently reproduced. Geometric site equivalence is not energy, magnetic, polaron or rate equivalence.'''),
      code('''sym=csv('symmetry_tolerance_audit.csv')
display(sym[['candidate_id','symmetry_tolerance_A','full_species_operations','explicit_with_reverse_members','endpoint_vacancy_sites_geometrically_equivalent']])
pair=csv('pairwise_path_symmetry.csv')
display(pair[pair.symmetry_tolerance_A.eq(.01)].pivot(index='pathway_A',columns='pathway_B',values='symmetry_equivalent_allowing_reverse'))
display(csv('six_orbit_reconstruction.csv'))
figure('CP22J_03_symmetry_and_coverage_sensitivity')'''),
      md('''## 4. Existing intermediates are geometric initializers
Each path has seven stored linear and seven stored IDPP-only images; their five interior geometries are now inspected without interpolation or optimization. Linear Li–O contacts are compressed, and IDPP increases the nearest Li–O distances while moving other atoms and compressing some Si–O pairs. No electronic energies, DFT forces, physical saddle or highest-energy image is available. The geometric midpoint is not substituted for a transition state.'''),
      code('''display(csv('existing_trajectory_geometry.csv')[['candidate_id','trajectory_kind','minimum_Li_O_contact_A','minimum_all_pair_distance_A','maximum_nonmover_displacement_from_IS_A','maximum_framework_displacement_from_IS_A','maximum_other_Li_displacement_from_IS_A','explicit_image_closure_residual_A']])
display(csv('intermediate_structure_availability.csv'))
figure('CP22J_02_existing_initializer_contacts')'''),
      md('''## 5. Preserve both DFT priority assumptions
At 0.01 Å, exact-reference coverage retains 0→16/0→18 as a shared top tier. Ideal archived-orbit expansion retains 0→25 as the third-direction link. No structural integrity failure changes these tiers; the tiny historical model-based tie-break between the long paths is not a structural result. Operation/orbit counts and winding closure vary with numerical tolerance, so neither priority is a tolerance-independent kinetic conclusion. Rebuild and justify symmetry after accepted relaxation.'''),
      code('''display(csv('ranked_investigations.csv')[['assumption','candidate_id','CP22I_numeric_rank','CP22J_structural_priority_tier','structural_status','required_symmetry_convention_A']])
display(csv('independent_network_priority_audit.csv')[['candidate_id','assumption','base_winding_rank','after_winding_rank','base_components','after_components']])
display(csv('DFT_readiness_matrix.csv')[['candidate_id','structural_qualification_status','independent_DFT_stable_endpoints_available','transition_state_available','directional_NEB_ready','physical_calculation_authorized']])'''),
      md('''## 6. Review handoff
**Qualified with limitations: 4; structurally qualified without outstanding limitations: 0; not qualified: 0; insufficient geometric identity information: 0.** Geometry is adequate for further input preparation; physical interpretation needs independent defect minima, energies/forces, a common electronic/magnetic/polaron cohort, accepted transition states and path convergence.

No XGBoost/AIGINN fitting or inference, QE/WSL work, DFT/NEB/phonon/MD/KMC job, new intermediate generation, synthetic mobility label, commit or push occurs. Prior checkpoints remain read-only. The source and artifact manifests, tests, concern registry and execution record accompany this notebook. Stop for review before any physical calculation.'''),
      code('''display(js('qualification_decision.json')['status_counts'])
display(js('geometry_audit_execution.json'))
display(js('symmetry_network_summary.json'))
assert csv('DFT_readiness_matrix.csv').structural_qualification_status.eq('Qualified with limitations').all()
assert not csv('DFT_readiness_matrix.csv').directional_NEB_ready.any()
print('Structural review complete; no model or physical calculations.')''')]
    nbf.write(nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3 (structural review)','language':'python'},
       'language_info':{'name':'python','version':sys.version.split()[0]},'checkpoint':'22J','physical_calculations':False,'model_fitting':False}),OUT/'Checkpoint22J_Review.ipynb')

def execute():
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    (OUT/'runtime').mkdir(exist_ok=True);os.chdir(OUT)
    km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,ip='runtime/k',connection_file=str(OUT/'runtime/kernel.json'))
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    nb=nbf.read(OUT/'Checkpoint22J_Review.ipynb',as_version=4);start=now()
    try:
        NotebookClient(nb,timeout=120,resources={'metadata':{'path':str(OUT)}},km=km).execute(env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'))
        nbf.write(nb,OUT/'Checkpoint22J_Review.ipynb')
        dump('notebook_execution.json',dict(started_UTC=start,finished_UTC=now(),executed=True,
            code_cells=sum(c.cell_type=='code' for c in nb.cells),errors=0,transport='IPC',model_fits=0,physical_calculations=0))
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)
def main():
    p=argparse.ArgumentParser();p.add_argument('--execute',action='store_true');a=p.parse_args()
    if a.execute:execute()
    else:figures();report();notebook()
if __name__=='__main__':main()
