"""Separate group-conformal fits and deployment inference on exact existing inputs."""
import importlib.util
import numpy as np,pandas as pd
from scipy.stats import norm
from sklearn.model_selection import GroupShuffleSplit
from scipy.spatial.distance import cdist
from common import *
environment()
import models
from train import data,split
def conformal():
    d,z,r=data();names=js(OUT/'refinement_feature_blocks.json')['BVSE'];y=d.target_eV.to_numpy();rows=[];locks=[]
    for fold in range(3):
        tr,te,_,g=split('host_chemistry',fold,d,r);a,b=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=22319).split(tr,groups=g[tr]));a,b=tr[a],tr[b];assert not set(g[a])&set(g[b]);m=models.Fitted('GP',names,models.CONFIGS['GP'][0]).fit(d,z,a,g,OUT/f'calibration/fold{fold}',f'group-conformal/{fold}/proper-training')
        pb,sb=m.predict(d.iloc[b],z[b],True);pt,st=m.predict(d.iloc[te],z[te],True);score=pd.Series(abs(pb-y[b])/np.maximum(sb,1e-12)).groupby(g[b]).max().to_numpy();rank=int(np.ceil((len(score)+1)*.9));assert rank<=len(score);q=float(np.sort(score)[rank-1])
        for i,p,s in zip(te,pt,st):rows.append(dict(fold=fold,source_record_id=d.source_record_id.iloc[i],group=g[i],actual_eV=y[i],prediction_eV=p,SD_eV=s,nominal=.9,lower_eV=p-q*s,upper_eV=p+q*s,covered=bool(abs(y[i]-p)<=q*s),calibration_groups=len(score),rank=rank,q=q))
        for role,ix in [('proper_train',a),('calibration',b),('test',te)]:locks.extend(dict(fold=fold,source_record_id=d.source_record_id.iloc[i],group=g[i],role=role) for i in ix)
    pd.DataFrame(rows).to_csv(OUT/'group_conformal_predictions.csv',index=False);pd.DataFrame(locks).to_csv(OUT/'group_conformal_split_lock.csv',index=False)
def candidates():
    d,z,r=data();index={s:i for i,s in enumerate(d.source_record_id)};q=pd.read_csv(L/'path_prediction_input_registry.csv');q=q[q.population.isin(['frozen_BC_source_path','22I_prospective_LMSO'])]
    spec=importlib.util.spec_from_file_location('historical_symmetry',D/'feature_rules.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);pf=mod.add_symmetry(pd.read_csv(I/'candidate_physical_features.csv')).set_index('candidate_id');pz=np.load(I/'candidate_frozen_embeddings.npz');rows=[]
    for rec in q.itertuples():
        new=rec.population=='22I_prospective_LMSO';frame=pf.loc[[rec.path_id]] if new else d.iloc[[index[rec.path_id]]];Z=pz[rec.path_id+'::combined'] if new else z[[index[rec.path_id]]]
        for block in ['full'] if new else ['full','BVSE']:
            for family in ['XGBoost','GP','AIGINN']:
                for seed in SEEDS if family=='AIGINN' else SEEDS[:1]:
                    path=OUT/f'jobs/deployment_-1_{block}/outer/{family}_seed{seed}';m=models.load(path);p,s=m.predict(frame,Z,True);rows.append(dict(candidate_id=rec.candidate_id,formula=rec.formula,path_id=rec.path_id,block=block,model=family,seed=seed,prediction_eV=float(p[0]),SD_eV=float(s[0]) if s is not None else None,training_path_seen=not new,training_parent_seen=True,prospective_geometry=new,relaxed_minimum_verified=False if new else None,target='nonspin-PBE sampled-profile range,eV',applicability='LIMITED_KNOWN_PARENT_UNRELAXED' if new else 'SEEN_TRAINING_RECORD',model_path=str(path.relative_to(OUT)),model_sha256=sha(path/'model.json')))
    p=pd.DataFrame(rows);p.to_csv(OUT/'candidate_predictions_per_seed.csv',index=False);short=pd.read_csv(L/'fifteen_material_shortlist.csv');coverage=[]
    for rec in short.itertuples():
        v=p[p.candidate_id==rec.candidate_id];known=d[d.candidate_id==rec.candidate_id];ix=known.index
        coverage.append(dict(candidate_id=rec.candidate_id,formula=rec.formula,mobile_ion=rec.mobile_ion,training_records=len(known),framework_groups=r.iloc[ix].framework_group.nunique(),host_groups=r.iloc[ix].host_component.nunique(),predicted_paths=v.path_id.nunique(),status='EXPLORATORY_KNOWN_PARENT' if len(v) else 'UNSUPPORTED_NO_EXACT_PATH_INPUT',unseen_material_validation=False,unseen_family_validation=False,Li_to_Na_validation=False,material_specific_model_comparison='insufficient independent groups for a defensible material-specific baseline'))
    pd.DataFrame(coverage).to_csv(OUT/'fifteen_material_coverage.csv',index=False)
if __name__=='__main__':
    stage('conformal',[Path(__file__),OUT/'models.py',OUT/'protocol.json'],lambda:sorted(str(p.relative_to(OUT)) for p in (OUT/'calibration').rglob('*') if p.is_file())+['group_conformal_predictions.csv','group_conformal_split_lock.csv'],conformal)
    stage('candidate_inference',[Path(__file__),OUT/'models.py']+sorted((OUT/'jobs').glob('deployment_*/outer/*/model.json')),['candidate_predictions_per_seed.csv','fifteen_material_coverage.csv'],candidates)
