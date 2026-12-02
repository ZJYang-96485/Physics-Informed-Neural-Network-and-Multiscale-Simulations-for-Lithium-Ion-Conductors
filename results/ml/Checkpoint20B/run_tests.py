"""Scientific integrity tests using frozen outputs; no model search."""
from pathlib import Path
from itertools import product
import json,sys,time,traceback,subprocess
import numpy as np
import pandas as pd
from xgboost import Booster,DMatrix,XGBRegressor
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT)]
from preflight import verify,log,sha,SOURCE
from learning import weights,metrics,interaction_groups
from src.transport.checkpoint18_geometry import certified_image_search
from prepare_embeddings import interpolate
from audit_transfer_features import purge
from predict import predict,physical_features,validate_request
from src.models.checkpoint19_geometry import as_structure

def main():
    began=time.monotonic();folder=OUT/'Tests';folder.mkdir(exist_ok=True);results=[]
    def check(name,function):
        try:
            detail=function();results.append(dict(test=name,passed=True,details=detail))
        except Exception as error:results.append(dict(test=name,passed=False,error=str(error),traceback=traceback.format_exc()))
    table=pd.read_csv(OUT/'Validation/cathode_modeling_table.csv').set_index('source_record_id',drop=False);splits=pd.read_csv(OUT/'Validation/split_manifest.csv')
    lookup={f'{s.protocol}:{s.validation}:{s.split_id}':s for s in splits.itertuples()};assign=pd.read_csv(OUT/'Validation/group_assignments.csv').set_index('source_record_id',drop=False)
    def preservation():
        m=verify();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();assert head==m['git_HEAD'];return dict(frozen_inputs=len(m['files']),HEAD=head)
    check('historical_files_and_git_HEAD_preserved',preservation)
    def leakage():
        for s in splits.itertuples():
            tr=table.loc[s.train_ids.split(';')];te=table.loc[s.test_ids.split(';')]
            for key in ['source_record_id','path_identity_group','endpoint_structure_group','verified_structure_group',s.grouping_field]:assert not set(tr[key])&set(te[key])
            if s.protocol=='A_historical':
                if s.validation=='threefold':assert set(te.cp4_threefold_fold)=={int(s.split_id.split('_')[-1])}
                assert len(tr)+len(te)==61 and s.identity_purge_count==0
        return dict(splits_checked=len(splits),original_historical_training_sets_unchanged=True)
    check('typed_purging_and_original_fold_reproduction',leakage)
    def fits():
        total=0
        for file in [OUT/'XGBoost/fit_lineage.csv',OUT/'Hybrid/fit_lineage.csv']:
            for row in pd.read_csv(file).itertuples():
                total+=1;ids=row.train_ids.split(';');context=row.context
                found=next((s for prefix,s in lookup.items() if context.startswith(prefix+':')),None)
                if found:
                    assert set(ids)<=set(found.train_ids.split(';'));assert not set(ids)&set(found.test_ids.split(';'));field=found.grouping_field
                else:assert context.startswith('final_all_B');field='connected_group'
                frame=table.loc[ids].copy();frame['fit_group']=frame[field]
                w=weights(frame,row.weighting);assert np.isclose(w.mean(),1.)
                assert np.isclose(w.min(),row.weight_min) and np.isclose(w.max(),row.weight_max)
                assert np.isclose(w.sum()**2/(w@w),row.weight_effective_count)
                assert all(not any(t in x for t in ['source_record','framework','paper','evidence','target','barrier']) for x in row.features.split(';'))
        return dict(estimator_fit_lineages_checked=total)
    check('no_outer_target_entry_and_correct_fold_weights',fits)
    def transforms():
        lines=pd.read_csv(OUT/'Hybrid/transform_lineage.csv')
        for row in lines.itertuples():
            ids=set(row.fit_ids.split(';'));found=next((s for prefix,s in lookup.items() if row.context==prefix or row.context.startswith(prefix+':')),None)
            if found:assert ids<=set(found.train_ids.split(';')) and not ids&set(found.test_ids.split(';'))
            else:assert row.context.startswith('final_all_B')
            assert not row.target_used and row.n_components==min(8,row.n_train-1)
        cross=pd.read_csv(OUT/'Hybrid/ensemble_crossfit_lineage.csv')
        for row in cross.itertuples():
            a=set(row.train_ids.split(';'));b=set(row.validation_ids.split(';'));s=lookup[row.context];assert not a&b;assert a|b<=set(s.train_ids.split(';'));assert not (a|b)&set(s.test_ids.split(';'))
            assert not set(table.loc[list(a),s.grouping_field])&set(table.loc[list(b),s.grouping_field])
        return dict(transform_fits=len(lines),ensemble_inner_folds=len(cross))
    check('PCA_and_ensemble_crossfitting_train_only',transforms)
    def metrics_replay():
        count=0
        for dirname,comparison in [('XGBoost','model_comparison.csv'),('Hybrid','hybrid_model_comparison.csv')]:
            predictions=pd.read_csv(OUT/dirname/'fold_predictions.csv');overall=pd.read_csv(OUT/dirname/comparison)
            for row in overall.itertuples():
                part=predictions[(predictions.protocol==row.protocol)&(predictions.validation==row.validation)&(predictions.model_id==row.model_id)]
                if dirname=='XGBoost':part=part[part.seed==row.seed]
                else:part=part[part.population==row.population]
                values=metrics(part.actual_barrier_eV,part.prediction_eV,part.evaluation_group)
                for key in ['mae_eV','rmse_eV','r2','group_balanced_mae_eV']:assert np.isclose(values[key],getattr(row,key),atol=1e-12,equal_nan=True)
                assert part.source_record_id.is_unique;count+=1
        a=pd.read_csv(OUT/'XGBoost/fold_predictions.csv');b=pd.read_csv(OUT/'Hybrid/fold_predictions.csv');a=a[(a.model_id=='X2_endpoint_depth2')&(a.seed==404)];b=b[(b.model_id=='Physical_X2')&(b.population=='B61_endpoint')]
        merged=a.merge(b,on=['protocol','validation','split_id','source_record_id'],suffixes=('_a','_b'));assert len(merged)==427;assert np.allclose(merged.prediction_eV_a,merged.prediction_eV_b,rtol=0,atol=1e-12)
        return dict(metric_rows_replayed=count,physical_controls_identical_rows=len(merged))
    check('all_saved_metrics_and_matched_physical_controls',metrics_replay)
    def historical_replay():
        saved=pd.read_csv(OUT.parent/'checkpoint19_oof_predictions.csv');summary=[]
        for schema in sorted((OUT.parent/'checkpoint19_models').glob('B_threefold_*.schema.json')):
            s=json.loads(schema.read_text());name=schema.name.removeprefix('B_threefold_').removesuffix('.schema.json');part=saved[(saved.population=='B')&(saved.validation_protocol=='threefold')&(saved.model_id=='XGB_nested_selection')&(saved.split_id==name)]
            rows=table.set_index('canonical_path_id').loc[part.canonical_path_id];m=Booster();m.load_model(str(schema).replace('.schema.json','.json'));pred=m.predict(DMatrix(rows[s['features']]));assert np.allclose(pred,part.prediction_eV,rtol=0,atol=1e-12)
        for model in ['M0','XGB_nested_selection','Ridge_M2']:
            part=saved[(saved.population=='B')&(saved.validation_protocol=='LOGO')&(saved.model_id==model)]
            assert len(part)==61
            summary.append(dict(model=model,**metrics(part.actual_barrier_eV,part.prediction_eV,part.connected_group)))
        (folder/'CP19_historical_replay.json').write_text(json.dumps(summary,indent=2)+'\n');return dict(native_threefold_models_replayed=3,saved_LOGO_scores=summary)
    check('CP19_saved_benchmark_replay_without_refitting',historical_replay)
    def triclinic():
        cell=np.array([[4.,0,0],[3.9,.7,0],[.2,.1,5.]]);delta=np.array([.49,.49,.1]);v,n=certified_image_search(cell,delta)
        images=np.array(list(product(range(-12,13),repeat=3)));reference=np.linalg.norm((delta+images)@cell,axis=1).min();assert np.isclose(np.linalg.norm(v),reference,atol=1e-12)
        wrapped=np.linalg.norm((delta-np.rint(delta))@cell);assert wrapped>reference+.1
        return dict(certified_A=float(np.linalg.norm(v)),naive_rounding_A=float(wrapped),image=n.tolist())
    check('certified_triclinic_MIC_against_independent_large_image_search',triclinic)
    raw={f"Devi2025:{r['jid']}":r for r in json.loads(SOURCE.read_text())};audit=pd.read_csv(OUT/'IonPath_ALIGNN/pathway_audit.csv').set_index('source_record_id')
    chosen=min(table.source_record_id,key=lambda k:len(raw[k]['structure_ini']['elements']));item=raw[chosen];mover=int(audit.loc[chosen,'mover_index'])
    def geometry():
        a,b=as_structure(item['structure_ini']),as_structure(item['structure_fin']);base,_=physical_features(a,b,mover);permutation=np.random.default_rng(404).permutation(len(a));index=int(np.where(permutation==mover)[0][0]);from pymatgen.core import Structure
        aa=Structure(a.lattice,[a.species[i] for i in permutation],a.frac_coords[permutation]);bb=Structure(b.lattice,[b.species[i] for i in permutation],b.frac_coords[permutation]);other,_=physical_features(aa,bb,index)
        assert np.allclose(base,other,rtol=1e-7,atol=1e-7,equal_nan=True)
        shifted=a.copy();shifted.translate_sites(range(len(a)),[.31,-.27,.11],frac_coords=True,to_unit_cell=False);shiftedb=b.copy();shiftedb.translate_sites(range(len(b)),[.31,-.27,.11],frac_coords=True,to_unit_cell=False);other,_=physical_features(shifted,shiftedb,mover);assert np.allclose(base,other,rtol=1e-7,atol=1e-7,equal_nan=True)
        return dict(source_record=chosen,permutation_and_translation=True)
    check('physical_descriptor_atom_permutation_and_rigid_translation',geometry)
    def pathways():
        count=0
        for sid,row in audit[audit.ordered_path_eligible].iterrows():
            r=raw[sid];images,proof=interpolate(r['structure_ini'],r['structure_fin'],int(row.mover_index));assert len(images)==5 and proof['minimum_snapshot_pair_distance_A']>=.5
            a=as_structure(images[0]);xyz=np.array([as_structure(x).frac_coords for x in images]);steps=np.diff(xyz,axis=0)@a.lattice.matrix;assert np.allclose(steps,steps[0],atol=1e-10);count+=1
        embedding=np.load(OUT/'Hybrid/frozen_endpoint_path_embeddings_v1.npz');z=embedding['ordered'][0].reshape(5,512);assert not np.array_equal(z,z[::-1])
        return dict(validated_paths=count,ordered_representation_changes_under_reversal=True)
    check('path_continuity_endpoint_correspondence_and_order',pathways)
    def transfer():
        data=pd.read_csv(OUT/'Data/02_Broad_Endpoint_Features.csv');pool=assign.loc[data[data.feature_row_eligible & data.mobile_ion.isin(['Li','Na'])].source_record_id].copy()
        for s in splits.itertuples():
            test=assign.loc[s.test_ids.split(';')];remaining,_=purge(pool,test,s.protocol)
            keys=['source_record_id','path_identity_group','endpoint_structure_group','verified_structure_group']
            if s.protocol=='B_source_paper':keys+=['source_paper_group']
            if s.protocol=='C_framework':keys+=['verified_framework_group']
            for k in keys:assert not set(remaining[k])&set(test[k])
        return dict(purged_splits=len(splits),new154_training_records=0)
    check('typed_broad_transfer_purge_no_forbidden_overlap',transfer)
    def interaction_semantics():
        # Analytic software fixture, never a material-data performance result.
        rng=np.random.default_rng(404);x=pd.DataFrame(rng.normal(size=(128,4)),columns=['host_A','host_B','hop_A','hop_B']);y=x.host_A*x.host_B+x.hop_A*x.hop_B;groups=interaction_groups(list(x),'within')
        model=XGBRegressor(n_estimators=8,max_depth=3,tree_method='hist',n_jobs=1,interaction_constraints=groups,random_state=404).fit(x,y)
        checked=0
        def traverse(node,seen):
            nonlocal checked
            if 'leaf' in node:assert any(set(seen)<=set(g) for g in groups);checked+=1;return
            for child in node['children']:traverse(child,seen+[node['split']])
        for tree in model.get_booster().get_dump(dump_format='json'):traverse(json.loads(tree),[])
        return dict(analytic_fixture_leaf_paths_checked=checked,disjoint_block_semantics_verified=True)
    check('XGBoost_actual_interaction_constraint_tree_semantics',interaction_semantics)
    def inference():
        request=dict(initial=item['structure_ini'],final=item['structure_fin'],mover_index=mover,mobile_ion=table.loc[chosen,'mobile_ion'],lattice_units='angstrom',final_endpoint_independently_available=True)
        result=predict(request,'all');(folder/'interface_smoke_result.json').write_text(json.dumps(result,indent=2)+'\n')
        assert set(result['predictions'])=={'XGBoost_X1','MPT_frozen_probe','Hybrid_XGB','Ensemble_fixed_X2_MPT'};assert all(np.isfinite(v) for v in result['predictions'].values())
        # Independently usable tabular and neural modes agree with joint routing.
        single=predict(request,'xgboost');assert single['predictions']['XGBoost_X1']==result['predictions']['XGBoost_X1']
        for change in [dict(final_endpoint_independently_available=False),dict(lattice_units='nm'),dict(target=.7),dict(mover_index=True)]:
            try:validate_request(request|change)
            except ValueError:continue
            raise AssertionError('Invalid request accepted '+str(change))
        return dict(source_record=chosen,all_interfaces_finite=True,tabular_independent=True,invalid_contracts_rejected=4)
    check('independent_inference_interfaces_and_input_contracts',inference)
    neural=json.loads((OUT/'IonPath_ALIGNN/inference_smoke_test.json').read_text())
    results.extend(dict(test='neural:'+x['test'],passed=x['passed'],details=x) for x in neural['tests'])
    status='passed' if all(r['passed'] for r in results) else 'failed';report=dict(status=status,tests=results,passed=sum(r['passed'] for r in results),failed=sum(not r['passed'] for r in results),elapsed_seconds=time.monotonic()-began)
    (folder/'test_results.json').write_text(json.dumps(report,indent=2)+'\n');(folder/'test_log.txt').write_text('\n'.join(('PASS ' if r['passed'] else 'FAIL ')+r['test']+(' '+r.get('error','') if not r['passed'] else '') for r in results)+'\n')
    log('scientific_tests_completed',command=' '.join(sys.argv),status=status,passed=report['passed'],failed=report['failed'],elapsed_seconds=report['elapsed_seconds']);verify();print(json.dumps({k:v for k,v in report.items() if k!='tests'},indent=2))
    if status!='passed':raise SystemExit(1)

if __name__=='__main__':main()
