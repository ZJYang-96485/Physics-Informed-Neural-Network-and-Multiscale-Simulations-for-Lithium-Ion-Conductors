"""Run the byte-identical frozen ALIGNN helper; no training or atomic solver."""
import numpy as np,pandas as pd
from common import *
environment()
WEIGHTS=R/'Checkpoint20B/IonPath_ALIGNN/weights/bulk_mpt_tensor_state.pt'
def work():
    rows=js(OUT/'legacy_A_encoder_requests.json')['structures'];all_arrays={};timings=[]
    runtime=OUT/'runtime/endpoint_encoding';runtime.mkdir(parents=True,exist_ok=True)
    assert sha(OUT/'encode_candidate.py')==sha(D/'encode_candidate.py')
    for start in range(0,len(rows),4):
        batch=rows[start:start+4];input_file=runtime/f'part{start:03d}.json';output=runtime/f'part{start:03d}.npz'
        digest=hashlib.sha256(json.dumps(batch,sort_keys=True).encode()).hexdigest();certificate=runtime/f'part{start:03d}_certificate.json'
        valid=output.exists() and certificate.exists() and js(certificate).get('input_sha256')==digest and js(certificate).get('output_sha256')==sha(output)
        tick=time.monotonic()
        if not valid:
            input_file.write_text(json.dumps(dict(structures=batch)))
            command=[str(R/'Checkpoint20B/IonPath_ALIGNN/.venv/bin/python'),str(OUT/'encode_candidate.py'),'--input',str(input_file),'--output',str(output)]
            result=subprocess.run(command,env=os.environ,capture_output=True,text=True,timeout=300,cwd=ROOT)
            (runtime/f'part{start:03d}_stdout.txt').write_text(result.stdout);(runtime/f'part{start:03d}_stderr.txt').write_text(result.stderr)
            if result.returncode:raise RuntimeError('Frozen encoder failed: '+result.stderr[-1500:])
            dump(str(certificate.relative_to(OUT)),dict(input_sha256=digest,output_sha256=sha(output),weights_sha256=sha(WEIGHTS),seconds=time.monotonic()-tick))
        with np.load(output,allow_pickle=False) as z:
            for key in z.files:
                if key.endswith(('::global','::local')):all_arrays[key]=z[key]
        timings.append(dict(batch_start=start,structures=len(batch),resumed=valid,seconds=time.monotonic()-tick))
        print('Frozen endpoints',min(start+4,len(rows)),'/',len(rows),flush=True)
    combined={}
    ids=sorted({row['key'].rsplit(':',1)[0] for row in rows})
    for sid in ids:
        g0,g1=[all_arrays[sid+':'+e+'::global'] for e in ['initial','final']]
        h0,h1=[all_arrays[sid+':'+e+'::local'] for e in ['initial','final']]
        z=np.r_[(g0+g1)/2,g1-g0,(h0+h1)/2,h1-h0]
        assert z.shape==(1024,) and np.isfinite(z).all();combined[sid]=z
    np.savez_compressed(OUT/'legacy_A_frozen_embeddings.npz',**combined)
    pd.DataFrame(timings).to_csv(OUT/'encoder_runtime.csv',index=False)
    dump('encoder_execution.json',dict(finished_UTC=now(),endpoint_structures=len(rows),paths=len(ids),
        backbone_tensor_sha256=sha(WEIGHTS),helper_sha256=sha(OUT/'encode_candidate.py'),
        representation='original Task A signed mean/difference global/local endpoint representation, 1024 dimensions',
        new_encoder_fits=0,backbone_updates=0,physical_simulations=0,model_inference_performed=True,
        caches_relocated_to_CP22L=True))
INPUTS=[OUT/'legacy_A_encoder_requests.json',OUT/'encode_candidate.py',D/'encode_candidate.py',WEIGHTS,
    R/'Checkpoint20B/IonPath_ALIGNN/encoder.py',Path(__file__),OUT/'common.py']
OUTPUTS=['legacy_A_frozen_embeddings.npz','encoder_runtime.csv','encoder_execution.json']
if __name__=='__main__':stage('05b_frozen_endpoint_encoding',INPUTS,OUTPUTS,work)
