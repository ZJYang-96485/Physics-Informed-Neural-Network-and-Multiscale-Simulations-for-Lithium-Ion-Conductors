"""Meaningful lineage, geometry, domain, arithmetic and preservation checks.

No model fit or model/encoder inference is performed by these checks. One
physical descriptor reversal is checked through the original input interface.
"""
import sys,json,copy,re,ast,subprocess,os
import numpy as np,pandas as pd,nbformat
from cp22i_common import *
environment()
from audit_domain import weighted_quantile,normalize

def main():
    checks=[]
    def check(name,value,detail):
        checks.append(dict(test=name,passed=bool(value),detail=detail));assert value,(name,detail)
    module=inference_module()
    assignment=pd.read_csv(D/'validation_assignments.csv');training=assignment[assignment.outer_fold.ne(2)]
    ids=set(training.source_record_id);groups=set(training.fit_group)
    check('exact outer-training population',len(ids)==1325 and len(groups)==661 and GROUP not in groups,'No mp-559240 or coordinate-equivalent group in fold-2 fitting')
    raw_data=pd.read_csv(CP21/'Data/LiTraj_Physics_Features_v1.csv')
    check('complete parent held out',set(raw_data.loc[raw_data.material_id.eq('mp-559240'),'source_record_id'])==set(KNOWN)
          and set(assignment.loc[assignment.fit_group.eq(GROUP),'source_record_id'])==set(KNOWN),'Both known records are exactly the complete original group')
    for seed in SEEDS:
        job=D/'jobs'/f'B_outer2_seed{seed}';x=js(model_folder(seed,'XGBoost')/'model.state.json')
        assert set(x['training_ids'])==ids
        nn=js(model_folder(seed,'AIGINN')/'readout_v1.json');assert set(nn['metadata']['fit_groups'])==groups
        for row in js(job/'neural_fit_lineage.json'):
            assert row['backbone_updates']==0 and row['outer_targets_used'] is False
            for k in ['training_ids','transformation_fit_ids','PCA_fit_ids','epoch_selection_train_ids','epoch_selection_validation_ids']:
                if k in row:assert set(row[k])<=ids
        for row in js(job/'classical_training_partitions.json').values():
            assert set(row['source_record_ids'])<=ids and set(row['fit_groups'])<=groups
        selection=pd.read_csv(job/'model_selection.csv')
        assert not selection.outer_targets_used.any()
        inner=pd.read_csv(job/'inner_predictions.csv.gz');assert set(inner.source_record_id)==ids
        errors=inner.groupby(['model_id','evaluation_group']).absolute_error_eV.mean().groupby(level=0).mean()
        assert all(abs(errors[r.candidate]-r.inner_group_MAE_eV)<1e-12 for r in selection.itertuples())
    check('all saved fit/selection lineages exclude parent',True,'Three-seed classical/neural/transform/PCA/epoch IDs checked; every selection MAE independently rederived from training-only inner OOF rows')
    check('saved encoder helper unchanged',(OUT/'encode_candidate.py').read_bytes()==(D/'encode_candidate.py').read_bytes(),'Only dynamic runtime location changes; original inference interface reused')
    compatibility=js(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/weight_compatibility.json')
    check('original frozen backbone checksum',sha(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/weights/bulk_mpt_tensor_state.pt')==compatibility['tensor_state_sha256'],'No fine-tuned or replacement backbone')
    # Independently reconstruct all symmetric training representations from
    # the immutable primary cache, not from an unverified derived runtime file.
    with np.load(CP21/'IonPath_ALIGNN/frozen_migration_embeddings_v1.npz') as frozen:
        rebuilt=[]
        for rid in raw_data.source_record_id:
            gi,gf=[frozen[rid+':'+k+'::global'] for k in ['initial','final']]
            hi,hf=[frozen[rid+':'+k+'::local'] for k in ['initial','final']]
            rebuilt.append(np.r_[(gi+gf)/2,abs(gf-gi),(hi+hf)/2,abs(hf-hi)])
    with np.load(D/'runtime/population_arrays.npz') as derived:equal=np.array_equal(np.asarray(rebuilt),derived['combined'])
    check('derived representation cache matches primary frozen embeddings',equal,'All 1681 endpoint mean/absolute-difference vectors reconstructed; no encoder run')
    archived=pd.read_csv(F/'pilot_existing_reference_verification.csv').set_index('edge_id')
    oof=pd.read_csv(OUT/'known_path_OOF_per_seed.csv')
    check('OOF target agreement with CP22F',len(oof)==18 and all(abs(r.actual_eV-archived.loc[r.source_record_id.split(':',1)[1],'raw_profile_range_eV'])<1e-10 for r in oof.itertuples()),'Two original ranges; three seeds and three existing model families')
    replay=pd.read_csv(OUT/'saved_OOF_prediction_reproduction.csv')
    check('exported models reproduce OOF predictions',len(replay)==12 and replay.passed.all() and replay.absolute_difference_eV.max()<2e-5,'No new model call in this verification; executed replay table checked')
    cross=pd.read_csv(OUT/'periodic_edge_crosswalk.csv').set_index('candidate_id')
    r=cross.loc['CP22I_P18']
    check('explicit user image resolution',js(OUT/'path_image_resolution.json')['use_canonical_supercell_edge']
       and json.loads(r.CP18_parent_image)==[1,0,0] and json.loads(r.canonical_supercell_image)==[0,0,0]
       and abs(r.canonical_edge_length_A-4.463038414697857)<1e-10 and r.literal_brief_edge_length_A>13,'Both bases retained; excluded double translation is visible')
    manifest=pd.read_csv(OUT/'endpoint_manifest.csv')
    for row in manifest.itertuples():
        request=js(OUT/row.request_path);assert sha(OUT/row.request_path)==row.request_sha256
        a,b,mover,vector=module.validate(request,'B')
        assert a.species==b.species and len(a)==127
        assert sum(s.specie.symbol=='Li' for s in a)==31
        changed=np.linalg.norm(a.cart_coords-b.cart_coords,axis=1)>1e-7
        assert changed.sum()==1 and changed[mover]
        assert np.allclose(b.cart_coords[mover]-a.cart_coords[mover],vector,atol=2e-8)
    check('four ordered source-only endpoint pairs',len(manifest)==4 and manifest.mapping_qualified.all()
        and not manifest.intermediate_images_used.any() and not manifest.target_energies_or_forces_used.any(),'127 atoms, 31 Li, one mover, explicit periodic closure, no target image/energy input')
    atom=pd.read_csv(OUT/'endpoint_atom_identity_registry.csv')
    check('atom identities carried without duplication',len(atom)==508 and atom.groupby('candidate_id').atom_uid.nunique().eq(127).all()
        and atom.groupby('candidate_id').is_moving_Li.sum().eq(1).all(),'Original CP22G site identities retained in each independent endpoint pair')
    overlap=pd.read_csv(OUT/'parent_path_overlap_audit.csv')
    check('no exact/symmetry/reverse training-path promotion',not overlap[['exact_archived_overlap','symmetry_known_orbit_overlap','reverse_known_orbit_overlap','full_fold2_training_parent_overlap']].any().any(),'All four canonical candidates are new finite-source-cell geometric orbits')
    edges=pd.read_csv(OUT/'candidate_symmetry_expanded_edges.csv')
    signatures=edges[['source','target','image']].astype(str).agg('|'.join,axis=1)
    check('candidate orbits disjoint and multiplicities retained',len(edges)==224 and not signatures.duplicated().any()
        and edges.groupby('candidate_id').size().sort_values().tolist()==[32,64,64,64],'Explicit event lists need no extra multiplicity factor')
    frame=pd.read_csv(OUT/'candidate_physical_features.csv').set_index('candidate_id')
    requirements=set()
    for seed in SEEDS:
        requirements.update(js(model_folder(seed,'XGBoost')/'model.state.json')['transform']['names'])
        requirements.update(js(model_folder(seed,'AIGINN')/'readout_v1.json')['transform']['phys_names'])
    check('exact saved required features complete',len(requirements)==27 and np.isfinite(frame[sorted(requirements)].to_numpy()).all(),'No fabricated feature, replacement or imputation')
    request=js(OUT/'endpoint_requests/CP22I_P25.json');reverse=copy.deepcopy(request)
    reverse['initial'],reverse['final']=request['final'],request['initial']
    reverse['specified_edge_vector_A']=(-np.asarray(request['specified_edge_vector_A'])).tolist()
    reversed_frame,_=module.physical_frame(reverse,'B')
    from feature_rules import add_symmetry
    reversed_frame=add_symmetry(reversed_frame)
    differences=abs(reversed_frame[sorted(requirements)].to_numpy()-frame.loc[['CP22I_P25'],sorted(requirements)].to_numpy())
    check('periodic endpoint reversal preserves required inputs',np.max(differences)<1e-6,'One descriptor-only boundary-crossing reversal; zero model inference calls')
    bad=copy.deepcopy(request);bad['energy']=1
    try:module.validate(bad,'B');rejected=False
    except ValueError:rejected=True
    check('target information rejected',rejected,'Original validator rejects an injected target-energy field before inference')
    try:module.validate(request,'C');rejected=False
    except ValueError:rejected=True
    check('unpaired BVSE cannot enable Task C',rejected,'No formula/neighbor/122k substitution')
    missing=frame.iloc[:1].drop(columns=[next(iter(requirements))])
    # Drop a feature that the selected XGBoost state actually requires.
    name=js(model_folder(SEEDS[0],'XGBoost')/'model.state.json')['transform']['names'][0]
    missing=frame.iloc[:1].drop(columns=[name])
    try:module.predict_features(missing,'B','XGBoost',folder=model_folder(SEEDS[0],'XGBoost'));rejected=False
    except ValueError:rejected=True
    check('missing required feature fails closed',rejected,'Adapter raises before a scalar predictor can run')
    domain=pd.concat([pd.read_csv(OUT/'XGB_multivariate_domain.csv'),pd.read_csv(OUT/'AIGINN_latent_domain_comparison.csv')])
    check('domain neighbors use only outer training IDs',set(domain.nearest_training_record)<=ids and GROUP not in set(domain.nearest_training_group)
        and not domain.heldout_parent_targets_used.any(),'Held-out labels/parent absent from threshold references')
    resampling=pd.read_csv(OUT/'training_group_domain_resampling.csv')
    check('training-group resampling diagnostics',len(resampling)==390 and resampling.groups_disjoint.all()
        and resampling.groupby(['space','seed']).size().eq(30).all(),'13 registered spaces/seed combinations, 30 deterministic group-disjoint repetitions')
    check('weighted threshold and constant-feature logic',weighted_quantile([0,1],[.99,.01],.95)==0
        and normalize(np.array([[0,5],[1,5],[2,5]],float),np.array([[1,6]],float))[2].tolist()==[True,False],
        'Synthetic arithmetic fixtures only; no scientific labels or simulations')
    check('physical and latent domain tables complete',len(domain)==52 and domain.domain_status.eq('Within training envelope').all()
        and (domain.distance<=domain.training_group_q95).all(),'Numerical support remains distinct from endpoint provenance')
    coordinates=pd.read_csv(OUT/'AIGINN_embedding_coordinate_domain.csv')
    check('global/local coordinate distributions retained',len(coordinates)==4096 and coordinates.groupby(['candidate_id','space']).size().eq(256).all(),'1024 original embedding coordinates per candidate; no new representation model')
    provenance=js(OUT/'endpoint_provenance_comparison.json')
    check('relaxation mismatch explicit',provenance['training_endpoint_records']==2650 and provenance['candidate_endpoint_records']==8
        and provenance['candidate_DFT_relaxed']==0 and provenance['matched_training_and_candidate_endpoint_preparation_protocols']==0,
        'Source DFT-workflow endpoints are not automatically certified independent minima')
    raw=pd.read_csv(OUT/'prospective_predictions_per_seed.csv');summary=pd.read_csv(OUT/'prospective_prediction_summary.csv')
    check('24 exact held-out scalar predictions retained',len(raw)==24 and raw.groupby(['candidate_id','family']).seed.nunique().eq(3).all()
        and raw.model_folder.str.contains('/jobs/B_outer2_seed',regex=False).all(),'Four candidates × two families × three original seeds; no all-data weights')
    for row in summary.itertuples():
        values=raw[(raw.candidate_id==row.candidate_id)&(raw.family==row.family)].prediction_eV
        assert np.isclose(values.mean(),row.mean_prediction_eV,atol=1e-12)
        assert np.isclose(values.std(ddof=1),row.seed_SD_eV,atol=1e-12)
        assert values.min()==row.minimum_eV and values.max()==row.maximum_eV
    check('means/sample SD/min/max correct',True,'Raw outputs preserved; sample SD is not a confidence interval')
    check('negative output handling visible',np.array_equal(raw.negative_model_failure.to_numpy(),raw.prediction_eV.to_numpy()<0)
        and not raw.negative_model_failure.any(),'No negative output occurred; no clipped or synthetic labels')
    eligible=pd.read_csv(OUT/'prediction_eligibility_registry.csv')
    check('no unconditional promotion',len(eligible)==8 and eligible.model_eligibility.eq('Conditional screening only').all()
        and eligible.endpoint_provenance_mismatch.all(),'Successful inference and domain support do not establish relaxed-basin validity')
    network=pd.read_csv(OUT/'network_acquisition_value.csv')
    p25=network[(network.candidate_id=='CP22I_P25')&(network.reference_scope=='archived_orbits_geometry_only')].iloc[0]
    check('geometric winding assumptions remain separate',p25.base_winding_rank==2 and p25.after_winding_rank==3
        and p25.base_components==2 and p25.after_components==1 and not network.kinetic_closure_verified.any(),'No orbit-based rate transfer or kinetic-network closure')
    queue=pd.read_csv(OUT/'DFT_acquisition_priority_queue.csv')
    check('prediction/acquisition ranks are distinct',summary.groupby('family').apply(lambda g:g.sort_values('prediction_rank_within_family').candidate_id.iloc[0],include_groups=False).eq('CP22I_P08').all()
        and queue.DFT_acquisition_rank.iloc[0]==1 and queue.candidate_id.iloc[0]=='CP22I_P18'
        and queue.loc[queue.candidate_id.eq('CP22I_P25'),'rank_if_archived_orbits_expanded_geometrically'].item()==1,
        'Near-tied exact-reference top tier and alternate third-axis priority both retained')
    logs=[]
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',PYTHONPATH=str(ROOT))
    for filename in ['test_checkpoint18_batch_periodic.py','test_checkpoint18_identifiers.py']:
        r=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests/transport','-p',filename,'-v'],cwd=ROOT,
            env=env,text=True,capture_output=True,timeout=60)
        logs.append(filename+'\n'+r.stdout+r.stderr);assert r.returncode==0,logs[-1]
    (OUT/'existing_test_log.txt').write_text('\n'.join(logs))
    check('six existing geometry/identifier tests pass',True,'Read-only relevant regression checks; no old checkpoint main or simulation')
    nb=nbformat.read(OUT/'Checkpoint22I_Review.ipynb',as_version=4);cells=[c for c in nb.cells if c.cell_type=='code']
    check('review notebook executed',all(c.execution_count for c in cells) and not any(o.output_type=='error' for c in cells for o in c.outputs),f'{len(cells)} review cells; only tables, figures and assertions')
    prose='\n'.join(c.source for c in nb.cells if c.cell_type=='markdown')
    check('equation text intact',r'\max_i E_i-\min_i E_i' in prose and not any(ord(c)<32 and c not in '\n\t' for c in prose),'Literal LaTeX and explicit quantity hierarchy; no escaped control characters')
    pngs=list((OUT/'figures').glob('*.png'))
    check('five figures with vector versions and captions',len(pngs)==5 and all(p.with_suffix('.svg').exists() and (p.parent/(p.stem+'_caption.md')).exists() for p in pngs),'UIUC colors, scientific captions, final visual review recorded separately')
    preserved=preserve()
    reports=list(OUT.glob('Checkpoint22I_*.md'))
    for file in reports:
        for target in re.findall(r'\]\(([^)]+)\)',file.read_text()):
            if target.startswith('http') or target=='verification_tests.json':continue
            assert (file.parent/target.split('#',1)[0]).exists(),(file,target)
    check('ten requested reports and valid local links',len(reports)==10,'All requested report topics; no prior notebook edited')
    for p in OUT.glob('*.py'):
        tree=ast.parse(p.read_text())
        assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ['fit','fit_transform','backward','step'] for n in ast.walk(tree)),p
    check('no fit/optimizer calls in new scripts',True,'Saved adapters/weights only; domain statistics are arithmetic diagnostics')
    check('CP17–22H and HEAD unchanged',not preserved['changed_prior_files'] and not preserved['outside_checkpoint_changes']
        and preserved['HEAD_unchanged'],f"{preserved['protected_files']} files checked against fresh full SHA256 baseline")
    dump('verification_tests.json',dict(verified_UTC=now(),test_count=len(checks),passed=len(checks),failed=0,existing_tests=6,
        descriptor_only_reversal_checks=1,model_or_encoder_inference_calls=0,model_fits=0,physical_calculations=0,tests=checks))
    print(json.dumps(dict(checks=len(checks),passed=len(checks),existing_tests=6,protected_files=preserved['protected_files'])))
if __name__=='__main__':main()
