"""Matched random-encoder control at three framework budgets, using real cached features."""
import numpy as np,pandas as pd
from sklearn.model_selection import GroupKFold
from common import *
environment()
import models
from train import data,split
def run():
    d,_,r=data();z=np.load(OUT/'data/random_encoder_endpoint_embeddings.npz')['combined'];names=js(OUT/'refinement_feature_blocks.json')['BVSE'];y=d.target_eV.to_numpy();rows=[]
    for fold in range(3):
        pool,test,_,g=split('framework',fold,d,r)
        for seed in [22311,22312,22313]:
            u=np.array(sorted(set(g[pool])));np.random.default_rng(seed).shuffle(u)
            for frac in [.2,.6,1.]:
                keep=u[:int(np.ceil(len(u)*frac))];ix=pool[np.isin(g[pool],keep)];scores=[];folder=OUT/f'transfer_learning/fold{fold}_selection{seed}/{frac}'
                for ci,c in enumerate(models.CONFIGS['AIGINN'][:2]):
                    oo=np.full(len(d),np.nan)
                    for k,(a,b) in enumerate(GroupKFold(2).split(ix,groups=g[ix])):
                        a,b=ix[a],ix[b];m=models.Fitted('AIGINN',names,c).fit(d,z,a,g,folder/f'inner{ci}_{k}',f'transfer-learning/{fold}/{seed}/{frac}/inner');oo[b]=m.predict(d.iloc[b],z[b])
                    scores.append(models.macro(y[ix],oo[ix],g[ix]))
                ci=int(np.argmin(scores));m=models.Fitted('AIGINN',names,models.CONFIGS['AIGINN'][ci]).fit(d,z,ix,g,folder/'outer',f'transfer-learning/{fold}/{seed}/{frac}/outer');p=m.predict(d.iloc[test],z[test]);rows.append(dict(fold=fold,selection_seed=seed,fraction=frac,training_groups=len(keep),group_MAE_eV=models.macro(y[test],p,g[test]),encoder='Frozen_random_MPT'))
        print('transfer learning budgets fold',fold,flush=True)
    pd.DataFrame(rows).to_csv(OUT/'transfer_learning_curve_random.csv',index=False)
if __name__=='__main__':stage('transfer_learning_curve',[Path(__file__),OUT/'models.py',OUT/'protocol.json',OUT/'data/random_encoder_endpoint_embeddings.npz'],lambda:sorted(str(p.relative_to(OUT)) for p in (OUT/'transfer_learning').rglob('*') if p.is_file())+['transfer_learning_curve_random.csv'],run)
