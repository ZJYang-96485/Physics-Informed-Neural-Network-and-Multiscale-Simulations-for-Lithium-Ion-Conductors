"""Real frozen random versus bulk MPT features; identical readout selection and groups."""
import numpy as np,pandas as pd,gc
from common import *
environment()
import models
from train import data,split
def run():
    d,z,r=data();source=C21/'IonPath_ALIGNN/frozen_migration_embeddings_v1.npz';cache=np.load(source);out=[]
    for prefix in ['', 'random_']:
        a=[]
        for sid in d.source_record_id:
            g0=cache[sid+':initial::'+prefix+'global'];g1=cache[sid+':final::'+prefix+'global'];h0=cache[sid+':initial::'+prefix+'local'];h1=cache[sid+':final::'+prefix+'local'];a.append(np.r_[(g0+g1)/2,abs(g1-g0),(h0+h1)/2,abs(h1-h0)])
        out.append(np.array(a))
    np.testing.assert_allclose(out[0],z,atol=1e-6);np.savez_compressed(OUT/'data/random_encoder_endpoint_embeddings.npz',combined=out[1],source_record_ids=d.source_record_id.to_numpy(str));rows=[];y=d.target_eV.to_numpy()
    for fold in range(3):
        tr,te,inner,g=split('host_chemistry',fold,d,r)
        for block in ['full','BVSE']:
            names=js(OUT/'refinement_feature_blocks.json')[block]
            for label,Z in [('Frozen_bulk_MPT',z),('Frozen_random_MPT',out[1])]:
                folder=OUT/'transfer'/f'{fold}_{block}_{label}';scores=[]
                for ci,c in enumerate(models.CONFIGS['AIGINN'][:2]):
                    oof=np.full(len(d),np.nan)
                    for k in range(2):
                        a,b=tr[inner[tr]!=k],tr[inner[tr]==k];m=models.Fitted('AIGINN',names,c).fit(d,Z,a,g,folder/f'inner{ci}_{k}',f'transfer/{fold}/{block}/{label}/inner');oof[b]=m.predict(d.iloc[b],Z[b]);del m
                    scores.append(models.macro(y[tr],oof[tr],g[tr]))
                ci=int(np.argmin(scores))
                for seed in SEEDS:
                    m=models.Fitted('AIGINN',names,models.CONFIGS['AIGINN'][ci],seed).fit(d,Z,tr,g,folder/f'outer_seed{seed}',f'transfer/{fold}/{block}/{label}/outer');p=m.predict(d.iloc[te],Z[te])
                    for j,i in enumerate(te):rows.append(dict(fold=fold,block=block,encoder=label,seed=seed,source_record_id=d.source_record_id.iloc[i],group=g[i],actual_eV=y[i],prediction_eV=p[j]))
                    del m;gc.collect()
            print('transfer readout',fold,block,flush=True)
    pd.DataFrame(rows).to_csv(OUT/'transfer_readout_predictions.csv.gz',index=False);dump('transfer_cache_provenance.json',dict(source=str(source.relative_to(ROOT)),sha256=sha(source),cache_family='same architecture; random seed2101 frozen, bulk frozen; no barrier updates',bulk_equality_max_difference=float(np.max(abs(out[0]-z))),new_graph_encoding=False))
if __name__=='__main__':stage('transfer_readouts',[Path(__file__),OUT/'models.py',OUT/'protocol.json',C21/'IonPath_ALIGNN/frozen_migration_embeddings_v1.npz'],lambda:sorted(str(p.relative_to(OUT)) for p in (OUT/'transfer').rglob('*') if p.is_file())+['transfer_readout_predictions.csv.gz','transfer_cache_provenance.json','data/random_encoder_endpoint_embeddings.npz'],run)
