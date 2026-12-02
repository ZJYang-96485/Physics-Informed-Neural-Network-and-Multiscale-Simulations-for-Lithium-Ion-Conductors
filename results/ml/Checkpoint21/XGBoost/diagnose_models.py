"""Versioned correction of one diagnostic; fixed leave-block-out and rank audit.

Headline model fits, original prediction files and original manifests are preserved.
This script does not select model configurations using held-out outcomes.
"""
from pathlib import Path
import sys,json,time,copy
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from preflight import sha,verify,log
from learning import Fitted,metrics,FIT_LOG,PARTITIONS

def main():
    started=time.monotonic();verify();protocol=json.loads((OUT/'XGBoost/training_protocol.json').read_text());blocks=protocol['feature_blocks']
    split=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');summaries=[]
    for task in 'ABC':
        folder=OUT/'XGBoost'/('Task'+task)
        if (folder/'diagnostic_audit_v2.json').exists():continue
        data=pd.read_csv(OUT/'Data'/('Cathode_Physics_Features_v1.csv' if task=='A' else 'LiTraj_Physics_Features_v1.csv')).set_index('source_record_id',drop=False)
        if task!='A':data['structure_equivalence_group']=data.structure_group
        chosen=split[(split.task_population==('A_cathode61' if task=='A' else 'LiTraj1681')) & split.validation.isin(['A_historical_LOGO','structure_equivalence_5fold','published_split_replication'])]
        rows=[];removed=[];records=[]
        for s in chosen.itertuples():
            train=data.loc[s.train_ids.split(';')].copy();test=data.loc[s.test_ids.split(';')].copy();train['fit_group']=train[s.group_field];test['fit_group']=test[s.group_field]
            rec=copy.deepcopy(protocol['endpoint_recipes']['XGB_shallow']);rec['use_BVSE']=task=='C';context=task+':diagnostic_v2:'+s.validation+':'+s.split_id
            full=Fitted(rec,blocks,context+':control').fit(train);names=full.transformer.names
            importance=abs(full.native_shap(train)[0][:,:-1]).mean(axis=0);top=names[int(np.argmax(importance))]
            removals={'remove_chemistry':[x for x in names if any(t in x for t in ['host_','_radius_A_','electronegativity','_Z_'])],
              'remove_voronoi':[x for x in names if any(t in x for t in ['voro','face_effective'])],
              'remove_local_coordination':[x for x in names if any(t in x for t in ['CN_','radial_distortion','anion_q4'])],
              'remove_edge_geometry':[x for x in names if any(t in x for t in ['hop_length','edge_length','segment_'])],
              'remove_topology':[x for x in names if 'H1_' in x or 'H0_' in x]}
            if task=='C':removals['remove_BVSE']=['BVSE_input_eV'];removals['corrected_training_top_out']=[top]
            for label,names_out in removals.items():
                recipe=copy.deepcopy(rec);recipe['feature_block']='diagnostic_reduced';recipe['use_BVSE']=bool(task=='C' and 'BVSE_input_eV' not in names_out)
                red=blocks|dict(diagnostic_reduced=[k for k in blocks['Combined_Physics'] if k not in names_out]);fit=Fitted(recipe,red,context+':'+label).fit(train)
                assert not set(names_out)&set(fit.transformer.names)
                p=fit.predict(test);rows.append(dict(task=task,validation=s.validation,split_id=s.split_id,diagnostic=label,removed_features=';'.join(names_out),**metrics(test.target_eV,p,test.fit_group)))
                removed.append(dict(validation=s.validation,split_id=s.split_id,diagnostic=label,removed_features=names_out,actual_input_features=fit.transformer.names,verified_absent=True))
                if label=='corrected_training_top_out':
                    for row,pred in zip(test.itertuples(),p):records.append(dict(task=task,validation=s.validation,split_id=s.split_id,model_id='Leave_training_top_feature_out',source_record_id=row.source_record_id,evaluation_group=getattr(row,s.group_field),actual_eV=row.target_eV,prediction_eV=float(pred),removed_feature=top))
        pd.DataFrame(rows).to_csv(folder/'leave_feature_block_out_v2.csv',index=False)
        (folder/'removed_input_certificates_v2.json').write_text(json.dumps(removed,indent=2)+'\n')
        if records:pd.DataFrame(records).to_csv(folder/'top_feature_removal_corrected_v2.csv',index=False)
        imp=pd.read_csv(folder/'feature_importance_stability.csv');imp=imp[~imp.feature_name.str.startswith('BLOCK:')];ranks=[];freq=[]
        for v,part in imp.groupby('validation'):
            units=[]
            for (sid,seed),a in part.groupby(['split_id','seed']):
                values=a.set_index('feature_name').heldout_mean_abs_SHAP;units.append((sid,int(seed),values))
            for i,(sa,seed_a,a) in enumerate(units):
                for sb,seed_b,b in units[i+1:]:
                    common=a.index.intersection(b.index);rho=spearmanr(a.loc[common],b.loc[common]).statistic if len(common)>2 and a.loc[common].std()>0 and b.loc[common].std()>0 else np.nan
                    ranks.append(dict(validation=v,split_a=sa,split_b=sb,seed_a=seed_a,seed_b=seed_b,n_common_features=len(common),spearman=float(rho),comparison='seed' if sa==sb else 'fold_and_seed'))
            for name,a in part.groupby('feature_name'):
                top=0;available=0
                for _,_,values in units:
                    if name in values:available+=1;top+=name in values.nlargest(5).index
                freq.append(dict(validation=v,feature_name=name,top5_frequency=top/available,available_fits=available,total_fits=len(units),interpretation='diagnostic ranking stability;not causality or selection from outer tests'))
        pd.DataFrame(ranks).to_csv(folder/'feature_rank_correlations_v1.csv',index=False);pd.DataFrame(freq).to_csv(folder/'feature_selection_frequency_v1.csv',index=False)
        report=dict(task=task,status='complete',correction='TaskC original top-out diagnostic retained BVSE inadvertently; v2 explicitly removes actual scalar' if task=='C' else 'no headline correction needed',headline_results_changed=False,diagnostic_fit_calls=len(rows),output_sha256={p.name:sha(p) for p in folder.glob('*v2*') if p.is_file()})
        (folder/'diagnostic_audit_v2.json').write_text(json.dumps(report,indent=2)+'\n');summaries.append(report)
    (OUT/'XGBoost/diagnostic_fit_lineage_v2.json').write_text(json.dumps(dict(fits=FIT_LOG,partitions=PARTITIONS),indent=2)+'\n');verify();log('classical_diagnostics_verified',seconds=time.monotonic()-started,tasks=summaries);print('Verified diagnostic removals and rank stability',len(FIT_LOG),'fits')

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
