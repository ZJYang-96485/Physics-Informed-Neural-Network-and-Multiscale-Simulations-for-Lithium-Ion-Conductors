"""Freeze a bounded prospective search; unrun scores remain missing, never zero."""
from pathlib import Path
import json,sys
from datetime import datetime,timezone
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];sys.path[:0]=[str(ROOT),str(HERE)]
from checkpoint20a_preflight import verify,sha

def main():
    verify();path=HERE/'Checkpoint20A_XGB_Controlled_Protocol.json'
    if path.exists():raise FileExistsError('Protocol is immutable once written; version any subsequent scientific change')
    blocks=json.loads((HERE/'Checkpoint20A_XGB_Feature_Blocks.json').read_text())
    common=dict(objective='reg:squarederror',n_estimators=80,learning_rate=.05,max_depth=1,min_child_weight=5,reg_lambda=20.,reg_alpha=.1,subsample=.8,colsample_bytree=.8,gamma=0.,random_state=404,n_jobs=1,tree_method='hist',verbosity=0)
    specs=[
      ('X0_CP19_fixed','Tree','CP19_12','unweighted',{},'Exact frozen CP19 input/parameter contract, refitted only within each future training fold.'),
      ('X1_group_weighted','Tree','CP19_12','equal_group',{},'Isolate path-count dominance under equal-group training loss.'),
      ('X2_endpoint_depth2','Tree','Endpoint_compact','equal_group',dict(n_estimators=120,learning_rate=.03,max_depth=2),'Permit limited local geometry interactions.'),
      ('X3_endpoint_depth3','Tree','Endpoint_compact','equal_group',dict(n_estimators=160,learning_rate=.02,max_depth=3,min_child_weight=8,reg_lambda=30.),'Depth sensitivity with stronger leaf/weight constraints.'),
      ('X4_unweighted_depth2','Tree','CP19_12','unweighted',dict(n_estimators=120,learning_rate=.03,max_depth=2),'Conservative depth sensitivity on the frozen representation.'),
      ('X5_absolute','Tree','Endpoint_compact','equal_group',dict(n_estimators=120,learning_rate=.03,max_depth=2,objective='reg:absoluteerror'),'Training objective aligned with absolute-error evaluation.'),
      ('X6_robust','Tree','Endpoint_compact','equal_group',dict(n_estimators=120,learning_rate=.03,max_depth=2,min_child_weight=1,objective='reg:pseudohubererror',huber_slope=.25),'Prespecified 0.25 eV robust-loss transition; Hessian leaf constraint is not a row count.'),
      ('X7_interactions','Tree','Endpoint_compact','equal_group',dict(n_estimators=120,learning_rate=.03,max_depth=2),'Disjoint chemistry versus geometry interaction blocks; no monotonic law assumed.'),
      ('X8_linear','Linear','CP19_12','equal_group',dict(booster='gblinear',n_estimators=120,learning_rate=.05,reg_alpha=1.,reg_lambda=20.,updater='coord_descent',feature_selector='cyclic'),'Deprecated but locally available; sensitivity only, no silent replacement.'),
      ('X9_crossfit_residual','Residual','CP19_12','equal_group',dict(learning_rate=.03),'Cross-fitted Ridge base residuals, all stages inside current training groups.')]
    recipes={}
    for name,kind,block,weighting,changes,hypothesis in specs:
        params=common|changes
        if kind=='Linear':
            for key in ['max_depth','min_child_weight','subsample','colsample_bytree','gamma','tree_method']:params.pop(key,None)
        recipes[name]=dict(kind=kind,feature_block=block,weighting=weighting,parameters=params,hypothesis=hypothesis,
          frozen_CP19=name=='X0_CP19_fixed',interaction_constraints=name=='X7_interactions',complexity_rank={'Linear':0,'Tree':1,'Residual':2}[kind])
    protocol=dict(status='FROZEN_PRETRAINING_PLAN_NOT_EXECUTED',created_UTC=datetime.now(timezone.utc).isoformat(),
      task='Individual path-level DFT migration barrier; separate Cathode/General/LiNa contracts',
      recipes=recipes,feature_blocks=blocks,feature_ablation_recipe=dict(kind='Tree',weighting='equal_group',parameters=common|dict(n_estimators=120,learning_rate=.03,max_depth=2)),
      baselines=dict(Median='unweighted training median',Ridge='train-only finite-value fill / scaling, alpha10',GP='fixed Matérn3/2 with normalized-target noise variance0.05, no optimizer or restarts'),
      selection='Three inner connected-group folds; equal-group MAE; 0.01 eV practical band then fewer features, simpler recipe/depth/tree count, pooled MAE and ID. Outer labels never select a recipe.',
      outer_validation='Frozen CP19 threefold + LOGO for Cathode; full-corpus connected groups for General/LiNa. Transfer purges all overlapping global components.',
      uncertainty_max_delete_group_models=12,uncertainty='Train-only delete-group model spread and GP conditional SD; neither is independently calibrated prediction uncertainty.',
      missingness='Training-only medians, no missingness indicators, drop empty/constant columns except frozen CP19 retains constants. Source gaps are not repaired using targets.',
      feature_ablation_use='Nine fixed-recipe block comparisons; never fed back from outer scores into the nested selector.',
      exact_CP19_configuration_is_not_saved_final_estimator='The already all-B-fitted native model must never predict its own held-out validation rows as a baseline.',
      non_LiNa_identity='General replaces Na flag with mobile atomic number under a separate feature contract; the existing CP19 predictor is incompatible with other mobile ions.',
      new_source_154='Staged separately. No automatic inclusion in any training contract until role, target definition, protocol and cross-source structure/path checks pass.',
      neural_reference='Published Devi2026 result is a literature feasibility reference. Reproduction on identical data/labels/grouped splits is required for a project comparison; no neural model implemented here.',
      promotion='A threefold win with a LOGO failure is not a generalizable success. No automatic promotion or replacement of CP19. New independent frameworks required for confirmation.',
      dataset_sha256=sha(HERE/'Checkpoint20A_XGB_Endpoint_Features_71.csv'),registry_sha256=sha(HERE/'Checkpoint20A_XGB_Feature_Registry.csv'),source_roster_sha256=sha(HERE/'Checkpoint20A_XGB_Source_Audit_619.csv'),
      max_recipe_count=10,no_Cartesian_grid=True,random_seed=404,new_training_authorized_in_this_workstream=False)
    path.write_text(json.dumps(protocol,indent=2)+'\n')
    old=pd.read_csv(ROOT/'results/ml/checkpoint19_model_comparison.csv');old=old[(old.population=='B')&(old.aggregation_level=='overall')]
    planned=[]
    for row in old[old.model_id.isin(['M0','Ridge_M2','M9','XGB_nested_selection'])].itertuples():
        planned.append(dict(model_id='CP19_historical_'+row.model_id,task='Cathode',validation=row.validation_protocol,status='existing_saved_result_recomputed',feature_block='historical CP19 configuration; see model ID',mae_eV=row.mae_eV,group_balanced_mae_eV=row.group_balanced_mae_eV,rmse_eV=row.rmse_eV,r2=row.r2,new_model_fits=0))
    for task in ['Cathode','General','LiNa']:
        for model,recipe in recipes.items():
            planned.append(dict(model_id=model,task=task,validation='nested_threefold_and_LOGO',status='incompatible_nonLiNa_contract' if task=='General' and recipe['frozen_CP19'] else 'planned_not_trained',feature_block=recipe['feature_block'],mae_eV=None,group_balanced_mae_eV=None,rmse_eV=None,r2=None,new_model_fits=0))
        for model in ['Median','Ridge','GP']:
            planned.append(dict(model_id=model,task=task,validation='nested_threefold_and_LOGO',status='planned_not_trained',feature_block='CP19_12 (General uses separate ion identity)',mae_eV=None,group_balanced_mae_eV=None,rmse_eV=None,r2=None,new_model_fits=0))
    pd.DataFrame(planned).to_csv(HERE/'Checkpoint20A_XGB_Algorithm_Comparison.csv',index=False)
    rows=[dict(feature_block=name,features=';'.join(cols),feature_count=len(cols),hypothesis='Isolate this physical block relative to the same fixed depth2 equal-group recipe.',status='planned_not_trained',mae_eV=None,group_balanced_mae_eV=None,outer_scores_used_for_selection=False) for name,cols in blocks.items()]
    pd.DataFrame(rows).to_csv(HERE/'Checkpoint20A_XGB_Feature_Block_Ablation.csv',index=False)
    print('Froze ten recipes and nine block ablations; new comparison scores remain missing.')

if __name__=='__main__':main()
