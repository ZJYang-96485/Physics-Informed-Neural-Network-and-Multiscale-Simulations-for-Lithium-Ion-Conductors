"""Descriptive independence/target coverage;no new model or split selection."""
from pathlib import Path
import sys,json
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import verify,log

def main():
    verify();split=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');groups=[];folds=[]
    for population,file in [('A_cathode61','Cathode_Physics_Features_v1.csv'),('LiTraj1681','LiTraj_Physics_Features_v1.csv')]:
        data=pd.read_csv(OUT/'Data'/file).set_index('source_record_id',drop=False);data['structure_equivalence_group']=data.structure_group
        if population=='LiTraj1681':data['composition_group']=data.material_id.map(pd.read_csv(OUT/'Data/LiTraj_Structure_Manifest.csv').set_index('material_id').composition_group)
        for field in split[split.task_population==population].group_field.unique():
            for g,d in data.groupby(field):groups.append(dict(population=population,group_field=field,group=str(g),n_paths=len(d),path_fraction=len(d)/len(data),target_mean_eV=float(d.target_eV.mean()),target_median_eV=float(d.target_eV.median()),target_std_eV=float(d.target_eV.std()) if len(d)>1 else np.nan,target_min_eV=float(d.target_eV.min()),target_max_eV=float(d.target_eV.max()),Li_paths=int(sum(d.mobile_ion=='Li')) if 'mobile_ion' in d else len(d),Na_paths=int(sum(d.mobile_ion=='Na')) if 'mobile_ion' in d else 0))
        for s in split[split.task_population==population].itertuples():
            for role,ids in [('train',s.train_ids.split(';')),('test',s.test_ids.split(';'))]:
                d=data.loc[ids];folds.append(dict(population=population,validation=s.validation,split_id=s.split_id,role=role,n_paths=len(d),n_groups=d[s.group_field].nunique(),target_mean_eV=float(d.target_eV.mean()),target_median_eV=float(d.target_eV.median()),target_std_eV=float(d.target_eV.std()) if len(d)>1 else np.nan,target_min_eV=float(d.target_eV.min()),target_max_eV=float(d.target_eV.max())))
    pd.DataFrame(groups).to_csv(OUT/'Data/Group_Population_Distribution_v1.csv',index=False);pd.DataFrame(folds).to_csv(OUT/'Data/Train_Heldout_Target_Distribution_v1.csv',index=False);log('group_population_coverage_audited',group_rows=len(groups),fold_partition_rows=len(folds));print('Group distributions',len(groups),'rows;fold target partitions',len(folds))
if __name__=='__main__':main()
