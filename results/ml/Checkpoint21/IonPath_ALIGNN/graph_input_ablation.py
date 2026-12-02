"""Post-hoc mechanistic control;not a new outer-selected prediction model.

Keep head architecture and training protocol,zero every graph-PC input,retain
the12 physical inputs (plus verified BVSE for C). No headline result is replaced.
"""
from pathlib import Path
import sys,json,time
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(OUT),str(OUT/'XGBoost'),str(OUT/'IonPath_ALIGNN')]
from preflight import verify,sha,log
from readouts import load_population,fit_readout,predict_readout,LINEAGE
from learning import metrics

def main():
    verify();start=time.monotonic();folder=OUT/'IonPath_ALIGNN/GraphInputAblation';folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():raise FileExistsError('Preserve diagnostic')
    protocol=dict(hypothesis='The physical branch may explain most gated-fusion gains;bulk frozen embeddings need an incremental-value control.',literature='Xu2023 small-data representation selection;LiTraj2025 physical descriptors',hypothesis_generated_after_main_outer_results=True,role='post-hoc diagnostic,not confirmatory validation or model selection',architecture='same Gated_Physics,all32 graph PCs set exactly zero in training,early validation and testing',seed=2101,training_protocol_sha256=sha(OUT/'IonPath_ALIGNN/neural_protocol_v1.json'),outer_test_reused=True,no_primary_artifact_replaced=True)
    (folder/'diagnostic_protocol_v1.json').write_text(json.dumps(protocol,indent=2)+'\n');rows=[];splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');splits=splits[splits.validation=='structure_equivalence_5fold']
    for task in ['B','C']:
        data,arrays=load_population(task);lookup={s:i for i,s in enumerate(data.source_record_id)}
        for s in splits.itertuples():
            train=np.array([lookup[x] for x in s.train_ids.split(';')]);test=np.array([lookup[x] for x in s.test_ids.split(';')]);fit=fit_readout(task,'Gated_Physics',data,arrays,train,s.group_field,task+':graph_input_diagnostic:'+s.split_id,zero_graph=True);assert fit['transform'].zero_graph;assert not fit['transform'].transform(arrays,data,test)['z'].abs().any();p=predict_readout(fit,data,arrays,test)
            for idx,pred in zip(test,p):r=data.iloc[idx];rows.append(dict(task=task,split_id=s.split_id,model_id='Gated_Physics_graph_zeroed',source_record_id=r.source_record_id,evaluation_group=r.structure_equivalence_group,actual_eV=r.target_eV,prediction_eV=float(pred)))
    d=pd.DataFrame(rows);d.to_csv(folder/'fold_predictions.csv',index=False);scores=[dict(task=t,model_id=m,**metrics(p.actual_eV,p.prediction_eV,p.evaluation_group)) for (t,m),p in d.groupby(['task','model_id'])];pd.DataFrame(scores).to_csv(folder/'model_comparison.csv',index=False);(folder/'fit_lineage.json').write_text(json.dumps(LINEAGE,separators=(',',':'))+'\n');report=dict(status='complete',seconds=time.monotonic()-start,outer_test_reused_as_diagnostic=True,primary_models_changed=False,actual_graph_input_zero_verified=True,output_sha256={p.name:sha(p) for p in folder.glob('*.csv')});(folder/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('graph_information_increment_control',**report);print(pd.DataFrame(scores).to_string(index=False))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
