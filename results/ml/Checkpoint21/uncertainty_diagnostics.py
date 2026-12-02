"""Descriptive OOF conditional-GP uncertainty checks;no calibration fitting."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import verify,log
def main():
    verify();rows=[]
    for task in ['A','B']:
        d=pd.read_csv(OUT/'XGBoost'/('Task'+task)/'fold_predictions.csv');d=d[d.model_id=='GP']
        for validation,p in d.groupby('validation'):
            error=abs(p.actual_eV-p.prediction_eV);sd=p.GP_conditional_SD_eV;valid=np.isfinite(sd)&(sd>0);error,sd=error[valid],sd[valid];g=p.loc[valid,'evaluation_group']
            for multiplier in [1.,1.96]:
                inside=error<=multiplier*sd;group=pd.DataFrame(dict(g=g,inside=inside)).groupby('g').inside.mean();rows.append(dict(task=task,validation=validation,n_paths=len(error),n_groups=len(group),conditional_SD_multiplier=multiplier,empirical_path_coverage=float(inside.mean()),empirical_group_balanced_coverage=float(group.mean()),mean_full_width_eV=float((2*multiplier*sd).mean()),SD_abs_error_Spearman=float(spearmanr(sd,error).statistic),calibration_fitted=False,interval_is_calibrated=False,interpretation='descriptive source-domain conditional GP intervals;not valid coverage guarantee for new chemistries'))
    pd.DataFrame(rows).to_csv(OUT/'XGBoost/GP_Uncertainty_Diagnostics.csv',index=False);log('conditional_GP_uncertainty_audited',rows=len(rows),no_calibrator_fit=True);print('Conditional GP diagnostics',len(rows),'rows')
if __name__=='__main__':main()
