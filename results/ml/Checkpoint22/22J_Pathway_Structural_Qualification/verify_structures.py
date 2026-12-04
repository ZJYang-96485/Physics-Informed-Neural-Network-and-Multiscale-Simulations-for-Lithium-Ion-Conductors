"""Independent geometric regression and integrity tests, no physical solver."""
import sys,os,ast,json,re,subprocess,itertools
import numpy as np,pandas as pd,nbformat
from pymatgen.core import Structure
from cp22j_common import *
from geometry import minimum_images,integer_rank,topology,reverse
environment()

def run():
    checks=[]
    def check(name,value,detail):
        checks.append(dict(test=name,passed=bool(value),detail=detail));assert value,(name,detail)
    identity=pd.read_csv(OUT/'pathway_identity_geometry.csv')
    check('four accepted identities traced',set(identity.candidate_id)==set(CANDIDATES) and identity.accepted_22I_identity_verified.all(),
       'Original source IDs, proposal/orbit labels and accepted coordinates retained')
    cross=json.loads(identity.loc[identity.candidate_id.eq('CP22I_P18'),'supercell_vacancy_image'].item())
    resolution=js(OUT/'screening_plan_reconciliation.json')
    check('original 0→18 discrepancy explicitly resolved',cross==[0,0,0] and len(resolution['discrepancies'])==1
       and resolution['discrepancies'][0]['literal_length_A']>13 and not resolution['discrepancies'][0]['new_22J_identity_change'],
       'Prior user-approved basis correction preserved; no silently changed image')
    check('parent/supercell and Li/vacancy vectors close',identity.parent_supercell_vector_residual_A.max()<5e-8
       and identity.specified_vector_residual_A.max()<5e-8
       and all(np.linalg.norm(np.array(json.loads(r.vacancy_Cartesian_displacement_A))+np.array(json.loads(r.Li_Cartesian_displacement_A)))<5e-8 for r in identity.itertuples()),
       'Fractional/image lifts reconstruct Cartesian vectors with opposite Li and vacancy sense')
    for cid in CANDIDATES:
        original=js(I/'endpoint_requests'/f'{cid}.json');m=int(original['mover_index'])
        a,b=[Structure.from_dict(js(OUT/'structures'/f'{cid}_{label}.json')) for label in ['initial','final']]
        assert a.species==b.species and len(a)==127 and a.composition.get_el_amt_dict()=={'Li':31.,'Mn':16.,'Si':16.,'O':64.}
        assert np.linalg.norm(b.cart_coords-a.cart_coords,axis=1).astype(float).size==127
        changed=np.linalg.norm(b.cart_coords-a.cart_coords,axis=1)>1e-7
        assert changed.sum()==1 and changed[m]
        for label,s in [('initial',a),('final',b)]:
            assert np.allclose(s.lattice.matrix,original[label]['lattice_mat'],atol=1e-12,rtol=0)
            assert np.allclose(s.frac_coords,original[label]['coords'],atol=1e-12,rtol=0)
    check('copied endpoint structures preserve exact input contract',True,'Same ordered 127 atoms, 31 Li, common cell and one mover; no coordinate wrap/relaxation')
    correspondence=pd.read_csv(OUT/'atom_correspondence.csv')
    check('all atom identities bijective',len(correspondence)==1016 and correspondence.groupby(['candidate_id','endpoint']).atom_uid.nunique().eq(127).all(),
       'Four paths × two endpoints × 127 immutable atom identities')
    # A genuine triclinic counterexample to independent fractional rounding.
    lattice=np.array([[3.,0.,0.],[2.8,1.,0.],[.2,.3,2.]])
    deltas=np.array([[.49,.49,.37],[17.49,-23.51,4.37],[-.31,.47,-.41]])
    vectors,images,proof=minimum_images(lattice,deltas)
    center=-np.rint(deltas).astype(int)
    offsets=np.array(list(itertools.product(range(-8,9),repeat=3)))
    brute=np.linalg.norm((deltas[:,None,:]+center[:,None,:]+offsets[None,:,:])@lattice,axis=-1).min(1)
    check('triclinic distances match independent exhaustive enumeration',np.allclose(np.linalg.norm(vectors,axis=1),brute,atol=1e-12)
       and proof['outside_box_lower_bound_A']>proof['initial_max_distance_A'],'Unwrapped gauges and skew cell tested against 4913 images per displacement')
    naive=np.linalg.norm((deltas[0]-np.rint(deltas[0]))@lattice)
    check('fractional-rounding counterexample detected',naive-np.linalg.norm(vectors[0])>.1,'Test demonstrates a real nearest-image difference; no claim that source-cell results were wrong')
    diagonal=np.diag([10.,11.,12.]);v,n,p=minimum_images(diagonal,np.array([[.5,0,0],[-.5,0,0],[5.2,-7.1,9.3]]))
    check('boundary ties and integer gauge handled',np.allclose(np.linalg.norm(v[:2],axis=1),5.)
       and np.allclose(v[2],np.array([.2,-.1,.3])@diagonal,atol=1e-12),'Half-cell ties retained without invalidating distances')
    periodic=pd.read_csv(OUT/'periodic_distance_validation.csv')
    check('64 full structural image distance matrices validated',len(periodic)==64 and periodic.certified_complete.all()
       and (periodic.outside_box_lower_bound_A>periodic.initial_max_distance_A).all()
       and periodic.pymatgen_max_abs_difference_A.max()<5e-10,'Eight screened endpoints plus 56 existing initializer images; independent pymatgen distance check')
    diagnostics=pd.read_csv(OUT/'endpoint_structural_diagnostics.csv')
    check('no endpoint coincidences or hidden relaxation',diagnostics.min_interatomic_distance_A.min()>1e-6
       and diagnostics.maximum_nonmover_parent_displacement_A.max()<5e-8 and not diagnostics.DFT_relaxed.any(),
       'Collision check does not become equilibrium or stable-basin acceptance')
    for row in diagnostics.itertuples():
        s=Structure.from_dict(js(OUT/'structures'/f'{row.candidate_id}_{row.endpoint}.json'))
        for cutoff in [2.5,3.,3.5]:
            neighbors=[x for x in s.get_neighbors(s[0],cutoff+1e-10) if x.specie.symbol=='O']
            expected=int(diagnostics[(diagnostics.candidate_id==row.candidate_id)&(diagnostics.endpoint==row.endpoint)][f'O_CN_{cutoff:.1f}A'].item())
            assert len(neighbors)==expected
    check('coordination independently checked by periodic spheres',True,'All eight endpoints, all three explicit cutoffs; no nearest-image duplicate-neighbor assumption')
    check('radial/angle geometry finite and descriptive',np.isfinite(diagnostics[['four_O_CV','quadratic_fractional_radial_distortion','four_O_angle_RMS_from_tetrahedron_deg']]).all().all()
       and diagnostics['O_CN_2.5A'].eq(4).all() and diagnostics['O_CN_3.0A'].eq(4).all() and diagnostics['O_CN_3.5A'].eq(6).all(),
       'Geometric four-nearest-O metrics; no inferred oxidation state')
    comparison=pd.read_csv(OUT/'comparison_to_CP22I_endpoint_descriptors.csv')
    check('CP22I endpoint descriptors numerically retained',comparison.absolute_difference_A.max()<5e-10
       and comparison.CN_3A_independent.eq(comparison.CN_3A_CP22I).all(),'No corrected historical descriptor file required')
    source=pd.read_csv(OUT/'structural_source_registry.csv')
    check('raw sources keep original complete hashes',all(sha(ROOT/r.path)==r.sha256 for r in source.itertuples()),
       'Existing endpoint request, linear and IDPP files only; no source overwritten')
    images=pd.read_csv(OUT/'existing_image_geometry.csv');trajectory=pd.read_csv(OUT/'existing_trajectory_geometry.csv')
    check('only existing intermediate geometry inspected',len(images)==56 and images.groupby(['candidate_id','trajectory_kind']).size().eq(7).all()
       and not images.electronic_energy_available.any() and not images.DFT_transition_state_verified.any(),
       'Four linear/IDPP source pairs, each seven stored images; no electronic evaluation')
    check('trajectory image order and closure verified',(images.CP22I_oriented_image+images.CP18_stored_image).eq(6).all()
       and trajectory.explicit_image_closure_residual_A.max()<1e-7,'Source order reversed to retain CP22I vacancy direction; unwrapped moving-ion winding closes')
    for cid in CANDIDATES:
        rows=trajectory[trajectory.candidate_id.eq(cid)].set_index('trajectory_kind')
        assert rows.loc['IDPP_only','minimum_Li_O_contact_A']>rows.loc['linear','minimum_Li_O_contact_A']
        assert rows.loc['IDPP_only','maximum_nonmover_displacement_from_IS_A']>.1
    check('IDPP contact gain distinguished from framework distortion',True,'Observed geometric changes only, not surrogate-force or DFT convergence acceptance')
    symmetry=pd.read_csv(OUT/'symmetry_tolerance_audit.csv');pairs=pd.read_csv(OUT/'pairwise_path_symmetry.csv')
    cross=pairs[pairs.pathway_A.ne(pairs.pathway_B)]
    check('four path representatives distinct at every tolerance',len(cross)==48 and cross.distinct_finite_cell_geometric_orbits.all(),
       'Same/symmetry/reverse distinctions checked without relying on hop length')
    primary=symmetry[symmetry.primary_geometric_protocol]
    check('six registered source-cell orbits reproduced',pd.read_csv(OUT/'six_orbit_reconstruction.csv').independent_reconstruction_matches_CP22F.all()
       and primary.full_species_operations.eq(32).all() and sorted(primary.explicit_with_reverse_members)==[32,64,64,64],
       'Full 128-species geometry, explicit periodic image lifts, 0.01 Å convention')
    full=Structure.from_dict(js(G/'structures/mp559240_pristine128_unrelaxed.json'));symbols=np.array([s.specie.symbol for s in full])
    maps=js(OUT/'full_species_symmetry_maps.json')
    for tolerance,records in maps.items():
        for record in records:
            perm=np.array(record['full_species_permutation']);lift=np.array(record['image_lifts']);rotation=np.array(record['rotation']);translation=np.array(record['fractional_translation'])
            assert len(set(perm))==128 and np.array_equal(symbols,symbols[perm])
            residual=(full.frac_coords@rotation.T+translation-full.frac_coords[perm]-lift)@full.lattice.matrix
            assert np.linalg.norm(residual,axis=1).max()<=float(tolerance)+1e-10
    check('full-species permutations and integer lifts independently close',True,'Every stored operation checked directly from coordinate algebra')
    operations=symmetry.groupby('symmetry_tolerance_A').full_species_operations.first().tolist()
    check('symmetry tolerance sensitivity retained',operations==[4,4,8,32] and primary.endpoint_vacancy_sites_geometrically_equivalent.all(),
       'Ideal endpoint site symmetry at 0.01 Å is not a relaxed-state or rate-equivalence claim')
    check('integer winding rank handles dependent cycles',integer_rank([(1,0,0),(2,0,0)])==1
       and integer_rank([(1,0,0),(0,1,0),(1,1,0)])==2 and integer_rank([(1,0,0),(0,1,0),(0,0,1)])==3,
       'Exact cross-product/dot-product rank; no floating-rank threshold')
    # Disconnected one-dimensional components must not be joined into a fake 2D path.
    graph={(0,0,(1,0,0)),(0,0,(-1,0,0)),(1,1,(0,1,0)),(1,1,(0,-1,0))}
    t=topology(2,graph)
    check('disconnected winding components kept separate',t['max_component_dimension']==1 and t['quotient_component_count']==2,
       'Graph geometry diagnostic only; no KMC or assigned rates')
    network=pd.read_csv(OUT/'independent_network_priority_audit.csv')
    p25=network[(network.candidate_id=='CP22I_P25')&network.assumption.eq('archived_orbits_geometry_only')].iloc[0]
    check('both CP22I network assumptions reproduced',p25.base_winding_rank==2 and p25.after_winding_rank==3
       and p25.base_components==2 and p25.after_components==1 and js(OUT/'symmetry_network_summary.json')['CP22I_network_priorities_reproduced'],
       'Exact reference coverage and ideal orbit expansion remain distinct hypotheses')
    sensitivity=pd.read_csv(OUT/'symmetry_tolerance_network_sensitivity.csv')
    check('priority interpretation includes tolerance limitation',len(sensitivity)==32
       and sensitivity[sensitivity.symmetry_tolerance_A.eq(.0001)].after_winding_rank.max()==0,
       'Third-direction inference is conditional on the retained approximate-symmetry convention')
    readiness=pd.read_csv(OUT/'DFT_readiness_matrix.csv');decision=js(OUT/'qualification_decision.json')
    check('all statuses explicit and no physical readiness promoted',len(readiness)==4
       and readiness.structural_qualification_status.eq('Qualified with limitations').all()
       and not readiness.directional_NEB_ready.any() and not readiness.transition_state_available.any()
       and not readiness.physical_calculation_authorized.any() and decision['status_counts']['Qualified with limitations']==4,
       'No missing energetics replaced by source initializers or a geometric midpoint')
    ranks=pd.read_csv(OUT/'ranked_investigations.csv')
    check('registered priority pair and third-direction link retained',set(ranks[(ranks.assumption=='exact_reference_coverage')&(ranks.CP22J_structural_priority_tier==1)].candidate_id)=={'CP22I_P16','CP22I_P18'}
       and ranks[(ranks.assumption=='geometric_orbit_expansion')&(ranks.CP22J_structural_priority_tier==1)].candidate_id.tolist()==['CP22I_P25'],
       'No structural evidence breaks the paired long-path tier; no ML or energy reranking')
    logs=[];env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',PYTHONPATH=str(ROOT))
    for name in ['test_checkpoint18_batch_periodic.py','test_checkpoint18_identifiers.py']:
        result=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests/transport','-p',name,'-v'],cwd=ROOT,
            env=env,text=True,capture_output=True,timeout=60)
        logs.append(name+'\n'+result.stdout+result.stderr);assert result.returncode==0,logs[-1]
    (OUT/'existing_test_log.txt').write_text('\n'.join(logs))
    check('six existing geometric regression tests pass',True,'Prior relevant periodic/identifier tests only; no old checkpoint main or simulation')
    for path in OUT.glob('*.py'):
        tree=ast.parse(path.read_text())
        assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ['fit','fit_transform','backward','get_potential_energy','get_forces'] for n in ast.walk(tree)),path
        assert not any(isinstance(n,ast.Import) and any(a.name.split('.')[0] in ['torch','xgboost','alignn'] for a in n.names) for n in ast.walk(tree)),path
    check('no model/energy/force execution hooks introduced',True,'Static geometry, source parsing and review code only')
    nb=nbformat.read(OUT/'Checkpoint22J_Review.ipynb',as_version=4);cells=[c for c in nb.cells if c.cell_type=='code']
    check('review notebook executed successfully',all(c.execution_count for c in cells) and not any(o.output_type=='error' for c in cells for o in c.outputs),
       f'{len(cells)} table/figure review cells; no source audit or physical calculation inside notebook')
    figures=list((OUT/'figures').glob('*.png'))
    check('reproducible figures include vectors and captions',len(figures)==3 and all(p.with_suffix('.svg').exists() and (p.parent/(p.stem+'_caption.md')).exists() for p in figures),
       'UIUC colors; geometric contact and symmetry figures do not imply energies or rates')
    preserved=preserve()
    report=OUT/'Checkpoint22J_Structural_Qualification_Report.md'
    for target in re.findall(r'\]\(([^)]+)\)',report.read_text()):
        if target.startswith('http') or target=='verification_tests.json':continue
        assert (OUT/target.split('#',1)[0]).exists(),target
    check('review report links resolve',True,'No duplicate historical report or placeholder evidence')
    check('all previous checkpoints and HEAD unchanged',not preserved['changed_prior_files'] and not preserved['outside_checkpoint_changes']
       and preserved['HEAD_unchanged'],f"{preserved['protected_files']} complete file hashes preserved")
    dump('verification_tests.json',dict(verified_UTC=now(),test_count=len(checks),passed=len(checks),failed=0,existing_tests=6,
        model_fits=0,model_inference=0,physical_calculations=0,tests=checks))
    print(json.dumps(dict(checks=len(checks),passed=len(checks),existing_tests=6,protected_files=preserved['protected_files'])))
if __name__=='__main__':run()
