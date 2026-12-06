"""Paired group-level inference; no model fitting or test-driven reconfiguration."""
import numpy as np,pandas as pd
from scipy.stats import norm
from scipy.spatial.distance import cdist
from common import *
environment()
import models
from train import data,split
def boot(a):
    a=np.asarray(a);rng=np.random.default_rng(22321);v=np.mean(a[rng.integers(0,len(a),(2000,len(a)))],axis=1);return np.quantile(v,[.025,.975]).tolist()
def avg(q,keys):return q.groupby(keys,as_index=False).agg(actual_eV=('actual_eV','first'),prediction_eV=('prediction_eV','mean'),SD_eV=('SD_eV','mean'))
def run():
    d,z,r=data();q=pd.concat([pd.read_csv(p) for p in (OUT/'jobs').glob('*/predictions.csv')],ignore_index=True);q=q[q.scheme!='deployment'];q.to_csv(OUT/'outer_predictions_per_seed.csv.gz',index=False)
    a=avg(q,['scheme','fold','block','model','source_record_id','group']);a['absolute_error_eV']=abs(a.prediction_eV-a.actual_eV);a['residual_eV']=a.prediction_eV-a.actual_eV;a.to_csv(OUT/'outer_predictions_seed_mean.csv.gz',index=False)
    group=a.groupby(['scheme','block','model','fold','group'],as_index=False).absolute_error_eV.mean();group.to_csv(OUT/'group_errors.csv',index=False);metrics=[]
    for (s,b,m),v in a.groupby(['scheme','block','model']):
        e=v.groupby('group').absolute_error_eV.mean();lo,hi=boot(e);metrics.append(dict(scheme=s,block=b,model=m,records=len(v),groups=len(e),group_MAE_eV=e.mean(),pooled_MAE_eV=v.absolute_error_eV.mean(),RMSE_eV=float(np.sqrt(np.mean(v.residual_eV**2))),R2=float(1-sum(v.residual_eV**2)/sum((v.actual_eV-v.actual_eV.mean())**2)),bootstrap_low_eV=lo,bootstrap_high_eV=hi))
    pd.DataFrame(metrics).to_csv(OUT/'model_metrics.csv',index=False)
    fold=a.groupby(['scheme','block','model','fold']).agg(group_count=('group','nunique'),record_count=('source_record_id','size'),pooled_MAE_eV=('absolute_error_eV','mean')).reset_index();fold=fold.merge(group.groupby(['scheme','block','model','fold']).absolute_error_eV.mean().rename('group_MAE_eV').reset_index());fold.to_csv(OUT/'fold_metrics.csv',index=False)
    s=q.copy();s['ae']=abs(s.prediction_eV-s.actual_eV);s.groupby(['scheme','block','model','seed','group']).ae.mean().groupby(['scheme','block','model','seed']).mean().reset_index(name='group_MAE_eV').to_csv(OUT/'seed_metrics.csv',index=False)
    pairs=[]
    def compare(v,w,label):
        v=v.set_index('group').absolute_error_eV;w=w.set_index('group').absolute_error_eV;assert set(v.index)==set(w.index);delta=v-w.reindex(v.index);lo,hi=boot(delta);pairs.append(dict(comparison=label,groups=len(delta),difference_eV=float(delta.mean()),low_eV=lo,high_eV=hi,negative_favors_first=True))
    for scheme in ['host_chemistry','framework']:
        g=group[group.scheme==scheme]
        for x,y in [('AIGINN','GP'),('Average','AIGINN'),('InnerStack','AIGINN'),('GP','XGBoost'),('RandomForest','AIGINN')]:compare(g[(g.block=='BVSE')&(g.model==x)],g[(g.block=='BVSE')&(g.model==y)],f'{scheme}: {x} minus {y} BVSE')
        for m in ['XGBoost','GP','AIGINN']:compare(g[(g.block=='BVSE')&(g.model==m)],g[(g.block=='full')&(g.model==m)],f'{scheme}: {m} BVSE minus full')
    old=pd.read_csv(M/'outer_predictions_seed_mean.csv.gz');old=old[(old.scheme=='host_chemistry')&(old.task=='P_BVSE_aux')&(old.model=='AIGINN')].copy();old['absolute_error_eV']=abs(old.prediction_eV-old.actual_eV);og=old.groupby('validation_group').absolute_error_eV.mean().rename_axis('group').reset_index();compare(group.query("scheme=='host_chemistry' and block=='BVSE' and model=='Average'"),og,'22N Average minus 22M AIGINN')
    t=pd.read_csv(OUT/'transfer_readout_predictions.csv.gz');t=t.groupby(['fold','block','encoder','source_record_id','group'],as_index=False).agg(actual_eV=('actual_eV','first'),prediction_eV=('prediction_eV','mean'));t['absolute_error_eV']=abs(t.prediction_eV-t.actual_eV);t.to_csv(OUT/'transfer_seed_mean.csv.gz',index=False);tg=t.groupby(['block','encoder','group'],as_index=False).absolute_error_eV.mean();tg.groupby(['block','encoder']).absolute_error_eV.mean().reset_index().to_csv(OUT/'transfer_scores.csv',index=False)
    for b in ['full','BVSE']:compare(tg[(tg.block==b)&(tg.encoder=='Frozen_bulk_MPT')],tg[(tg.block==b)&(tg.encoder=='Frozen_random_MPT')],f'{b}: frozen bulk minus frozen random readout')
    pd.DataFrame(pairs).to_csv(OUT/'paired_group_bootstrap.csv',index=False)
    curves=pd.concat([pd.read_csv(p) for p in (OUT/'learning').glob('*/scores.csv')]);curves.to_csv(OUT/'learning_curve_scores.csv',index=False);acq=pd.concat([pd.read_csv(p) for p in (OUT/'acquisition').glob('*/scores.csv')]);assert len(acq)==810;acq.to_csv(OUT/'acquisition_scores.csv',index=False)
    uncertainty=[];novel=[]
    for scheme in ['host_chemistry','framework']:
        for foldn in range(3):
            tr,te,_,g=split(scheme,foldn,d,r);m=models.load(OUT/f'jobs/{scheme}_{foldn}_BVSE/outer/GP_seed22301');X=d[m.names].to_numpy(float);X=m.scaler.transform(X);dd=cdist(X[tr],X[tr]);dd[np.equal.outer(g[tr],g[tr])]=np.inf;threshold=float(np.quantile(dd.min(axis=1),.95));dist=cdist(X[te],X[tr]).min(axis=1)/threshold
            for sid,groupid,val in zip(d.source_record_id.iloc[te],g[te],dist):novel.append(dict(scheme=scheme,fold=foldn,source_record_id=sid,group=groupid,nearest_other_training_group_distance_over_q95=val))
        for nominal in [.5,.8,.9,.95]:
            v=a[(a.scheme==scheme)&(a.block=='BVSE')&(a.model=='GP')];covered=abs(v.prediction_eV-v.actual_eV)<=norm.ppf((1+nominal)/2)*v.SD_eV;gg=pd.DataFrame(dict(g=v.group,c=covered)).groupby('g').c.mean();uncertainty.append(dict(scheme=scheme,method='GP Gaussian',nominal=nominal,path_coverage=float(covered.mean()),mean_group_path_coverage=float(gg.mean()),simultaneous_group_coverage=None,mean_width_eV=float((2*norm.ppf((1+nominal)/2)*v.SD_eV).mean())))
    cp=pd.read_csv(OUT/'group_conformal_predictions.csv');cg=cp.groupby('group').covered.all();uncertainty.append(dict(scheme='host_chemistry',method='Separate GP group conformal',nominal=.9,path_coverage=float(cp.covered.mean()),mean_group_path_coverage=float(cp.groupby('group').covered.mean().mean()),simultaneous_group_coverage=float(cg.mean()),mean_width_eV=float((cp.upper_eV-cp.lower_eV).mean())))
    v=q[(q.scheme=='host_chemistry')&(q.block=='BVSE')&(q.model=='AIGINN')].groupby(['source_record_id','group']).agg(actual=('actual_eV','first'),mean=('prediction_eV','mean'),sd=('prediction_eV','std'));cov=abs(v['mean']-v.actual)<=1.96*v.sd;uncertainty.append(dict(scheme='host_chemistry',method='Neural three-seed nominal Gaussian diagnostic',nominal=.95,path_coverage=float(cov.mean()),mean_group_path_coverage=float(cov.groupby(level='group').mean().mean()),simultaneous_group_coverage=None,mean_width_eV=float((3.92*v.sd).mean())))
    pd.DataFrame(uncertainty).to_csv(OUT/'uncertainty_calibration.csv',index=False);pd.DataFrame(novel).to_csv(OUT/'applicability_distances.csv',index=False)
    ma=a[a.scheme=='host_chemistry'].merge(d[['source_record_id','candidate_id','formula','spacegroup_number','mobile_ion']],on='source_record_id');mat=ma[ma.candidate_id.notna()].groupby(['candidate_id','block','model']).agg(records=('source_record_id','size'),groups=('group','nunique'),pooled_MAE_eV=('absolute_error_eV','mean')).reset_index();mat.to_csv(OUT/'material_OOF_diagnostics.csv',index=False)
    shap=[]
    for f in (OUT/'jobs').glob('host_chemistry_*_BVSE/training_SHAP.csv'):
        v=pd.read_csv(f);v['fold']=int(f.parent.name.split('_')[-2]);shap.append(v)
    pd.concat(shap).to_csv(OUT/'training_SHAP_by_fold.csv',index=False)
    dump('analysis_summary.json',dict(host_BVSE_scores={x['model']:x['group_MAE_eV'] for x in metrics if x['scheme']=='host_chemistry' and x['block']=='BVSE'},bootstrap_scope='2000 paired held-out-group resamples conditional on fitted folds; not 2000 new training runs; no multiplicity-adjusted winner claim',learning_curve_runs=len(curves),acquisition_scores=len(acq),profile_external_status=js(OUT/'external_feasibility.json')['profile_track']))
if __name__=='__main__':stage('analyze',[Path(__file__),OUT/'protocol.json']+sorted((OUT/'jobs').glob('*/predictions.csv'))+sorted((OUT/'acquisition').glob('*/scores.csv')),['outer_predictions_per_seed.csv.gz','outer_predictions_seed_mean.csv.gz','group_errors.csv','model_metrics.csv','fold_metrics.csv','seed_metrics.csv','paired_group_bootstrap.csv','transfer_seed_mean.csv.gz','transfer_scores.csv','learning_curve_scores.csv','acquisition_scores.csv','uncertainty_calibration.csv','applicability_distances.csv','material_OOF_diagnostics.csv','training_SHAP_by_fold.csv','analysis_summary.json'],run)
