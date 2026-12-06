"""Budget-local learning curves and equal-group-budget retrospective acquisition."""
import argparse,gc
import numpy as np,pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from scipy.spatial.distance import cdist
from common import *
environment()
import models
from train import data,split
FRACTIONS=[.2,.4,.6,.8,1.];SELECT_SEEDS=[22311,22312,22313]
def learning(fold,seed):
    d,z,r=data();pool,test,_,g=split('framework',fold,d,r);u=np.array(sorted(set(g[pool])));np.random.default_rng(seed).shuffle(u);names=js(OUT/'refinement_feature_blocks.json')['BVSE'];y=d.target_eV.to_numpy();rows=[];selected=[]
    folder=OUT/'learning'/f'fold{fold}_selection{seed}'
    for frac in FRACTIONS:
        keep=u[:max(4,int(np.ceil(len(u)*frac)))];ix=pool[np.isin(g[pool],keep)]
        for v in keep:selected.append(dict(fraction=frac,group=v))
        for fam in ['XGBoost','GP','AIGINN']:
            configs=models.CONFIGS[fam][:2];scores=[]
            for ci,c in enumerate(configs):
                oo=np.full(len(d),np.nan)
                for k,(a,b) in enumerate(GroupKFold(2).split(ix,groups=g[ix])):
                    a,b=ix[a],ix[b];m=models.Fitted(fam,names,c).fit(d,z,a,g,folder/f'{frac}/{fam}/inner{ci}_{k}',f'learning/{fold}/{seed}/{frac}/{fam}/inner');oo[b]=m.predict(d.iloc[b],z[b]);del m
                scores.append(models.macro(y[ix],oo[ix],g[ix]))
            ci=int(np.argmin(scores));m=models.Fitted(fam,names,configs[ci]).fit(d,z,ix,g,folder/f'{frac}/{fam}/outer',f'learning/{fold}/{seed}/{frac}/{fam}/outer');p=m.predict(d.iloc[test],z[test]);pt=m.predict(d.iloc[ix],z[ix]);rows.append(dict(fold=fold,selection_seed=seed,fraction=frac,model=fam,training_groups=len(keep),training_records=len(ix),test_groups=len(set(g[test])),group_MAE_eV=models.macro(y[test],p,g[test]),training_group_MAE_eV=models.macro(y[ix],pt,g[ix]),selected_configuration=ci))
            del m;gc.collect()
        print(json.dumps(dict(study='learning',fold=fold,seed=seed,fraction=frac)),flush=True)
    folder.mkdir(parents=True,exist_ok=True);pd.DataFrame(rows).to_csv(folder/'scores.csv',index=False);pd.DataFrame(selected).to_csv(folder/'acquired_groups.csv',index=False)
def active(fold,seed):
    d,z,r=data();pool,test,_,g=split('host_chemistry',fold,d,r);u=np.array(sorted(set(g[pool])));names=js(OUT/'refinement_feature_blocks.json')['BVSE'];y=d.target_eV.to_numpy();X=d[names].to_numpy(float)
    rng=np.random.default_rng(seed);order=rng.permutation(len(u));start=order[:int(np.ceil(.2*len(u)))];initial=pool[np.isin(g[pool],u[start])];scale=StandardScaler().fit(X[initial]);gx=pd.DataFrame(scale.transform(X[pool])).groupby(g[pool]).mean().loc[u].to_numpy()
    # Unlabeled pool covariates only; calibration of this representation uses initial acquired records.
    clusters=KMeans(n_clusters=min(12,len(u)),n_init=5,random_state=seed).fit(gx).labels_
    configs={'GP':models.CONFIGS['GP'][0],'XGBoost':models.CONFIGS['XGBoost'][1],'AIGINN':models.CONFIGS['AIGINN'][0]};folder=OUT/'acquisition'/f'fold{fold}_selection{seed}';rows=[];acq=[]
    for strategy in ['random','cluster','farthest','uncertainty','uncertainty_diversity','disagreement']:
        chosen=list(start);acq.extend(dict(strategy=strategy,fraction=.2,group=u[k],acquisition_round=0) for k in chosen)
        for step,frac in enumerate(FRACTIONS):
            ix=pool[np.isin(g[pool],u[chosen])];assert not set(g[ix])&set(g[test]);target_n=int(np.ceil(frac*len(u)));assert len(chosen)==target_n
            fitted={};allpred={};sd=None
            # Three neural seeds quantify readout variation, not calibrated uncertainty.
            for fam in ['GP','XGBoost','AIGINN']:
                seeds=SEEDS if fam=='AIGINN' else SEEDS[:1];pp=[]
                for s in seeds:
                    path=folder/strategy/str(frac)/f'{fam}_{s}';m=models.Fitted(fam,names,configs[fam],s).fit(d,z,ix,g,path,f'acquisition/{fold}/{seed}/{strategy}/{frac}/{fam}');p,ss=m.predict(d.iloc[np.r_[pool,test]],z[np.r_[pool,test]],True);pp.append(p)
                    if ss is not None:sd=ss[:len(pool)]
                    del m
                allpred[fam]=np.mean(pp,axis=0)
                rows.append(dict(fold=fold,selection_seed=seed,strategy=strategy,fraction=frac,model=fam,training_groups=len(chosen),training_records=len(ix),group_MAE_eV=models.macro(y[test],allpred[fam][len(pool):],g[test]),neural_seed_SD_mean_eV=float(np.std(pp,axis=0).mean()) if fam=='AIGINN' else None))
            if step==len(FRACTIONS)-1:continue
            remain=[k for k in range(len(u)) if k not in chosen];need=int(np.ceil(FRACTIONS[step+1]*len(u)))-len(chosen)
            unc=pd.Series(sd).groupby(g[pool]).mean().loc[u].to_numpy();dis=pd.Series(np.std(np.column_stack([allpred[k][:len(pool)] for k in ['GP','XGBoost','AIGINN']]),axis=1)).groupby(g[pool]).mean().loc[u].to_numpy()
            # Batch is selected before revealing any new batch labels.
            for j in range(need):
                dist=cdist(gx[remain],gx[chosen]).min(axis=1)
                if strategy=='random':k=next(k for k in order if k in remain)
                elif strategy=='farthest':k=remain[int(np.argmax(dist))]
                elif strategy=='uncertainty':k=remain[int(np.argmax(unc[remain]))]
                elif strategy=='uncertainty_diversity':k=remain[int(np.argmax((unc[remain]/max(unc[remain].max(),1e-12))*(dist/max(dist.max(),1e-12))))]
                elif strategy=='disagreement':k=remain[int(np.argmax(dis[remain]))]
                else:
                    counts=np.bincount(clusters[chosen],minlength=12);score=1/(1+counts[clusters[remain]])+1e-3*dist;k=remain[int(np.argmax(score))]
                chosen.append(k);remain.remove(k);acq.append(dict(strategy=strategy,fraction=FRACTIONS[step+1],group=u[k],acquisition_round=step+1))
            gc.collect()
        print(json.dumps(dict(study='acquisition',fold=fold,seed=seed,strategy=strategy)),flush=True)
    folder.mkdir(parents=True,exist_ok=True);pd.DataFrame(rows).to_csv(folder/'scores.csv',index=False);pd.DataFrame(acq).to_csv(folder/'acquired_groups.csv',index=False)
def main():
    p=argparse.ArgumentParser();p.add_argument('--part',choices=['learning','acquisition'],required=True);a=p.parse_args()
    for fold in range(3):
        for seed in SELECT_SEEDS:
            folder=OUT/a.part/f'fold{fold}_selection{seed}'
            # Directory is named acquisition in both the code and stage declaration.
            stage(f'{a.part}_{fold}_{seed}',[Path(__file__),OUT/'models.py',OUT/'protocol.json'],lambda:sorted(str(p.relative_to(OUT)) for p in folder.rglob('*') if p.is_file()),lambda:learning(fold,seed) if a.part=='learning' else active(fold,seed))
if __name__=='__main__':main()
