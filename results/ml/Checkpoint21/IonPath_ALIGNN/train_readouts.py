"""Executed migration-readout study using frozen CP21 neural protocol."""
from pathlib import Path
import sys,time,json,argparse
import pandas as pd
import numpy as np
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(OUT),str(OUT/'XGBoost'),str(OUT/'IonPath_ALIGNN')]
from preflight import verify,sha,log
from learning import metrics
from readouts import load_population,fit_readout,predict_readout,export_readout,LINEAGE

def main(task):
    verify();started=time.monotonic();dest=OUT/'IonPath_ALIGNN'/('Task'+task);dest.mkdir(parents=True,exist_ok=True)
    if (dest/'training_manifest.json').exists():raise FileExistsError('Preserve completed neural study')
    protocol=json.loads((OUT/'IonPath_ALIGNN/neural_protocol_v1.json').read_text());data,arrays=load_population(task);lookup={s:i for i,s in enumerate(data.source_record_id)}
    splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');splits=splits[(splits.task_population==('A_cathode61' if task=='A' else 'LiTraj1681')) & (splits.inner_kind!='fixed_control_only')]
    kinds=protocol['heads']+protocol['controls'];kinds=[k for k in kinds if task!='A' or k not in ['Virtual_Attention','Random_Frozen_Ridge','Midpoint_Ridge']];rows=[];epochs=[]
    for n,s in enumerate(splits.itertuples(),1):
        train=np.array([lookup[x] for x in s.train_ids.split(';')]);test=np.array([lookup[x] for x in s.test_ids.split(';')]);groupfield=s.group_field
        assert not set(train)&set(test)
        if s.validation!='published_split_replication':assert not set(data.iloc[train][groupfield])&set(data.iloc[test][groupfield])
        for kind in kinds:
            fit=fit_readout(task,kind,data,arrays,train,groupfield,task+':'+s.validation+':'+s.split_id+':'+kind);values=predict_readout(fit,data,arrays,test)
            for idx,p in zip(test,values):
                r=data.iloc[idx];rows.append(dict(task=task,validation=s.validation,split_id=s.split_id,model_id=kind,source_record_id=r.source_record_id,evaluation_group=r[groupfield],material_id=r.get('material_id',''),mobile_ion=r.get('mobile_ion','Li'),actual_eV=r.target_eV,prediction_eV=float(p),absolute_error_eV=abs(r.target_eV-p),seed=2101,selected_epochs=fit['epochs'],outer_targets_used_for_training=False))
            epochs.append(dict(task=task,validation=s.validation,split_id=s.split_id,model_id=kind,selected_epochs=fit['epochs'],history=fit['history']))
        pd.DataFrame(rows).to_csv(dest/'fold_predictions.partial.csv',index=False);print('Neural',task,n,'/',len(splits),s.validation,s.split_id,flush=True)
    predictions=pd.DataFrame(rows);predictions.to_csv(dest/'fold_predictions.csv',index=False);(dest/'fold_predictions.partial.csv').unlink()
    scores=[];groups=[]
    for (v,m),p in predictions.groupby(['validation','model_id']):
        scores.append(dict(task=task,validation=v,model_id=m,**metrics(p.actual_eV,p.prediction_eV,p.evaluation_group,p.material_id if task!='A' else None)))
        for g,r in p.groupby('evaluation_group'):groups.append(dict(task=task,validation=v,model_id=m,evaluation_group=g,**metrics(r.actual_eV,r.prediction_eV,r.evaluation_group)))
    pd.DataFrame(scores).to_csv(dest/'neural_model_comparison.csv',index=False);pd.DataFrame(groups).to_csv(dest/'structure_metrics.csv',index=False)
    (dest/'epoch_selection_v1.json').write_text(json.dumps(epochs,separators=(',',':'))+'\n')
    full=np.arange(len(data));groupfield='connected_group' if task=='A' else 'structure_equivalence_group';fit=fit_readout(task,'Regularized_MLP',data,arrays,full,groupfield,task+':all_data_interface_fixed_regularized_MLP');export_readout(fit,dest/'models',dict(task=task,population=len(data),target='reported cathode Em' if task=='A' else 'original DFT PBE profile range',units='eV',all_data_refit_not_OOF=True,bulk_encoder_modified=False,selection='fixed prespecified architecture;epoch selection inner only'))
    (dest/'fit_lineage.json').write_text(json.dumps(LINEAGE,separators=(',',':'))+'\n')
    manifest=dict(task=task,status='complete',seconds=time.monotonic()-started,n_paths=len(data),outer_splits=len(splits),fit_calls=len(LINEAGE),protocol_sha256=sha(OUT/'IonPath_ALIGNN/neural_protocol_v1.json'),features='frozen bulk ALIGNN graph/node embeddings;training-only PCA;CpairedBVSE',source_targets_modified=False,backbone_supervised_updates=0,output_sha256={p.name:sha(p) for p in dest.glob('*.csv')})
    (dest/'training_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');verify();log('neural_readouts_complete',**manifest);print(json.dumps(manifest,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--task',choices=['A','B','C'],required=True);args=parser.parse_args()
    with threadpool_limits(limits=1):main(args.task)
