"""One existing candidate,actual frozen encoder and both independent interfaces."""
import sys,json,copy,time,subprocess
sys.dont_write_bytecode=True
import numpy as np
from preflight import OUT,ROOT,CP21,dump,verify
from inference import predict,predict_features,encode_request
from inference_inputs import physical_frame,validate

def main():
    start=time.monotonic();request=json.loads((CP21/'Tests/inference_request_B.json').read_text());arrays=encode_request(request,'B');checks=[];outputs=[]
    # Compare new single-candidate frozen graph adapter to existing exact keys.
    with np.load(OUT/'runtime/population_arrays.npz') as old:
        for key in ['combined','bank','bank_distance']:
            assert np.allclose(arrays[key],old[key][:1],atol=3e-5,rtol=1e-5),key
        assert np.array_equal(arrays['bank_mask'],old['bank_mask'][:1])
    checks.append('actual frozen encoder reproduces existing N1 and N2 candidate encodings')
    frame,certificate=physical_frame(request,'B')
    reverse=copy.deepcopy(request);reverse['initial'],reverse['final']=request['final'],request['initial'];reverse['specified_edge_vector_A']=(-np.array(request['specified_edge_vector_A'])).tolist();reversed_frame,_=physical_frame(reverse,'B')
    from feature_rules import add_symmetry
    from common import BLOCKS
    a,b=add_symmetry(frame),add_symmetry(reversed_frame)
    assert np.allclose(a[BLOCKS['Sym_Combined']],b[BLOCKS['Sym_Combined']],equal_nan=True,atol=1e-5,rtol=1e-5)
    rev_arrays=arrays.copy()
    for key in ['bank','bank_distance','bank_mask']:rev_arrays[key]=np.concatenate([arrays[key][:,32:],arrays[key][:,:32]],axis=1)
    checks.append('all27 primary symmetric features reproduce under actual endpoint/translation reversal')
    for task in ['B','C']:
        r=json.loads((CP21/'Tests'/f'inference_request_{task}.json').read_text());f,_=physical_frame(r,task);rf=copy.deepcopy(reversed_frame)
        if task=='C':rf['BVSE_input_eV']=r['BVSE_input_eV']
        for family in ['XGBoost','AIGINN']:
            p=predict_features(f,task,family,arrays);q=predict_features(rf,task,family,rev_arrays);assert np.isfinite(p).all() and np.allclose(p,q,atol=2e-5,rtol=0),(task,family,p,q)
            outputs.append(dict(task=task,family=family,prediction_eV=float(p[0]),reverse_prediction_eV=float(q[0]),endpoint_reversal_pass=True,interpretation='all-data research refit;not OOF evaluation'))
        bad=copy.deepcopy(r);bad['target_eV']=.4
        try:validate(bad,task)
        except ValueError:checks.append(task+' target payload rejected')
        else:raise AssertionError('Target value was accepted')
        bad=copy.deepcopy(r);bad['mobile_ion']='Na'
        try:validate(bad,task)
        except ValueError:checks.append(task+' Na transfer rejected')
        else:raise AssertionError('UnsupportedNa transfer was accepted')
        if task=='C':
            bad=copy.deepcopy(r);bad['BVSE_same_structure_and_edge_verified']=False
            try:validate(bad,task)
            except ValueError:checks.append('unmatched BVSE rejected')
            else:raise AssertionError('Unmatched BVSE admitted')
    code="import sys;sys.path.insert(0,"+repr(str(OUT))+ ");import inference;assert 'torch' not in sys.modules;assert 'xgboost' not in sys.modules"
    subprocess.run([sys.executable,'-c',code],cwd=ROOT,check=True,capture_output=True,text=True)
    checks.append('interface module imports no neural or XGBoost model until the requested family is used')
    verify();dump(OUT/'inference_smoke_results.json',dict(successful=True,checks=checks,predictions=outputs,seconds=time.monotonic()-start,new_encoder_fits=0,new_graph_encodings=2,backbone_updates=0,prior_checkpoint_runtime_files_written=False))
    print('Passed',len(checks),'inference checks;two frozen graph encodings,zero fits')
if __name__=='__main__':main()
