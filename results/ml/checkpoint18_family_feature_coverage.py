"""Descriptive coverage across proposed source families, no target analysis.

The population is all867 LiTraj source parents, not a verified cathode dataset.
Grouping uses parent metadata for leakage prevention only; numerical predictors
come from the archived DFT endpoint cohort. No missing target is inferred.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(R));from checkpoint18_preflight import verify


def main():
    verify();features=pd.read_csv(R/'checkpoint18_dft_structure_candidate_features.csv')
    families=pd.read_csv(R/'checkpoint18_structural_family_proposal.csv')
    registry=pd.read_csv(R/'checkpoint18_mobility_feature_registry.csv')
    if not features.material_id.is_unique or not families.material_id.is_unique:raise AssertionError('One candidate configuration/family assignment per parent ID required')
    joined=features.merge(families[['material_id','structural_family_proposal','family_crosses_official_splits']],on='material_id',how='left',validate='one_to_one')
    if joined.structural_family_proposal.isna().any():raise AssertionError('Unassigned source parent')
    rows=[];distributions=[]
    key_features=['f_volume_per_atom_A3','f_mass_density_g_cm3','f_mobile_number_density_cm3',
        'f_nearest_anion_distance_mean_A','f_anion_CN_3A_mean','f_four_nearest_anion_radial_CV_mean',
        'f_Li_point_Voronoi_volume_mean_A3','f_vacancy_fraction','f_host_transition_metal_fraction']
    for family,group in joined.groupby('structural_family_proposal'):
        for block,subset in registry[registry.block!='operating_conditions'].groupby('block'):
            names=subset[subset.primary_proposed].feature_name.tolist()
            if block=='network_topology':names=subset.feature_name.tolist()
            values=group.reindex(columns=names).apply(pd.to_numeric,errors='coerce').replace([np.inf,-np.inf],np.nan)
            valid=values.notna()
            rows.append(dict(structural_family_proposal=family,source_parent_configurations=len(group),feature_block=block,
                declared_predictor_columns=len(names),available_cells=int(valid.to_numpy().sum()),possible_cells=len(group)*len(names),
                available_fraction=float(valid.to_numpy().mean()) if len(names) else np.nan,
                all_declared_features_available_configurations=int(valid.all(axis=1).sum()) if len(names) else 0,
                structurally_constant_available_columns=int((values.nunique(dropna=True)==1).sum()),
                family_crosses_official_splits=bool(group.family_crosses_official_splits.any()),
                eligible_mobility_labels=0,cohort='all-source geometry candidate pool; NOT verified cathode or mobility training population'))
        for name in key_features:
            values=pd.to_numeric(group[name],errors='coerce').replace([np.inf,-np.inf],np.nan).dropna()
            distributions.append(dict(structural_family_proposal=family,feature_name=name,source_parent_configurations=len(group),
                available_configurations=len(values),minimum=float(values.min()) if len(values) else np.nan,
                median=float(values.median()) if len(values) else np.nan,maximum=float(values.max()) if len(values) else np.nan,
                sample_std=float(values.std(ddof=1)) if len(values)>1 else np.nan,
                target_correlation_computed=False,interpretation='within-proposed-family descriptor coverage/spread; no causal or predictive conclusion'))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_family_feature_block_coverage.csv',index=False)
    pd.DataFrame(distributions).to_csv(R/'checkpoint18_family_feature_distributions.csv',index=False)
    sizes=joined.groupby('structural_family_proposal').size()
    summary=dict(source_configurations=len(joined),proposed_families=len(sizes),singleton_families=int((sizes==1).sum()),
        families_with_at_least3_source_parents=int((sizes>=3).sum()),largest_proposed_family=int(sizes.max()),
        valid_mobility_families=0,family_sizes=sizes.value_counts().sort_index().to_dict(),
        predictor_population='all LiTraj source geometries, not an experimentally verified cathode set',
        role_placeholder_warning='H,He,Be in role_prototype_formula are categorical matching placeholders for mobile,anion-proxy,other-framework roles; they are NOT physical elemental descriptors',
        grouping_only=True,actual_model_folds_created=False,model_training=False)
    (R/'checkpoint18_family_feature_coverage_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps({k:v for k,v in summary.items() if k!='family_sizes'},indent=2))


if __name__=='__main__':main()
