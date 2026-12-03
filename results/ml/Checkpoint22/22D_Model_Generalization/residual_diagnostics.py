"""Training-discrepancy and held-out-tail diagnostics;no fits or new features."""
import sys
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from preflight import OUT,CP21

def main():
    d=pd.read_csv(CP21/'Data/LiTraj_Physics_Features_v1.csv');a=pd.read_csv(OUT/'validation_assignments.csv');assert list(d.source_record_id)==list(a.source_record_id);rows=[]
    for fold in range(5):
        train=d[a.outer_fold!=fold];test=d[a.outer_fold==fold];delta=train.target_eV-train.BVSE_input_eV
        rows.append(dict(outer_fold=fold,train_paths=len(train),DFT_SD_eV=float(train.target_eV.std(ddof=1)),BVSE_SD_eV=float(train.BVSE_input_eV.std(ddof=1)),residual_mean_eV=float(delta.mean()),residual_SD_eV=float(delta.std(ddof=1)),DFT_BVSE_Pearson_r=float(train.target_eV.corr(train.BVSE_input_eV)),residual_BVSE_Pearson_r=float(delta.corr(train.BVSE_input_eV)),training_BVSE_max_eV=float(train.BVSE_input_eV.max()),heldout_paths_above_training_BVSE_max=int((test.BVSE_input_eV>train.BVSE_input_eV.max()).sum()),interpretation='training-only discrepancy statistics;held-out tail count is retrospective diagnostic,not selection'))
    pd.DataFrame(rows).to_csv(OUT/'BVSE_residual_training_diagnostics.csv',index=False)
    p=pd.read_csv(OUT/'cross_validated_predictions.csv.gz');p=p[(p.task=='C')&p.model_id.isin(['Raw_BVSE','Linear_BVSE','XGB_sym_depth3','Residual_XGB_depth3','XGB_sym_pseudo','Residual_XGB_pseudo','RF','Residual_RF','GP'])].copy();lookup=d.set_index('source_record_id').BVSE_input_eV;p['paired_BVSE_eV']=p.source_record_id.map(lookup);p['BVSE_input_bin']=pd.cut(p.paired_BVSE_eV,[-np.inf,.5,1.,2.,np.inf],labels=['BVSE<=0.5','0.5<BVSE<=1','1<BVSE<=2','BVSE>2'])
    diagnostics=[]
    for (model,seed,band),g in p.groupby(['model_id','seed','BVSE_input_bin'],observed=True):
        grouped=g.groupby('evaluation_group').absolute_error_eV.mean()
        diagnostics.append(dict(model_id=model,seed=int(seed),BVSE_input_bin=str(band),n_paths=len(g),n_groups=g.evaluation_group.nunique(),pooled_MAE_eV=float(g.absolute_error_eV.mean()),group_MAE_eV=float(grouped.mean()),mean_bias_eV=float(g.mean_error_eV.mean()),split_role='held-out diagnostic only;bins use independent BVSE,not target'))
    pd.DataFrame(diagnostics).to_csv(OUT/'BVSE_heldout_error_by_input_range.csv',index=False)
    print('Saved training-discrepancy and held-out independent-input-tail diagnostics;zero fits')
if __name__=='__main__':main()
