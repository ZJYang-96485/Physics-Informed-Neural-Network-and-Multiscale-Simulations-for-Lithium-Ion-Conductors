"""Record EDA and verify the physical-feature gate before any CP19 fitting."""
import json,sys
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint19_preflight import verify,sha


def main():
    verify();d=pd.read_csv(R/'checkpoint19_modeling_dataset.csv')
    manifest=pd.read_csv(R/'checkpoint16_population_fold_manifest.csv')
    decision=json.loads((R/'checkpoint19_feature_definition_decisions.json').read_text())
    invariance=json.loads((R/'checkpoint19_feature_invariance_summary.json').read_text())
    literature=json.loads((R/'checkpoint19_literature_summary.json').read_text())
    registry=pd.read_csv(R/'checkpoint19_physics_feature_registry.csv')
    if invariance['status']!='passed' or invariance['source_data_sha256']!=sha(R/'checkpoint19_modeling_dataset.csv'):
        raise ValueError('Current model inputs lack completed geometry checks')
    if invariance['source_code_sha256']['geometry']!=sha(ROOT/'src/models/checkpoint19_geometry.py'):
        raise ValueError('Geometry implementation changed after verification')
    if literature['pending'] or literature['verified_records']!=literature['selected_records']:
        raise ValueError('Selected bibliography metadata not verified')
    expected={'A':(71,11),'B':(61,10),'B_sensitivity':(59,9)}
    group_rows=[];association_rows=[];collision_rows=[]
    for pop,(n,g) in expected.items():
        ids=set(manifest.loc[manifest.population==pop,'canonical_path_id'])
        x=d[d.canonical_path_id.isin(ids)].copy()
        if (len(x),x.connected_group.nunique())!=(n,g):raise ValueError('Population changed')
        for key,part in x.groupby('connected_group'):
            y=part.migration_barrier_eV
            group_rows.append(dict(population=pop,connected_group=key,paths=len(part),
                Li_paths=int((part.mobile_ion=='Li').sum()),Na_paths=int((part.mobile_ion=='Na').sum()),
                mean_eV=y.mean(),median_eV=y.median(),std_eV=y.std(ddof=1),minimum_eV=y.min(),maximum_eV=y.max(),
                original_threefold=','.join(map(str,sorted(part.cp4_threefold_fold.unique()))),
                path_fraction=len(part)/n))
        for name in list(dict.fromkeys(decision['feature_sets']['M8']+decision['feature_sets']['M9'])):
            vals=x[name];y=x.migration_barrier_eV
            centered=vals-vals.groupby(x.connected_group).transform('mean')
            centered_y=y-y.groupby(x.connected_group).transform('mean')
            pooled=float(spearmanr(vals,y).statistic) if vals.nunique()>1 else np.nan
            within=float(spearmanr(centered,centered_y).statistic) if centered.std()>1e-12 else np.nan
            association_rows.append(dict(population=pop,feature_name=name,n_records=n,n_groups=g,
                mean=vals.mean(),std=vals.std(ddof=1),minimum=vals.min(),maximum=vals.max(),
                pooled_Spearman_rho=pooled,group_centered_Spearman_rho=within,
                used_for_feature_selection=False,p_values_reported=False,
                interpretation='Exploratory association; dependence and confounding prevent a causal or IID inference'))
        for model in ['M2','M8','M9']:
            features=decision['feature_sets'][model]
            for _,part in x.groupby([x[f].round(8) for f in features],dropna=False):
                if len(part)>1 and part.migration_barrier_eV.max()-part.migration_barrier_eV.min()>1e-8:
                    collision_rows.append(dict(population=pop,model_id=model,paths=';'.join(part.source_record_id),
                        n_paths=len(part),minimum_target_eV=part.migration_barrier_eV.min(),maximum_target_eV=part.migration_barrier_eV.max(),
                        feature_comparison='rounded8decimals; diagnostic, no records removed'))
    pd.DataFrame(group_rows).to_csv(R/'checkpoint19_eda_group_summary.csv',index=False)
    pd.DataFrame(association_rows).to_csv(R/'checkpoint19_eda_feature_associations.csv',index=False)
    pd.DataFrame(collision_rows).to_csv(R/'checkpoint19_descriptor_collision_audit.csv',index=False)
    allowed=registry.set_index('feature_name').eligible_for_new_model_selection
    for name in ['M2','M8','M9']:
        features=decision['feature_sets'][name]
        if not allowed.loc[features].all() or not np.isfinite(d[features].to_numpy(float)).all():
            raise ValueError('Feature-eligibility or completeness failure')
    inputs=['checkpoint19_preregistered_protocol.json','checkpoint19_feature_definition_decisions.json',
        'checkpoint19_modeling_dataset.csv','checkpoint19_physics_feature_registry.csv',
        'checkpoint19_feature_invariance_summary.json','checkpoint19_literature_summary.json']
    gate=dict(status='ready_for_exploratory_DFT_barrier_discovery',checked_UTC=datetime.now(timezone.utc).isoformat(),
        input_sha256={name:sha(R/name) for name in inputs},
        geometry_code_sha256=sha(ROOT/'src/models/checkpoint19_geometry.py'),
        source_geometry_issues_retained_and_not_used_as_predictors=True,
        new_predictors_initial_only=True,all71_paths_preserved=True,original_targets_groups_folds_preserved=True,
        primary_population='B:61paths/10groups',no_actual_model_fits_yet=True,
        previous_mobility_gate='CP18 no-mobility-label status is preserved and is a different target. CP19 training is explicitly authorized for individual DFT barriers.')
    (R/'checkpoint19_feature_gate.json').write_text(json.dumps(gate,indent=2)+'\n')
    verify();print('Day1 physical-feature gate passed; original populations/targets/folds preserved; no model fits yet.')


if __name__=='__main__':main()
