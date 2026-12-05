"""Controlled learning curves and exact historical fixed-kernel GP recipe."""
import numpy as np,pandas as pd,gc
from sklearn.preprocessing import StandardScaler
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel,Matern,WhiteKernel
from common import *
environment()
import models
def work():
    d=pd.read_csv(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv');registry=pd.read_csv(OUT/'group_registry.csv');blocks=js(OUT/'feature_blocks.json');protocol=js(OUT/'training_protocol_v1.json')
    with np.load(OUT/'data/frozen_endpoint_embeddings_v1.npz') as a:Z=a['combined']
    splits=pd.read_csv(OUT/'locked_outer_splits.csv');curves=[];historical=[];lineage=[];models.FIT_LOG.clear()
    for scheme in ['framework','host_chemistry']:
      groups=registry['framework_group' if scheme=='framework' else 'host_component'].to_numpy()
      for fold in range(3):
        q=splits[(splits.scheme==scheme)&(splits.outer_fold==fold)].set_index('source_record_id');role=d.source_record_id.map(q.role).to_numpy();tr=np.flatnonzero(role=='train');te=np.flatnonzero(role=='test')
        for task in ['P_structural','P_BVSE_aux']:
            names=blocks['structural']+(['BVSE_input_eV'] if task!='P_structural' else [])
            # Faithful CP21/22D GP transform: drop only constants in this train partition.
            names=[n for n in names if np.ptp(d.iloc[tr][n].to_numpy(float))>1e-12]
            scaler=StandardScaler().fit(d.iloc[tr][names]);kernel=ConstantKernel(1.,'fixed')*Matern(np.sqrt(len(names)),length_scale_bounds='fixed',nu=1.5)+WhiteKernel(.05,'fixed')
            gp=GaussianProcessRegressor(kernel=kernel,optimizer=None,normalize_y=True,random_state=2101).fit(scaler.transform(d.iloc[tr][names]),d.target_eV.to_numpy()[tr])
            p,sd=gp.predict(scaler.transform(d.iloc[te][names]),return_std=True)
            for j,ix in enumerate(te):historical.append(dict(scheme=scheme,outer_fold=fold,task=task,model='Historical_fixed_GP',seed=2101,source_record_id=d.source_record_id.iloc[ix],validation_group=groups[ix],
                actual_eV=d.target_eV.iloc[ix],prediction_eV=float(p[j]),GP_SD_eV=float(sd[j]),evaluation_kind='fixed historical recipe on newly locked outer groups'))
            lineage.append(dict(context=f'{scheme}/{fold}/{task}/historical_fixed_GP',training_ids=d.iloc[tr].source_record_id.tolist(),training_groups=sorted(set(groups[tr])),
                transformer_fit_ids=d.iloc[tr].source_record_id.tolist(),kernel=str(kernel),constant_columns_dropped=True,optimizer=None,source='CP21 learning.Fitted GP implementation; same CP22D symmetric feature block',historical_artifact_modified=False))
        if scheme!='framework':continue
        selected=pd.read_csv(OUT/'jobs'/f'{scheme}_{fold}_P_structural/selections.csv').set_index('family')
        for fraction in [.25,.5]:
            unique=np.array(sorted(set(groups[tr])));rng=np.random.default_rng(22140+fold);rng.shuffle(unique);kept=set(unique[:max(3,int(len(unique)*fraction))]);sub=np.array([ix for ix in tr if groups[ix] in kept])
            for family in ['XGBoost','GP','AIGINN']:
                config=json.loads(selected.loc[family,'config'])
                fitted=models.Fitted(family,'P_structural',blocks['structural'],config,22101).fit(d,Z,sub,groups,f'{scheme}/{fold}/learning_curve/{fraction}/{family}')
                pred=fitted.predict(d.iloc[te],Z[te])
                curves.append(dict(scheme=scheme,outer_fold=fold,model=family,fraction=fraction,training_records=len(sub),training_groups=len(kept),test_records=len(te),test_groups=len(set(groups[te])),
                    group_MAE_eV=models.macro(d.target_eV.to_numpy()[te],pred,groups[te]),test_targets_used_for_selection=False))
                del fitted;gc.collect()
        full=pd.read_csv(OUT/'jobs'/f'{scheme}_{fold}_P_structural/predictions.csv')
        for family in ['XGBoost','GP','AIGINN']:
            p=full[(full.model==family)&(full.seed==22101)]
            curves.append(dict(scheme=scheme,outer_fold=fold,model=family,fraction=1.,training_records=len(tr),training_groups=len(set(groups[tr])),test_records=len(te),test_groups=len(set(groups[te])),
                group_MAE_eV=models.macro(p.actual_eV,p.prediction_eV,p.validation_group),test_targets_used_for_selection=False))
    pd.DataFrame(curves).to_csv(OUT/'learning_curves.csv',index=False)
    pd.DataFrame(historical).to_csv(OUT/'historical_fixed_GP_new_splits.csv',index=False)
    dump('additional_fit_lineage.json',lineage+models.FIT_LOG)
    dump('additional_experiments_summary.json',dict(learning_curve_fits=len(models.FIT_LOG),historical_fixed_GP_fits=len(lineage),
        historical_kernel_recipe_reproduced=True,original_predictions_reproduced=False,new_validation_partitions=True,learning_curve_parameters_selected_inside_outer_training=True))
INPUTS=[OUT/n for n in ['data/Dataset_P_Qualified_Profile_Ranges_v1.csv','data/frozen_endpoint_embeddings_v1.npz','group_registry.csv','locked_outer_splits.csv','feature_blocks.json','training_protocol_v1.json','models.py','common.py']]
INPUTS += sorted((OUT/'jobs').glob('framework_*_P_structural/selections.csv'))+sorted((OUT/'jobs').glob('framework_*_P_structural/predictions.csv'))+[C21/'XGBoost/learning.py',Path(__file__)]
OUTPUTS=['learning_curves.csv','historical_fixed_GP_new_splits.csv','additional_fit_lineage.json','additional_experiments_summary.json']
if __name__=='__main__':stage('04_controlled_additional_experiments',INPUTS,OUTPUTS,work)
