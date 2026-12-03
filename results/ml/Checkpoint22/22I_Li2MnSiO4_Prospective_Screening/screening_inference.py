"""Run original CP22D endpoint interfaces with explicit held-out model folders.

Stages are separate: feature/encoder extraction, then domain audit, then saved
predictors. No fit, target geometry, BVSE replacement, or all-data refit is used.
"""
import sys,time,json,argparse,threading,resource,traceback
import numpy as np,pandas as pd
from cp22i_common import *
environment()

class MemoryMonitor:
    def __enter__(self):
        import psutil
        self.proc=psutil.Process();self.stop=threading.Event();self.peak=0;self.samples=0;self.child_inventory_available=True
        def sample():
            while not self.stop.is_set():
                total=0
                processes=[self.proc]
                try:processes+=self.proc.children(recursive=True)
                except (psutil.Error,PermissionError):self.child_inventory_available=False
                for p in processes:
                    try:total+=p.memory_info().rss
                    except psutil.Error:pass
                self.peak=max(self.peak,total);self.samples+=1;self.stop.wait(.1)
        self.thread=threading.Thread(target=sample,daemon=True);self.thread.start();return self
    def __exit__(self,*args):self.stop.set();self.thread.join()

def features():
    began=time.monotonic();module=inference_module()
    from feature_rules import add_symmetry
    manifests=pd.read_csv(OUT/'endpoint_manifest.csv');rows=[];audits=[];arrays={};failures=[];timings=[]
    requirements=set()
    for seed in SEEDS:
        requirements.update(js(model_folder(seed,'XGBoost')/'model.state.json')['transform']['names'])
        requirements.update(js(model_folder(seed,'AIGINN')/'readout_v1.json')['transform']['phys_names'])
    with MemoryMonitor() as mem:
        for row in manifests.itertuples():
            cid=row.candidate_id;start=time.monotonic();stage='mapping'
            try:
                if not row.mapping_qualified:raise ValueError('Periodic-edge mapping unresolved; no silent substitution')
                request=js(OUT/row.request_path);stage='physical_frame'
                frame,cert=module.physical_frame(request,'B');frame=add_symmetry(frame)
                missing=[k for k in sorted(requirements) if k not in frame or not np.isfinite(frame[k].iloc[0])]
                audits.append(dict(candidate_id=cid,required_features=len(requirements),missing_count=len(missing),
                    missing_features=json.dumps(missing),geometry_certificate=json.dumps(cert,default=str)))
                if missing:raise ValueError('Unavailable original required features: '+str(missing))
                stage='frozen_ALIGNN_encode_request';encoded=module.encode_request(request,'B')
                assert encoded['combined'].shape==(1,1024) and np.isfinite(encoded['combined']).all()
                rows.append(dict(candidate_id=cid,**frame.iloc[0].to_dict()))
                for key,value in encoded.items():arrays[cid+'::'+key]=value
                timings.append(dict(candidate_id=cid,seconds=time.monotonic()-start,encoded_endpoint_structures=2,status='completed'))
                print(cid,'features and frozen encoder complete',round(time.monotonic()-start,2),'s',flush=True)
            except Exception as exc:
                failures.append(dict(candidate_id=cid,stage=stage,error=type(exc).__name__+': '+str(exc),traceback=traceback.format_exc()))
                timings.append(dict(candidate_id=cid,seconds=time.monotonic()-start,encoded_endpoint_structures=0,status='failed'))
                print(cid,'gated',str(exc),flush=True)
    pd.DataFrame(rows).to_csv(OUT/'candidate_physical_features.csv',index=False)
    pd.DataFrame(audits).to_csv(OUT/'feature_completeness.csv',index=False)
    pd.DataFrame(timings).to_csv(OUT/'feature_extraction_runtime.csv',index=False)
    np.savez_compressed(OUT/'candidate_frozen_embeddings.npz',**arrays)
    dump('feature_extraction_failures.json',failures)
    prior=OUT/'feature_extraction_execution.json'
    if prior.exists():
        history=js(OUT/'feature_extraction_execution_history.json') if (OUT/'feature_extraction_execution_history.json').exists() else []
        history.append(js(prior));dump('feature_extraction_execution_history.json',history)
    dump('feature_extraction_execution.json',dict(finished_UTC=now(),seconds=time.monotonic()-began,
        complete_candidates=len(rows),failed_candidates=len(failures),encoder_structures=sum(x['encoded_endpoint_structures'] for x in timings),
        encoded_representation='original symmetric mean/absolute-difference endpoint global/local features and node banks',
        original_CP22D_encoder_helper_sha256=sha(D/'encode_candidate.py'),
        relocated_identical_helper_sha256=sha(OUT/'encode_candidate.py'),
        frozen_tensor_sha256=sha(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/weights/bulk_mpt_tensor_state.pt'),
        peak_observed_process_tree_RSS_bytes=mem.peak,memory_samples=mem.samples,
        child_process_inventory_available=mem.child_inventory_available,
        maximum_individual_child_RSS_bytes=int(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)*(1 if sys.platform=='darwin' else 1024),
        RSS_scope='100ms samples; runner only if child inventory denied. Child resource maximum is separate, not summed peak RAM or hardware capacity.',
        model_fits=0,backbone_updates=0,physical_calculations=0))

def predict():
    began=time.monotonic();module=inference_module()
    domain=js(OUT/'domain_audit_summary.json');assert domain['training_only_thresholds'] and not domain['heldout_targets_used']
    frame=pd.read_csv(OUT/'candidate_physical_features.csv').set_index('candidate_id')
    eligibility=pd.read_csv(OUT/'input_domain_eligibility.csv').set_index(['candidate_id','family','seed'])
    rows=[];failures=[];reproduction=[]
    with np.load(OUT/'candidate_frozen_embeddings.npz') as a:
        candidate_arrays={cid:{k:a[cid+'::'+k] for k in ['combined','bank','bank_distance','bank_mask']} for cid in frame.index}
    with MemoryMonitor() as mem:
        for seed in SEEDS:
            for family in ['XGBoost','AIGINN']:
                for cid in frame.index:
                    gate=eligibility.loc[(cid,family,seed)]
                    if gate.input_status=='No-go':
                        failures.append(dict(candidate_id=cid,family=family,seed=seed,error=gate.reasons,stage='domain/input gate'));continue
                    try:
                        values=module.predict_features(frame.loc[[cid]],task='B',family=family,
                            arrays=candidate_arrays[cid] if family=='AIGINN' else None,folder=model_folder(seed,family))
                        value=float(values[0]);assert np.isfinite(value)
                        rows.append(dict(candidate_id=cid,task='B',family=family,seed=seed,
                            prediction_eV=value,negative_model_failure=value<0,
                            input_status=gate.input_status,domain_reasons=gate.reasons,
                            model_folder=str(model_folder(seed,family).relative_to(ROOT)),
                            target='DFT sampled-profile energy range; not directional activation barrier'))
                    except Exception as exc:failures.append(dict(candidate_id=cid,family=family,seed=seed,error=str(exc),stage='saved prediction adapter'))
        # Reproduce saved two-path predictions from archived endpoint features /
        # cached embeddings only. No source NEB coordinates are read or encoded.
        sys.path.insert(0,str(D));from feature_rules import add_symmetry
        data=add_symmetry(pd.read_csv(CP21/'Data/LiTraj_Physics_Features_v1.csv'))
        index=np.flatnonzero(data.source_record_id.isin(KNOWN));known=data.iloc[index]
        with np.load(D/'runtime/population_arrays.npz') as a:known_arrays={k:a[k][index] for k in a.files}
        saved=pd.read_csv(OUT/'known_path_OOF_per_seed.csv')
        for seed in SEEDS:
            for family,alias in [('XGBoost','XGB_selected'),('AIGINN','AIGINN_selected')]:
                values=module.predict_features(known,task='B',family=family,arrays=known_arrays if family=='AIGINN' else None,folder=model_folder(seed,family))
                for record,value in zip(known.source_record_id,values):
                    old=saved[(saved.seed==seed)&(saved.model_id==alias)&(saved.source_record_id==record)].prediction_eV.item()
                    reproduction.append(dict(source_record_id=record,family=family,seed=seed,saved_prediction_eV=old,
                        replay_prediction_eV=float(value),absolute_difference_eV=abs(float(value)-old),passed=bool(abs(float(value)-old)<2e-5)))
    pred=pd.DataFrame(rows);pred.to_csv(OUT/'prospective_predictions_per_seed.csv',index=False)
    pd.DataFrame(reproduction).to_csv(OUT/'saved_OOF_prediction_reproduction.csv',index=False)
    assert all(r['passed'] for r in reproduction)
    dump('prediction_failures.json',failures)
    dump('inference_execution.json',dict(finished_UTC=now(),seconds=time.monotonic()-began,
        prospective_scalar_predictions=len(rows),XGB_predictions=sum(r['family']=='XGBoost' for r in rows),
        AIGINN_predictions=sum(r['family']=='AIGINN' for r in rows),OOF_replay_predictions=len(reproduction),
        failed_predictions=len(failures),negative_predictions=sum(r['negative_model_failure'] for r in rows),
        peak_observed_process_tree_RSS_bytes=mem.peak,memory_samples=mem.samples,
        child_process_inventory_available=mem.child_inventory_available,
        RSS_scope='Runner-only samples when sandbox denies child inventory; not hardware capacity',
        actual_model_fits=0,backbone_updates=0,physical_calculations=0,all_data_models_used=False))
    print(pred[['candidate_id','family','seed','prediction_eV','input_status']].to_string(index=False))

def main():
    p=argparse.ArgumentParser();p.add_argument('--stage',choices=['features','predict'],required=True);a=p.parse_args()
    if a.stage=='features':features()
    else:predict()
if __name__=='__main__':main()
