"""Generate cathode/DFT descriptors from target-free endpoint inputs only."""
from pathlib import Path
from collections import Counter
import sys,json,time
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT),str(OUT/'XGBoost'),str(ROOT/'results/ml/Checkpoint20A/XGBoost')]
from preflight import initialize,verify,log,sha
from edge_features import edge_features,as_structure
from src.models.checkpoint19_geometry import site_descriptors
from src.transport.checkpoint18_geometry import certified_image_search
from checkpoint20a_features import directional_geometry

CORE=['feat_mobile_ion_Na','robust_hop_length_A','feat_mobile_ion_density_1e22_cm3','feat_volume_per_atom_A3','cp19_host_Z_mean','cp19_host_Z_std','feat_host_fraction_O','feat_host_fraction_F','feat_host_fraction_P','cp19_initial_radial_distortion','cp19_initial_anion_q4','cp19_initial_point_voronoi_A3']

def old_schema_analogue(initial,final,mover,values):
    a,b=as_structure(initial),as_structure(final);ion=a[mover].specie.symbol;counts=Counter(x.specie.symbol for x in a);host=[x.specie for x in a if x.specie.symbol!=ion]
    raw={};site=[]
    for label,s in [('initial',a),('final',b)]:
        try:local,_=site_descriptors(s,mover,include_voronoi=False)
        except ValueError:local=dict(cp19_initial_radial_distortion=np.nan,cp19_initial_anion_q4=np.nan)
        cations=[i for i,x in enumerate(s) if x.specie.symbol not in {'O','F','S','Se','Te','Cl','Br','I','N',ion}]
        distance=min(np.linalg.norm(certified_image_search(s.lattice.matrix,s.frac_coords[i]-s.frac_coords[mover])[0]) for i in cations) if cations else np.nan
        data=dict(anion_cn_3A=values.get('e21_'+label+'_anion_proxy_CN_3p0',np.nan),anion_min_A=values.get('e21_'+label+'_anion_min_A',np.nan),cation_min_A=distance,
          radial_distortion=local['cp19_initial_radial_distortion'],Q4=local['cp19_initial_anion_q4'],voronoi_A3=values.get('e21_'+label+'_voronoi_A3',np.nan));site.append(data)
        raw.update({'x20_'+label+'_'+k:v for k,v in data.items()})
    raw.update({'x20_delta_'+k:site[1][k]-site[0][k] for k in site[0]})
    raw.update(x20_host_anion_fraction=sum(x.symbol in {'O','F','S','Se','Te','Cl','Br','I','N'} for x in host)/len(host),x20_host_TM_fraction=sum(x.is_transition_metal for x in host)/len(host),x20_host_polyanion_fraction=sum(x.symbol in {'B','P','Si','S'} for x in host)/len(host))
    direction,_=directional_geometry(a,b,mover);raw.update(direction)
    raw.update(feat_mobile_ion_Na=float(ion=='Na'),robust_hop_length_A=values['MIC_length_A'],feat_mobile_ion_density_1e22_cm3=100*counts[ion]/a.volume,feat_volume_per_atom_A3=a.volume/len(a),cp19_host_Z_mean=float(np.mean([x.Z for x in host])),cp19_host_Z_std=float(np.std([x.Z for x in host])),
      cp19_initial_radial_distortion=site[0]['radial_distortion'],cp19_initial_anion_q4=site[0]['Q4'],cp19_initial_point_voronoi_A3=site[0]['voronoi_A3'],**{f'feat_host_fraction_{k}':counts.get(k,0)/len(host) for k in ['O','F','P']})
    for key,v in raw.items():
        if np.isfinite(v) and abs(v)<1e-10:raw[key]=0.
    return raw

def feature_blocks(columns,old35):
    select=lambda predicate:[k for k in columns if predicate(k)]
    voro=['e21_initial_voronoi_A3','e21_final_voronoi_A3','e21_midpoint_voronoi_A3','voro_min3_A3','voro_max3_A3','voro_mean3_A3','voro_final_minus_initial_A3','voro_mid_to_endpoint_mean','voro_relative_endpoint_asymmetry']
    local=select(lambda k:k.startswith('e21_') and any(t in k for t in ['anion_proxy_CN_3p0','framework_cation_CN_3p0','first_shell_radius_std_A','second_shell_radius_mean_A','radial_distortion','_Q4']))
    chem=select(lambda k:k.startswith('e21_') and any(t in k for t in ['Z_solid_angle','covalent_radius_A_solid_angle','electronegativity_solid_angle']))+['host_compositional_entropy','host_element_count']
    free=select(lambda k:k.startswith('e21_') and any(t in k for t in ['face_effective_CN','face_distance_min_A','covalent_clearance_A']))+['segment_covalent_clearance_A']
    edge=['edge_length_A','segment_clearance_all_A','segment_covalent_clearance_A','delta_anion_min_A','delta_anion_proxy_CN_3p0','delta_radial_distortion','delta_Q4','voro_relative_endpoint_asymmetry']
    topo=select(lambda k:k.startswith('e21_') and any(t in k for t in ['H0_death_max','H1_persistence_max','H1_positive_intervals']))
    compact=['voro_min3_A3','voro_max3_A3','voro_mid_to_endpoint_mean','voro_relative_endpoint_asymmetry','segment_clearance_all_A','segment_covalent_clearance_A','edge_length_A','e21_initial_face_effective_CN','e21_midpoint_face_effective_CN','delta_anion_proxy_CN_3p0','e21_midpoint_covalent_radius_A_solid_angle_mean','e21_midpoint_covalent_radius_A_solid_angle_std','e21_midpoint_electronegativity_solid_angle_mean','e21_midpoint_Z_solid_angle_std','e21_midpoint_H1_persistence_max_A']
    blocks={'CP19_12':CORE,'CP20A_35':old35,'Literature_Voronoi':CORE+voro,'Local_Coordination':CORE+local,'Neighbor_Chemistry':CORE+chem,'Free_Space':CORE+free,'Edge_Geometry':CORE+edge,'Persistent_Topology':CORE+topo,'Combined_Physics':CORE+compact,
      'Coordination_2p5_sensitivity':CORE+select(lambda k:k.startswith('e21_') and 'CN_2p5' in k),'Coordination_3p5_sensitivity':CORE+select(lambda k:k.startswith('e21_') and 'CN_3p5' in k)}
    return {k:list(dict.fromkeys(x for x in v if x in columns)) for k,v in blocks.items()}

def main():
    initialize();started=time.monotonic();folder=OUT/'Data'
    if (folder/'Feature_Registry.csv').exists():raise FileExistsError('Preserve descriptor version')
    old35=pd.read_csv(ROOT/'results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Feature_Registry.csv').feature_name.tolist()
    records=json.loads((folder/'independent_endpoint_inputs_v1.json').read_text())['records'];metadata=pd.read_csv(folder/'LiTraj_Path_Manifest.csv').set_index('source_record_id');rows=[];audits=[]
    for n,row in enumerate(records,1):
        if not row['geometry_verified']:raise ValueError('Unverified geometry admission')
        values,proof=edge_features(row['initial'],row['final'],int(row['mover_index']),row['specified_edge_vector_A']);values.update(old_schema_analogue(row['initial'],row['final'],int(row['mover_index']),values));meta=metadata.loc[row['source_record_id']]
        rows.append(dict(source_record_id=row['source_record_id'],material_id=row['material_id'],edge_id=row['edge_id'],structure_group=meta.structure_equivalence_group,official_split=meta['_split'],target_eV=meta.em_dft,BVSE_input_eV=meta.em_bvse,**values))
        audits.append(dict(source_record_id=row['source_record_id'],population='LiTrajDFT1681',proof=json.dumps(proof,sort_keys=True),missing=json.dumps(proof['missing_reasons'])))
        if n%200==0:print('Physics edge features',n,'/',len(records),flush=True)
    dft=pd.DataFrame(rows);dft.to_csv(folder/'LiTraj_Physics_Features_v1.csv',index=False)
    cathode=pd.read_csv(ROOT/'results/ml/Checkpoint20B/Validation/cathode_modeling_table.csv');raw={f"Devi2025:{r['jid']}":r for r in json.loads((ROOT/'results/ml/Checkpoint20A/XGBoost/sources/devi2025_original_619.json').read_text())};movers=pd.read_csv(ROOT/'results/ml/xgboost_source_structure_recovery_audit.csv').set_index('source_record_id');rows=[]
    for row in cathode.itertuples():
        source=raw[row.source_record_id];values,proof=edge_features(source['structure_ini'],source['structure_fin'],int(movers.loc[row.source_record_id,'mobile_ion_mover_index_zero_based']))
        rows.append(dict(source_record_id=row.source_record_id,**values));audits.append(dict(source_record_id=row.source_record_id,population='cathode61',proof=json.dumps(proof,sort_keys=True),missing=json.dumps(proof['missing_reasons'])))
    cat=cathode.merge(pd.DataFrame(rows),on='source_record_id',validate='one_to_one');cat['target_eV']=cat.migration_barrier_eV;cat['structure_group']=cat.connected_group
    cat.to_csv(folder/'Cathode_Physics_Features_v1.csv',index=False);pd.DataFrame(audits).to_csv(folder/'Geometry_Certificates_v1.csv',index=False)
    allnames=[k for k in dft if k in cat and k not in ['source_record_id','material_id','edge_id','structure_group','official_split','target_eV','BVSE_input_eV']];blocks=feature_blocks(allnames,old35)
    (OUT/'XGBoost/feature_blocks_v1.json').write_text(json.dumps(blocks,indent=2)+'\n')
    registry=[];coverage=[]
    for name in sorted(set(x for v in blocks.values() for x in v)):
        units='angstrom^3' if any(s in name for s in ['voronoi_A3','voro_min3','voro_max3','voro_mean3','minus_initial_A3']) else 'angstrom^2' if 'area_' in name else 'angstrom' if name.endswith('_A') or 'radius_A' in name else 'eV' if 'ionization_eV' in name else 'dimensionless/count'
        pre='midpoint' in name or name.startswith(('voro_min','voro_max','voro_mean','voro_mid','segment'))
        registry.append(dict(feature_name=name,blocks=';'.join(k for k,v in blocks.items() if name in v),units=units,
          formula='see exact named calculation in XGBoost/edge_features.py; inherited CP19/20A definitions preserved' if not name.endswith('published_weighted_product_mean') else 'mean_k[(Omega_k/max(Omega))*property_k], intentionally distinct from normalized weighted mean',
          physical_interpretation='local Rips connectivity, not a global transport channel' if 'H0_' in name or 'H1_' in name else 'point partition, not ionic free volume' if 'voro' in name else 'target-independent geometric/chemical proxy',
          required_structures='known endpoints plus justified common cell and image' if pre else 'independent initial/final configurations and identified mobile ion',
          prediction_time_availability='pre target DFT; no actual target path required',leakage_class='pre_target_geometry',source='LiTraj/ions strategy adapted with certified geometry; source deviations documented',
          computational_cost='small local point-cloud/Rips calculation; actual elapsed logged',oxidation_assumption='none; unknown ionic/oxidation states not invented'))
        for label,frame in [('cathode61',cat),('LiTrajDFT1681',dft)]:
            values=frame[name].to_numpy(float);valid=np.isfinite(values);coverage.append(dict(population=label,feature_name=name,n_records=len(frame),valid=int(valid.sum()),missing=int((~valid).sum()),coverage_pct=100*valid.mean(),unique_values=frame.loc[valid,name].nunique()))
    pd.DataFrame(registry).to_csv(folder/'Feature_Registry.csv',index=False);pd.DataFrame(registry).to_csv(OUT/'XGBoost/Checkpoint21_XGB_Feature_Registry.csv',index=False);pd.DataFrame(coverage).to_csv(folder/'Feature_Coverage.csv',index=False)
    pd.DataFrame([dict(feature='ionic radii / weighted oxidation state',status='not admitted to primary matrix',reason='source BVSE nominal charges exist but are not independent experimental oxidation verification; coordination/radius convention needs explicit review',task='optional future C sensitivity'),dict(feature='post-target Li–O distances and path topology',status='separate TaskD only',reason='Dai2026 includes target-path geometry; not permitted in A/B endpoint predictor',task='D retrospective')]).to_csv(folder/'Deferred_Feature_Registry.csv',index=False)
    report=dict(status='complete',LiTraj_records=len(dft),cathode_records=len(cat),registered_features=len(registry),blocks={k:len(v) for k,v in blocks.items()},seconds=time.monotonic()-started,actual_target_path_features_used=False,
      endpoint_input_sha256=sha(folder/'independent_endpoint_inputs_v1.json'))
    (folder/'feature_generation_manifest.json').write_text(json.dumps(report,indent=2)+'\n');log('physics_features_generated',command=' '.join(sys.argv),**report);verify();print(json.dumps(report,indent=2))

if __name__=='__main__':main()
