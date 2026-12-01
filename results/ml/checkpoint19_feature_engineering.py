"""Day-1, target-blind descriptor construction for the frozen 71 DFT paths.

No estimators are constructed or fitted. Existing CP16 values/populations/folds
are reused. Initial-site-only new predictors avoid assuming correspondence of
strained endpoint cells or of ambiguous minimum-image hop directions.
"""
from __future__ import annotations
import itertools,json,os,sys
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/tmp/checkpoint17_mpl')
import numpy as np
import pandas as pd
from pymatgen.core import Element,Structure

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path[:0]=[str(ROOT),str(R)]
from checkpoint19_preflight import verify,sha,UPSTREAM
from checkpoint16_physics_informed_xgboost_ablation import load_and_consolidate,define_feature_sets
from src.models.checkpoint19_geometry import site_descriptors,shortest_image_audit,as_structure,REPRESENTATION
from src.transport.checkpoint18_descriptors import configuration_descriptors,ANION_PROXY

NEW_FEATURES=['cp19_initial_radial_distortion','cp19_initial_anion_q4','cp19_initial_point_voronoi_A3']
COMPACT=['feat_mobile_ion_Na','robust_hop_length_A','feat_mobile_ion_density_1e22_cm3',
         'feat_volume_per_atom_A3','cp19_host_Z_mean','cp19_host_Z_std',
         'feat_host_fraction_O','feat_host_fraction_F','feat_host_fraction_P',*NEW_FEATURES]


def main():
    baseline=verify()
    data,taxonomy,old_registry,populations,families,masks=load_and_consolidate()
    original_features=define_feature_sets(old_registry,data)
    upstream={int(row['jid']):row for row in json.loads(UPSTREAM.read_text())}
    movers=pd.read_csv(R/'xgboost_source_structure_recovery_audit.csv').set_index('source_record_id')
    cp18=pd.read_csv(R/'checkpoint18_mobility_feature_registry.csv')
    cp18_rows=[];derived=[];audits=[];cache={}
    for row in data.itertuples():
        source=upstream[int(row.upstream_jid)]
        mover=int(movers.loc[row.source_record_id,'mobile_ion_mover_index_zero_based'])
        initial=as_structure(source['structure_ini']);final=as_structure(source['structure_fin'])
        if initial[mover].specie.symbol!=row.mobile_ion or final[mover].specie.symbol!=row.mobile_ion:
            raise ValueError('Mover species mismatch: '+row.source_record_id)
        signature=json.dumps(source['structure_ini'],sort_keys=True,separators=(',',':'))
        key=(signature,mover)
        if key not in cache:
            cache[key]=site_descriptors(initial,mover)
        values,certificate=cache[key]
        geometry=shortest_image_audit(initial,final,mover)
        host=[site.specie for site in initial if site.specie.symbol!=row.mobile_ion]
        z=np.array([element.Z for element in host],float)
        values={**values,'cp19_host_Z_mean':float(z.mean()),'cp19_host_Z_std':float(z.std())}
        derived.append(dict(canonical_path_id=row.canonical_path_id,**values))
        audit=dict(canonical_path_id=row.canonical_path_id,source_record_id=row.source_record_id,
                   connected_group=row.connected_group,mobile_ion=row.mobile_ion,mover_index=mover,
                   initial_structure_sha256=__import__('hashlib').sha256(signature.encode()).hexdigest(),
                   initial_atoms=len(initial),initial_cell_volume_A3=initial.volume,
                   initial_volume_per_atom_A3=initial.volume/len(initial),
                   source_target_and_frozen_target_agree=bool(abs(float(source['target'])-row.migration_barrier_eV)<1e-12),
                   complete_anion_shell_neighbors=certificate['selected_neighbors'],
                   shell_has_more_than_six_neighbors=certificate['selected_neighbors']>6,
                   periodic_shell_certified=certificate['certified_complete'],
                   point_voronoi_certified=certificate['Voronoi']['certified_complete'],**geometry)
        audits.append(audit)
        # Explicitly recompute the existing CP18 method on this distinct cohort.
        # This transfers definitions, never LiTraj labels or material identities.
        config,_=configuration_descriptors(initial,mobile=row.mobile_ion,include_voronoi=False)
        config['f_Li_point_Voronoi_volume_mean_A3']=certificate['point_voronoi_mobile_mean_A3']
        config['f_Li_point_Voronoi_volume_std_A3']=certificate['point_voronoi_mobile_std_A3']
        config['f_host_anion_proxy_fraction']=sum(site.symbol in ANION_PROXY for site in host)/len(host)
        config['f_host_transition_metal_fraction']=sum(site.is_transition_metal for site in host)/len(host)
        config['f_host_polyanion_center_fraction']=sum(site.symbol in {'B','P','Si','S'} for site in host)/len(host)
        tm=[site.Z for site in host if site.is_transition_metal]
        config['f_TM_atomic_number_mean']=float(np.mean(tm)) if tm else np.nan
        for feature in cp18.feature_name:
            if feature.startswith('f_host_fraction_'):
                symbol=feature.removeprefix('f_host_fraction_')
                config.setdefault(feature,sum(site.symbol==symbol for site in host)/len(host))
            cp18_rows.append(dict(canonical_path_id=row.canonical_path_id,feature_name=feature,
                value=config.get(feature,np.nan),available=bool(np.isfinite(config.get(feature,np.nan))),
                source='Devi exact initial endpoint; definition recomputed, no LiTraj record/label transfer'))
    derived=pd.DataFrame(derived);audit=pd.DataFrame(audits)
    if not audit.source_target_and_frozen_target_agree.all():
        raise ValueError('Frozen target differs from exact upstream source')
    if not np.isfinite(derived.drop(columns='canonical_path_id').to_numpy(float)).all():
        raise ValueError('New initial-site/compact features are incomplete')
    modeled=data.merge(derived,on='canonical_path_id',validate='one_to_one')
    if not np.allclose(modeled.robust_hop_length_A,audit.shortest_distance_initial_cell_A,atol=1e-8,rtol=1e-8):
        raise ValueError('Independent shortest-distance calculation disagrees with frozen CP15 robust hop')
    for name in original_features:
        for feature in original_features[name]:
            if not np.array_equal(modeled[feature],data[feature]):
                raise ValueError('Historical feature changed')
    feature_sets={**original_features,'M8':original_features['M2']+NEW_FEATURES,'M9':COMPACT}
    definitions={
        NEW_FEATURES[0]:('dimensionless','mean_i |r_i-r_mean| / r_mean over the complete tied sixth-anion shell','H1_Baur_radial_distortion'),
        NEW_FEATURES[1]:('dimensionless','Q4 = sqrt(mean_ij P4(u_i dot u_j)); include diagonal pairs and every sixth-distance tie','H2_rotational_invariant_Q4'),
        NEW_FEATURES[2]:('angstrom^3','Volume of the migrating atom periodic point Voronoi cell; certified partition in the initial structure','H3_point_site_volume'),
        'cp19_host_Z_mean':('dimensionless','Atomic-count-weighted mean atomic number of nonmobile host atoms','H4_compact_chemistry'),
        'cp19_host_Z_std':('dimensionless','Population standard deviation of nonmobile host atomic numbers','H4_compact_chemistry')}
    registry=[]
    for row in taxonomy.fillna('').itertuples():
        name=row.descriptor
        available=name in modeled and pd.to_numeric(modeled[name],errors='coerce').notna().all()
        forbidden=bool(row.metadata_not_model_input or row.post_target_mechanistic_descriptor)
        selected=[k for k,v in feature_sets.items() if name in v]
        registry.append(dict(feature_name=name,units=row.checkpoint16_units,
            definition=row.checkpoint15_physical_definition,physical_hypothesis='inherited_CP16',
            source='frozen CP16/15 canonical or exact endpoint descriptor',
            availability_A=int(available)*71,availability_B=int(available)*61,
            classification='target_dependent_or_metadata' if forbidden else 'existing_calculated' if available else 'proposed_unavailable',
            eligible_predictor=bool(selected and not forbidden),feature_sets=';'.join(selected),
            supporting_reference='Devi2025;Jalem2012;Jalem2015',
            redundancy_note='Descriptive audit only; no full-data target/correlation feature selection',
            leakage_risk='prohibited' if forbidden else 'pre-NEB endpoints and enumerated geometric path required; no TS input'))
    for name,(units,definition,hypothesis) in definitions.items():
        registry.append(dict(feature_name=name,units=units,definition=definition,physical_hypothesis=hypothesis,
            source='exact initial structure and source mover; no target read by descriptor function',
            availability_A=71,availability_B=61,classification='new_calculated_initial_only',
            eligible_predictor=True,feature_sets=';'.join(k for k,v in feature_sets.items() if name in v),
            supporting_reference={'H1_Baur_radial_distortion':'Baur1974;Jalem2012',
                'H2_rotational_invariant_Q4':'Steinhardt1983;Jalem2015',
                'H3_point_site_volume':'Ward2017;Jalem2015','H4_compact_chemistry':'Ward2017'}[hypothesis],
            redundancy_note='Q4 adds a fourth-order angular invariant; point volume is not ionic free volume; compact chemistry loses element-specific identity',
            leakage_risk='pre-target; initial stable-site geometry only'))
    registry=pd.DataFrame(registry)
    selection_features=set(feature_sets['M2'])|set(feature_sets['M8'])|set(feature_sets['M9'])
    registry['eligible_for_new_model_selection']=registry.feature_name.isin(selection_features)&registry.eligible_predictor
    if not registry.feature_name.is_unique:raise ValueError('Duplicate feature registry key')
    availability=[]
    for name in registry.feature_name:
        for population,mask in masks.items():
            valid=pd.to_numeric(modeled.loc[mask,name],errors='coerce').notna() if name in modeled else pd.Series(False,index=modeled.loc[mask].index)
            availability.append(dict(feature_name=name,population=population,records=int(mask.sum()),
                available=int(valid.sum()),available_percent=100*float(valid.mean())))
    candidates=list(dict.fromkeys(f for values in feature_sets.values() for f in values))
    corr=modeled.loc[masks['B'],candidates].corr(method='spearman')
    redundancy=[]
    for a,b in itertools.combinations(candidates,2):
        value=corr.loc[a,b]
        redundancy.append(dict(feature_1=a,feature_2=b,Spearman_rho=value,
            absolute_rho=abs(value) if pd.notna(value) else np.nan,
            high_redundancy_flag=bool(pd.notna(value) and abs(value)>=.95),population='B',
            used_for_feature_selection=False,interpretation='Descriptive; M9 filtering is refitted inside each training split'))
    cp18_values=pd.DataFrame(cp18_rows)
    review=[]
    for row in cp18.itertuples():
        part=cp18_values[cp18_values.feature_name==row.feature_name]
        count=int(part.available.sum())
        status='existing_calculated_full_71' if count==71 else 'existing_calculated_subset' if count else 'proposed_unavailable_for_71'
        if row.leakage_class=='representation_dependent_audit_only':status='redundant_or_superseded'
        elif not row.primary_proposed and count:status='diagnostic_only'
        if row.target_NEB_path_or_transition_state_required or row.target_KMC_required:status='target_dependent'
        review.append(dict(feature_name=row.feature_name,CP18_calculated_rows=row.valid_candidate_records,
            CP19_available_71=count,CP19_availability_percent=100*count/71,classification=status,
            used_in_CP19_predictive_feature_sets=False,
            note='CP18 global mobile-ion statistics are distinct from mover-local CP19 features. Unknown vacancy/site occupancy, operating temperature and complete-network variables remain missing.'))
    hypotheses=pd.DataFrame([
        dict(hypothesis='H1_Baur_radial_distortion',physical_rationale='Stable-site bond-distance asymmetry describes cage distortion that may alter local migration energetics.',candidate_feature=NEW_FEATURES[0],units='dimensionless',support='Baur1974;Jalem2012',test='M8 vs M2 under identical grouped validation',causal_claim=False),
        dict(hypothesis='H2_rotational_invariant_Q4',physical_rationale='Fourth-order bond-orientational symmetry distinguishes local cages with similar radial averages.',candidate_feature=NEW_FEATURES[1],units='dimensionless',support='Steinhardt1983;Jalem2015',test='M8 vs M2; addition theorem and representation invariance',causal_claim=False),
        dict(hypothesis='H3_point_site_volume',physical_rationale='A point-site partition records neighboring-atom geometry; its relationship to a barrier is a hypothesis, not free-space theory.',candidate_feature=NEW_FEATURES[2],units='angstrom^3',support='Ward2017;Jalem2015',test='M8 vs M2; periodic partition and representation invariance',causal_claim=False),
        dict(hypothesis='H4_compact_chemistry',physical_rationale='Compact chemical statistics may reduce variance at the cost of losing element-specific distinctions.',candidate_feature='cp19_host_Z_mean;cp19_host_Z_std',units='dimensionless',support='Ward2017',test='M9 training-fold-only redundancy filtering',causal_claim=False),
        dict(hypothesis='H5_path_direction_integrity',physical_rationale='Equal shortest images and inconsistent endpoint cells make an assumed physical hop direction unsafe without additional provenance.',candidate_feature='proposed normalized clearance and cage-alignment additions excluded',units='not applicable',support='Henkelman2000;Devi2025',test='Target-blind source geometry audit; preserve historical CP15/16 path proxies',causal_claim=False)])
    outputs={'checkpoint19_modeling_dataset.csv':modeled,'checkpoint19_source_geometry_audit.csv':audit,
        'checkpoint19_physics_feature_hypotheses.csv':hypotheses,'checkpoint19_physics_feature_registry.csv':registry,
        'checkpoint19_feature_availability.csv':pd.DataFrame(availability),
        'checkpoint19_feature_redundancy_audit.csv':pd.DataFrame(redundancy),
        'checkpoint19_cp18_registry_crosswalk.csv':pd.DataFrame(review),
        'checkpoint19_cp18_recomputed_feature_audit.csv':cp18_values}
    for name,frame in outputs.items():frame.to_csv(R/name,index=False)
    decision=dict(status='numerical_features_prepared_validation_and_literature_pending',
        representation_version=REPRESENTATION,feature_sets=feature_sets,new_initial_site_features=NEW_FEATURES,
        shortest_image_tie_paths=audit.loc[~audit.unique_shortest_image,'source_record_id'].tolist(),
        different_endpoint_cell_paths=audit.loc[~audit.same_endpoint_cell,'source_record_id'].tolist(),
        maximum_endpoint_volume_relative_difference=float(audit.endpoint_volume_relative_change.abs().max()),
        primary_design_decision='M8 uses only three initial-site new descriptors. Proposed endpoint-change/direction/clearance additions are not admitted as new predictors; source provenance does not establish one common cell and unique physical image for all paths.',
        compact_hop_decision='M9 uses the existing certified robust_hop_length_A instead of the historical component-rounding estimate. This target-blind geometry choice is fixed before fitting; all original columns and M0–M7 results are preserved. The two triclinic records remain in all applicable populations and receive a separate sensitivity analysis.',
        timing='Chosen from target-blind source-geometry and mathematical considerations before any CP19 model fitting',
        original_features_targets_groups_folds_preserved=True,upstream_sha256=sha(UPSTREAM),
        initial_structure_count=len(cache),output_sha256={name:sha(R/name) for name in outputs},
        source_code_sha256={'geometry':sha(ROOT/'src/models/checkpoint19_geometry.py'),'script':sha(Path(__file__))},
        frozen_inputs_sha256=sha(R/'checkpoint19_frozen_inputs.json'),model_fit_calls=0)
    (R/'checkpoint19_feature_definition_decisions.json').write_text(json.dumps(decision,indent=2,allow_nan=False)+'\n')
    verify()
    print('Prepared 71 rows; M8 adds three initial-site descriptors; source-image ties:',len(decision['shortest_image_tie_paths']),'; endpoint-cell differences:',len(decision['different_endpoint_cell_paths']),'; model fits:0')


if __name__=='__main__':main()
