"""Execute CP20A audits/endpoint engineering; no estimator fitting or tuning."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
import hashlib,json,re,sys,warnings
from datetime import datetime,timezone
import numpy as np
import pandas as pd
import xgboost as xgb
import sklearn
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];R=ROOT/'results/ml'
sys.path[:0]=[str(ROOT),str(HERE)]
from checkpoint20a_preflight import initialize,verify,sha,SOURCE
from checkpoint20a_features import endpoint_features,blocks
from src.models.migration_barrier_predictor import predict_migration_barrier
from src.models.checkpoint19_training import metrics
from src.models.checkpoint19_geometry import as_structure
from src.transport.checkpoint18_geometry import certified_image_search

def write_csv(data,name):
    if not isinstance(data,pd.DataFrame):data=pd.DataFrame(data)
    data.to_csv(HERE/name,index=False)

def normalized_composition(elements,exclude=None):
    counts=Counter(x for x in elements if x!=exclude);n=sum(counts.values())
    return '|'.join(f'{e}:{Fraction(c,n)}' for e,c in sorted(counts.items())) if n else ''

def source_roster(raw,canonical):
    leads=pd.read_csv(ROOT/'data/processed/cathode_migration_barrier_leads.csv').set_index('source_record_id')
    rows=[]
    for item in raw:
        jid=int(item['jid']);sid=f'Devi2025:{jid}';a=as_structure(item['structure_ini']);b=as_structure(item['structure_fin'])
        identity=a.species==b.species;delta=b.frac_coords-a.frac_coords if identity else None
        # Fractional wrapping is used ONLY to detect identical periodic positions.
        # Distances use the separately certified search; no rounding-based MIC.
        moved=np.where(np.max(abs(delta-np.rint(delta)),axis=1)>1e-8)[0] if identity else np.array([],int)
        mover=int(moved[0]) if len(moved)==1 else None
        recovered_mobile=a[mover].specie.symbol if mover is not None else ''
        known=leads.loc[sid,'mobile_ion'] if sid in leads.index else ''
        mobile=recovered_mobile or known
        consistent=not known or known==recovered_mobile
        bib=item['bibtex'];key=re.search(r'@\w+\s*\{\s*([^,]+)',bib)
        title=re.search(r'title\s*=\s*\{(.*?)\}\s*,\s*\n\s*author',bib,re.S|re.I)
        title=re.sub(r'[^a-z0-9]+','',title.group(1).lower()) if title else ''
        paper=title or (key.group(1).lower() if key else '')
        species=item['structure_ini']['elements']
        rows.append(dict(source_record_id=sid,upstream_jid=jid,mobile_ion=mobile,
          existing_LiNa_identity=known,identity_consistent_with_existing=bool(consistent),
          source_paper_key=key.group(1) if key else '',normalized_source_paper=paper,
          host_composition_key=normalized_composition(species,mobile) if mobile else '',
          full_composition_key=normalized_composition(species),
          material_formula=item['formula'],system_name=item['sys_name'],crystal_class=item['crystal_class'],XC=item['XC'],
          mover_index=mover,changed_periodic_positions=len(moved),atom_identity_order_match=identity,
          mover_status='unique source endpoint displacement' if mover is not None and consistent else 'unresolved; not automatically training eligible',
          exact_initial_sha256=hashlib.sha256(json.dumps(item['structure_ini'],sort_keys=True).encode()).hexdigest(),
          exact_final_sha256=hashlib.sha256(json.dumps(item['structure_fin'],sort_keys=True).encode()).hexdigest(),
          migration_barrier_eV=item['target'],
          transfer_eligible=bool(identity and mover is not None and consistent and paper and np.isfinite(item['target']) and item['target']>=0),
          role='confirmed_cathode_B' if sid in set(canonical.loc[canonical.population_B_confirmed_cathode,'source_record_id']) else 'not_verified_as_primary_cathode'))
    roster=pd.DataFrame(rows)
    if not roster.source_record_id.is_unique:raise ValueError('Repeated source IDs')
    # Conservative dependence graph: composition connections are grouping rules,
    # never evidence of phase or path identity, and never a feature/label merge.
    parent={sid:sid for sid in roster.source_record_id}
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:parent[max(a,b)]=min(a,b)
    for key in ['normalized_source_paper','source_paper_key','host_composition_key','full_composition_key','exact_initial_sha256','exact_final_sha256']:
        for value,sub in roster.groupby(key):
            if not value:continue
            ids=list(sub.source_record_id)
            for sid in ids[1:]:union(ids[0],sid)
    for _,sub in canonical.groupby('connected_group'):
        ids=list(sub.source_record_id)
        for sid in ids[1:]:union(ids[0],sid)
    # Cross-endpoint equality can connect an initial image to another final image.
    signatures={}
    for row in roster.itertuples():
        for signature in [row.exact_initial_sha256,row.exact_final_sha256]:
            if signature in signatures:union(signatures[signature],row.source_record_id)
            else:signatures[signature]=row.source_record_id
    components=sorted(set(find(sid) for sid in roster.source_record_id))
    names={g:f'GLOBAL-{i+1:03d}' for i,g in enumerate(components)}
    roster['global_connected_group']=[names[find(sid)] for sid in roster.source_record_id]
    old=canonical.set_index('source_record_id')
    roster['CP19_connected_group']=[old.loc[sid,'connected_group'] if sid in old.index else '' for sid in roster.source_record_id]
    write_csv(roster,'Checkpoint20A_XGB_Source_Audit_619.csv')
    write_csv(roster[['source_record_id','global_connected_group','CP19_connected_group','normalized_source_paper','host_composition_key','transfer_eligible']], 'Checkpoint20A_XGB_Global_Group_Assignments.csv')
    exclusion=[]
    for group,sub in canonical[canonical.population_B_confirmed_cathode].groupby('connected_group'):
        target_ids=set(sub.source_record_id);global_groups=set(roster[roster.source_record_id.isin(target_ids)].global_connected_group)
        for row in roster.itertuples():
            excluded=row.source_record_id in target_ids or row.global_connected_group in global_groups
            exclusion.append(dict(cathode_heldout_group=group,source_record_id=row.source_record_id,
              global_connected_group=row.global_connected_group,exact_heldout_path=row.source_record_id in target_ids,
              exclude_from_broad_training=excluded,eligible_if_not_excluded=row.transfer_eligible and not excluded,
              reason='entire global dependence component' if excluded else 'no audited dependence edge; not proof of independence'))
    write_csv(exclusion,'Checkpoint20A_XGB_Cathode_Exclusion_Manifest.csv')
    return roster

def replay_cp19(data):
    manifest=json.loads((R/'checkpoint19_final_model_run_manifest.json').read_text())
    features=pd.read_csv(R/'checkpoint19_final_feature_manifest.csv')
    b=data[data.population_B_confirmed_cathode]
    booster=xgb.Booster();booster.load_model(R/'checkpoint19_final_xgboost.json')
    assert sha(R/'checkpoint19_final_xgboost.json')==manifest['model_sha256']
    assert booster.feature_names==list(features.feature_name) and len(booster.get_dump())==80
    predictions=booster.predict(xgb.DMatrix(b[list(features.feature_name)]));replayed=[]
    for row,pred in zip(b.itertuples(),predictions):
        payload=dict(features={f:float(getattr(row,f)) for f in features.feature_name},units=dict(zip(features.feature_name,features.units)),
          feature_schema_version='CP19_barrier_input_schema_v1',structural_family=row.connected_group,family_evidence='Observed CP19 training source '+row.source_record_id)
        result=predict_migration_barrier(payload)
        assert result['predicted_migration_barrier_eV']==float(pred)
        replayed.append(dict(source_record_id=row.source_record_id,native_prediction_eV=float(pred),
          interface_prediction_eV=result['predicted_migration_barrier_eV'],scope='serialization/interface replay on observed training records; not validation'))
    write_csv(replayed,'Checkpoint20A_XGB_CP19_Replay_Predictions.csv')
    saved=pd.read_csv(R/'checkpoint19_oof_predictions.csv');folds=[]
    for schema_path in sorted((R/'checkpoint19_models').glob('B_threefold_*.schema.json')):
        schema=json.loads(schema_path.read_text());model_path=Path(str(schema_path).replace('.schema.json','.json'))
        model=xgb.Booster();model.load_model(model_path)
        # Schema field names are the original CP19 contract, not guessed aliases.
        split=schema_path.name.removeprefix('B_threefold_').removesuffix('.schema.json')
        test=saved[(saved.population=='B')&(saved.validation_protocol=='threefold')&(saved.model_id=='XGB_nested_selection')&(saved.split_id==split)]
        assert set(schema['test_ids'])==set(test.canonical_path_id)
        indexed=data.set_index('canonical_path_id').loc[test.canonical_path_id]
        replay=model.predict(xgb.DMatrix(indexed[schema['features']]))
        diff=float(np.max(abs(replay-test.prediction_eV.to_numpy())))
        assert diff<1e-12
        folds.append(dict(split_id=split,n_test=len(test),maximum_prediction_difference_eV=diff,replay_only_no_refitting=True))
    write_csv(folds,'Checkpoint20A_XGB_CP19_Fold_Replay.csv')
    aggregate=pd.read_csv(R/'checkpoint19_model_comparison.csv');checked=0
    for (population,protocol,model),rows in saved.groupby(['population','validation_protocol','model_id']):
        actual=metrics(rows.actual_barrier_eV,rows.prediction_eV,rows.connected_group)
        expected=aggregate[(aggregate.population==population)&(aggregate.validation_protocol==protocol)&(aggregate.model_id==model)&(aggregate.aggregation_level=='overall')].iloc[0]
        for key in ['mae_eV','rmse_eV','r2','group_balanced_mae_eV']:assert np.isclose(actual[key],expected[key],atol=1e-12)
        checked+=1
    return dict(serialization_replayed=61,outer_model_replay_count=len(folds),aggregates_recomputed=checked,model_fit_calls=0,
      exact_training_reproduction='Not rerun: this is a preparation checkpoint. Saved models, predictions, parameters and original nested-selection lineage were independently audited.',
      feature_names=list(features.feature_name),parameters=manifest['selected_configuration']['parameters'])

def feature_tables(data,raw,reuse=False):
    upstream={int(x['jid']):x for x in raw};movers=pd.read_csv(R/'xgboost_source_structure_recovery_audit.csv').set_index('source_record_id')
    rows=[];audits=[]
    for row in ([] if reuse else data.itertuples()):
        item=upstream[row.upstream_jid];mover=int(movers.loc[row.source_record_id,'mobile_ion_mover_index_zero_based'])
        values,audit=endpoint_features(item['structure_ini'],item['structure_fin'],mover)
        rows.append(dict(source_record_id=row.source_record_id,**values));audits.append(dict(source_record_id=row.source_record_id,**audit))
    extended=pd.read_csv(HERE/'Checkpoint20A_XGB_Endpoint_Features_71.csv') if reuse else data.merge(pd.DataFrame(rows),on='source_record_id',validate='one_to_one')
    if reuse:audits=pd.read_csv(HERE/'Checkpoint20A_XGB_Endpoint_Geometry_Audit.csv')
    for new,old in [('x20_initial_radial_distortion','cp19_initial_radial_distortion'),('x20_initial_Q4','cp19_initial_anion_q4'),('x20_initial_voronoi_A3','cp19_initial_point_voronoi_A3')]:
        assert np.allclose(extended[new],extended[old],atol=1e-8)
    if not reuse:
        write_csv(extended,'Checkpoint20A_XGB_Endpoint_Features_71.csv');write_csv(audits,'Checkpoint20A_XGB_Endpoint_Geometry_Audit.csv')
    core=list(pd.read_csv(R/'checkpoint19_final_feature_manifest.csv').feature_name);sets=blocks(core)
    (HERE/'Checkpoint20A_XGB_Feature_Blocks.json').write_text(json.dumps(sets,indent=2)+'\n')
    b=extended[extended.population_B_confirmed_cathode];all_features=core+[name for name in extended if name.startswith('x20_')]
    registry=[];availability=[]
    old=pd.read_csv(R/'checkpoint19_final_feature_manifest.csv').set_index('feature_name')
    for feature in all_features:
        units='angstrom^3' if 'voronoi' in feature else 'angstrom' if feature.endswith('_A') else 'count' if '_cn_' in feature else 'dimensionless'
        initial=feature.startswith('x20_initial') or feature.startswith('x20_host')
        if feature in old.index:
            definition=old.loc[feature,'definition'];units=old.loc[feature,'units'];initial=feature!='robust_hop_length_A'
            meaning={
              'feat_mobile_ion_Na':'Explicit Li=0/Na=1 identity allows ion-specific energetics; it is not a geometric descriptor.',
              'robust_hop_length_A':'Shortest geometric endpoint-separation proxy. Fractional displacement is interpreted in the initial cell when endpoint matrices differ; the actual NEB image/path is not verified.',
              'feat_mobile_ion_density_1e22_cm3':'Nominal mobile-species atom density describes source packing/stoichiometry; it is not experimental vacancy or carrier concentration.',
              'feat_volume_per_atom_A3':'Average source packing volume, not local ionic free volume.',
              'cp19_host_Z_mean':'Count-weighted host atomic number summarizes host elemental chemistry without assigning oxidation states.',
              'cp19_host_Z_std':'Host atomic-number spread summarizes elemental diversity without electronic-state information.',
              'feat_host_fraction_O':'Nonmobile-host oxygen fraction distinguishes anion chemistry without inferring local bonding.',
              'feat_host_fraction_F':'Nonmobile-host fluorine fraction distinguishes anion chemistry without inferring local bonding.',
              'feat_host_fraction_P':'Nonmobile-host phosphorus fraction is a composition proxy for phosphate chemistry, not verified polyanion topology.',
              'cp19_initial_radial_distortion':'Stable-site radial cage asymmetry may influence local migration energetics; a hypothesis, not a causal constraint.',
              'cp19_initial_anion_q4':'Fourth-order rotation-invariant angular arrangement of the initial mover anion shell.',
              'cp19_initial_point_voronoi_A3':'Initial mover periodic geometric site-partition volume; not ionic free volume or a transition-state bottleneck.'}[feature]
        elif '_cn_' in feature:definition='Count of periodic recognized-anion neighbors within 3.00 Å (boundary tolerance 1e-8 Å); delta=final−initial.';meaning='Geometric coordination at a stable endpoint; cutoff is a convention, not bonding evidence.'
        elif 'anion_min' in feature:definition='Certified triclinic minimum distance from identified mover to anion proxy; delta=final−initial.';meaning='Local cage radial clearance at endpoints.'
        elif 'cation_min' in feature:definition='Certified minimum distance to host atoms excluding all mobile-species atoms and anion proxies; delta=final−initial.';meaning='Host-cation proximity proxy without inferred charge state.'
        elif 'radial_distortion' in feature:definition='Mean absolute shell-radius deviation / mean radius; complete sixth-distance tie shell; delta=final−initial.';meaning='Endpoint radial cage asymmetry.'
        elif 'Q4' in feature:definition='sqrt(mean_ij P4(u_i dot u_j)), diagonal pairs included; complete tied shell; delta=final−initial.';meaning='Rotation-invariant angular cage geometry.'
        elif 'voronoi' in feature:definition='Certified periodic point Voronoi volume of mover in each endpoint own lattice; delta=final−initial.';meaning='Geometric partitioned site volume, not ionic free volume.'
        elif 'alignment' in feature:definition='Maximum absolute cosine between unique shortest hop direction and complete initial sixth-anion shell; missing if cell matrices differ or minimum images tie.';meaning='Rotation-invariant geometric directional alignment; actual NEB image is unverified.'
        elif 'clearance' in feature:definition='Exact minimum periodic anion distance to straight segment of unique shortest hop, using singular-value-bounded image enumeration; missing for differing endpoint cells or tied shortest images.';meaning='Straight-line geometric proxy, not transition-state bottleneck.'
        elif 'TM_' in feature:definition='Fraction of nonmobile host atoms classified as transition metals by pymatgen Element.';meaning='Host chemistry proxy; no oxidation state inferred.'
        elif 'polyanion' in feature:definition='Fraction of nonmobile host atoms with symbols B/P/Si/S.';meaning='Elemental proxy, not verification of actual polyanion topology.'
        else:definition='Fraction of nonmobile host atoms belonging to the fixed anion-proxy element set.';meaning='Anion elemental environment proxy, not formal charge assignment.'
        composition_only=feature in {'feat_mobile_ion_Na','cp19_host_Z_mean','cp19_host_Z_std','feat_host_fraction_O','feat_host_fraction_F','feat_host_fraction_P'} or feature.startswith('x20_host_')
        both=feature=='robust_hop_length_A' or feature.startswith('x20_delta_') or feature in {'x20_direction_anion_alignment','x20_line_anion_clearance_A'}
        required='composition + explicit mobile species' if composition_only else 'exact relaxed initial/final endpoints + atom correspondence + identified mover' if both else 'exact relaxed final endpoint + identified mover' if feature.startswith('x20_final_') else 'exact relaxed initial endpoint + identified mover (site features) or explicit mobile species (global density/volume)'
        registry.append(dict(feature_name=feature,definition=definition,physical_interpretation=meaning,units=units,
          required_structure=required,
          both_endpoints_required=both,independent_endpoint_relaxation_required=not composition_only,UMA_required=False,NEB_TS_required=False,
          leakage_class='pre_target_composition' if composition_only else 'pre_target_endpoint_geometry',prediction_time_availability='Before NEB if the same endpoint configurations and path convention can independently be supplied.',
          coverage_A_pct=100*extended[feature].notna().mean(),coverage_B_pct=100*b[feature].notna().mean(),missing_B=int(b[feature].isna().sum()),
          blocks=';'.join(name for name,cols in sets.items() if feature in cols),
          redundancy_rule='Initial/final/delta triplets are algebraically dependent; use initial+delta, not all three. Derived magnitudes <1e-10 are normalized to zero to suppress round-off identifiers. Correlations are descriptive; train filters inside folds.',
          source='CP19 exact linked endpoints; no new targets/structures downloaded',
          evidence='CP19 evidence system: Jalem2012/Jalem2015/Steinhardt1983/Ward2017; method definitions are explicit project conventions.'))
        for group,sub in b.groupby('connected_group'):
            availability.append(dict(feature_name=feature,connected_group=group,paths=len(sub),valid_values=int(sub[feature].notna().sum()),coverage_pct=100*sub[feature].notna().mean(),minimum=sub[feature].min(),median=sub[feature].median(),maximum=sub[feature].max()))
    write_csv(registry,'Checkpoint20A_XGB_Feature_Registry.csv');write_csv(availability,'Checkpoint20A_XGB_Feature_Availability.csv')
    pairs=[]
    for i,f in enumerate(all_features):
        for g in all_features[i+1:]:
            sub=b[[f,g]].dropna();r=sub.corr(method='spearman').iloc[0,1] if sub[f].nunique()>1 and sub[g].nunique()>1 else np.nan
            pairs.append(dict(feature_1=f,feature_2=g,complete_pairs=len(sub),spearman_rho=r,absolute_rho=abs(r),high_redundancy=bool(abs(r)>=.95) if np.isfinite(r) else False,used_for_selection=False))
    write_csv(pairs,'Checkpoint20A_XGB_Feature_Redundancy.csv')
    collisions=[]
    for block,cols in sets.items():
        rounded=b[cols].round(8);rounded=rounded.mask(rounded==0,0.)
        signatures=rounded.apply(lambda row:'|'.join('MISSING' if pd.isna(v) else str(v) for v in row),axis=1)
        for _,sub in b.groupby(signatures):
            if len(sub)>1:
                y=sub.migration_barrier_eV.to_numpy();irreducible=np.abs(y-np.median(y)).sum()
                collisions.append(dict(block=block,source_records=';'.join(sub.source_record_id),paths=len(sub),min_barrier_eV=y.min(),max_barrier_eV=y.max(),constant_prediction_minimum_absolute_error_sum_eV=irreducible,cohort_MAE_lower_bound_from_this_collision_eV=irreducible/len(b),method='rounded 8 decimals; diagnostic, not exact physical identity'))
    write_csv(collisions,'Checkpoint20A_XGB_Collision_Audit.csv')
    return extended,sets

def error_analysis(data):
    oof=pd.read_csv(R/'checkpoint19_oof_predictions.csv');s=oof[(oof.population=='B')&(oof.model_id.isin(['M0','XGB_nested_selection','M9']))]
    rows=[]
    for (protocol,model,group),sub in s.groupby(['validation_protocol','model_id','connected_group']):
        rows.append(dict(validation_protocol=protocol,model_id=model,connected_group=group,n_paths=len(sub),mae_eV=sub.absolute_error_eV.mean(),signed_bias_actual_minus_prediction_eV=sub.residual_eV.mean(),target_min_eV=sub.actual_barrier_eV.min(),target_max_eV=sub.actual_barrier_eV.max(),prediction_min_eV=sub.prediction_eV.min(),prediction_max_eV=sub.prediction_eV.max()))
    write_csv(rows,'Checkpoint20A_XGB_Group_Error_Comparison.csv')
    rows=[]
    for (protocol,model,ion),sub in s.groupby(['validation_protocol','model_id','mobile_ion']):
        rows.append(dict(validation_protocol=protocol,model_id=model,mobile_ion=ion,paths=len(sub),groups=sub.connected_group.nunique(),mae_eV=sub.absolute_error_eV.mean(),bias_eV=sub.residual_eV.mean(),interpretation='Ion, source and chemistry are confounded.'))
    write_csv(rows,'Checkpoint20A_XGB_Ion_Error_Summary.csv')
    rows=[]
    for (protocol,model),sub in s.groupby(['validation_protocol','model_id']):
        for label,part in [('all',sub),('target>=1eV',sub[sub.actual_barrier_eV>=1.0]),('C01_only',sub[sub.connected_group=='A-C01']),('score_excluding_C01',sub[sub.connected_group!='A-C01'])]:
            rows.append(dict(validation_protocol=protocol,model_id=model,subset=label,n_paths=len(part),mae_eV=part.absolute_error_eV.mean(),rmse_eV=np.sqrt(part.squared_error_eV2.mean()),bias_eV=part.residual_eV.mean(),scope='Saved-prediction scoring only; no refitting and no removal from original evaluation. High-barrier stratum is post-target diagnosis, not a routing rule.'))
    write_csv(rows,'Checkpoint20A_XGB_High_Barrier_Error.csv')
    b=data[data.population_B_confirmed_cathode]
    rows=[]
    for group,part in b.groupby('connected_group'):
        row=dict(connected_group=group,paths=len(part),Li=int(sum(part.mobile_ion=='Li')),Na=int(sum(part.mobile_ion=='Na')),path_share=len(part)/len(b),equal_group_weight_per_path=len(b)/(b.connected_group.nunique()*len(part)))
        rows.append(row)
    write_csv(rows,'Checkpoint20A_XGB_Group_Weight_Diagnostics.csv')

def compatibility():
    results=[]
    for objective in ['reg:squarederror','reg:absoluteerror','reg:pseudohubererror']:
        booster=xgb.Booster(params={'num_feature':12,'objective':objective,'nthread':1})
        config=json.loads(booster.save_config());assert config['learner']['objective']['name']==objective
        results.append(dict(component=objective,status='configuration validated without boost updates',fits=0))
    with warnings.catch_warnings(record=True) as messages:
        warnings.simplefilter('always');booster=xgb.Booster(params={'num_feature':12,'booster':'gblinear','nthread':1,'updater':'coord_descent'});booster.save_config()
    results.append(dict(component='gblinear',status='available, deprecated',warnings=[str(m.message) for m in messages],fits=0))
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import Matern,WhiteKernel
    GaussianProcessRegressor(kernel=Matern(nu=1.5)+WhiteKernel(.1),optimizer=None,normalize_y=True)
    results.append(dict(component='GaussianProcessRegressor',status='constructor/import verified; fitting deferred',fits=0))
    return dict(xgboost=xgb.__version__,sklearn=sklearn.__version__,api_checks=results,
      docs_version_caution='Official stable docs read at XGBoost 3.4.2 / sklearn 1.9.1; installed 3.4.1 / 1.9.0 were checked locally.',new_estimator_fit_calls=0)

def main():
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--refresh-registry',action='store_true');args=parser.parse_args()
    baseline=initialize();data=pd.read_csv(R/'checkpoint19_modeling_dataset.csv');raw=json.loads(SOURCE.read_text())
    if args.refresh_registry:
        feature_tables(data,raw,reuse=True);verify();print('Refreshed registry/derived audits from existing endpoint values; no structure recomputation or fitting.');return
    replay=replay_cp19(data);print('CP19 saved models/predictions replayed; no fitting',flush=True)
    roster=source_roster(raw,data);print('Audited all 619 source records and global dependence components',flush=True)
    extended,sets=feature_tables(data,raw);print('Computed 71 exact endpoint feature records',flush=True)
    error_analysis(data);api=compatibility()
    pd.read_csv(R/'xgboost_dft_protocol_audit.csv').to_csv(HERE/'Checkpoint20A_XGB_DFT_Protocol_Coverage.csv',index=False)
    inventory=[]
    for path in sorted(R.glob('checkpoint19_*.csv')):
        frame=pd.read_csv(path);inventory.append(dict(path=str(path.relative_to(ROOT)),rows=len(frame),columns=len(frame.columns),column_names=';'.join(frame.columns),sha256=sha(path)))
    write_csv(inventory,'Checkpoint20A_XGB_CP19_Output_Inventory.csv')
    result=dict(status='audits_and_endpoint_features_complete_new_training_deferred_by_user',
      replay=replay,compatibility=api,primary_B_paths=61,primary_B_groups=10,source_records=len(roster),global_components=roster.global_connected_group.nunique(),
      strict_single_mover_verified=int(roster.transfer_eligible.sum()),unresolved_source_rows=int((~roster.transfer_eligible).sum()),
      mobile_ions=roster.mobile_ion.value_counts().to_dict(),feature_blocks={k:len(v) for k,v in sets.items()},
      feature_dataset_sha256=sha(HERE/'Checkpoint20A_XGB_Endpoint_Features_71.csv'),
      frozen_CP19_unchanged=True,new_model_fits=0,finished_UTC=datetime.now(timezone.utc).isoformat())
    (HERE/'Checkpoint20A_XGB_Preparation_Summary.json').write_text(json.dumps(result,indent=2)+'\n')
    verify();print(json.dumps(result,indent=2))

if __name__=='__main__':main()
