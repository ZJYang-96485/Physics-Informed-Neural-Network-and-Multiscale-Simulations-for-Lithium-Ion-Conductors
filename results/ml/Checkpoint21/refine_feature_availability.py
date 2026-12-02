"""Clarify initial-configuration versus endpoint versus low-fidelity inputs."""
from pathlib import Path
import sys,json
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path.insert(0,str(OUT))
from preflight import verify,log
def main():
    verify();data=OUT/'Data';registry=pd.read_csv(data/'Feature_Registry_v2.csv');old=pd.read_csv(ROOT/'results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Feature_Registry.csv').set_index('feature_name');rows=[]
    for r in registry.to_dict('records'):
        name=r['feature_name'];inherited=name in old.index
        if inherited:
            original=old.loc[name];r.update(inherited_exact_definition=original['definition'],inherited_units=original['units'],inherited_required_structure=original['required_structure'],inherited_relaxation_requirement=original['independent_endpoint_relaxation_required'])
        midpoint=('midpoint' in name or name.startswith(('voro_min','voro_max','voro_mean','voro_mid','voro_relative','segment')));both=(midpoint or name.startswith(('delta_','x20_delta_','voro_final_')) or name in ['edge_length_A','MIC_length_A','robust_hop_length_A'] or 'direction' in name)
        initial=(name.startswith(('e21_initial_','cp19_initial_','x20_initial_')));final=name.startswith(('e21_final_','x20_final_'))
        r.update(required_input_stage='known initial/final independent configurations and explicit periodic image' if both else 'independent final stable-site/defect configuration and identified mover' if final else 'independent initial stable-site/defect configuration and identified mover' if initial else 'composition/volume of specified candidate configuration plus mobile identity',migration_endpoints_required=bool(both or final),equilibrium_crystal_alone_sufficient=False if (initial or final or both) else 'only if its composition/volume is the specified candidate configuration',new_structure_relaxation_performed=False,relaxation_requirement='mathematically computable on supplied coordinates;prediction applicability requires independently prepared configuration comparable to source;not a target-NEB relaxation',UMA_calculation_required=False,target_DFT_NEB_required=False,new_candidate_before_NEB_available=True,calculation_source='inherited source registry for old features;XGBoost/edge_features.py for e21/voro/segment;periodic image certificates retained')
        rows.append(r)
    rows.append(dict(feature_name='BVSE_input_eV',blocks='BVSE_Low_Fidelity;C_recipes',formula_v2='max(paired independent preconditioner image energies)-min(image energies)',units_v2='eV',required_input_stage='independently computed and source-corresponding low-fidelity pathway',migration_endpoints_required=True,equilibrium_crystal_alone_sufficient=False,new_structure_relaxation_performed=False,relaxation_requirement='requires independent BVSE path calculation;not just equilibrium coordinates',UMA_calculation_required=False,target_DFT_NEB_required=False,new_candidate_before_NEB_available=True,leakage_class='independent_low_fidelity_calculation',LiTraj_valid_pct=100.,cathode_valid_pct=0.,source_assumptions='must not substitute unmatched122k em',physical_interpretation='computed lower-fidelity energy-profile range,not experimental conductivity'))
    result=pd.DataFrame(rows);result.to_csv(data/'Feature_Registry_v3.csv',index=False);result[['feature_name','required_input_stage','migration_endpoints_required','equilibrium_crystal_alone_sufficient','relaxation_requirement','UMA_calculation_required','target_DFT_NEB_required','new_candidate_before_NEB_available','leakage_class']].to_csv(data/'Feature_Leakage_Registry_v3.csv',index=False)
    coverage=[]
    for population,file in [('cathode61','Cathode_Physics_Features_v1.csv'),('LiTraj1681','LiTraj_Physics_Features_v1.csv')]:
        d=pd.read_csv(data/file)
        for name in result.feature_name:
            valid=np.isfinite(d[name]) if name in d else np.zeros(len(d),bool);coverage.append(dict(population=population,feature_name=name,n_records=len(d),valid=int(sum(valid)),missing=int(len(d)-sum(valid)),coverage_pct=float(100*np.mean(valid))))
    pd.DataFrame(coverage).to_csv(data/'Feature_Coverage_v3.csv',index=False);log('feature_input_stage_registry_refined',features=len(result),no_training_feature_values_changed=True);print('Registry v3:',len(result),'features,including verified low-fidelity scalar')
if __name__=='__main__':main()
