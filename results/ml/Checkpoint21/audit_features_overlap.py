"""Supplemental definition, radius-search and cross-population identity audit.

No frozen training feature table is modified. Host-coordinate equivalence is a
conservative exclusion relation, never proof of matching vacancy/edge/labels.
"""
from pathlib import Path
import sys,json,time
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.analysis.structure_matcher import StructureMatcher
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from edge_features import as_structure,periodic_cloud,property_values
from preflight import sha,verify,log

def definition(name):
    suffix=name
    for prefix in ['e21_initial_','e21_final_','e21_midpoint_']:suffix=suffix.removeprefix(prefix)
    if suffix=='voronoi_A3':return 'volume of {x: r_k·x <= |r_k|²/2 for every periodic competitor}; omitted-image certificate R>2max|vertex|','A^3'
    if suffix=='face_effective_CN':return '(sum_k face_area_k)^2 / sum_k face_area_k^2','dimensionless'
    if suffix=='face_count':return 'number of positive-area periodic Voronoi faces','count'
    if suffix.startswith('face_area_'):return ('maximum' if 'max' in suffix else 'arithmetic mean')+' of Voronoi polygon-face areas','A^2'
    if suffix=='face_distance_min_A':return 'min_k |r_k|/2 for positive-area face-defining neighbors','A'
    if suffix=='nearest_neighbor_A':return 'minimum distance to face-defining periodic competitors','A'
    if suffix=='covalent_clearance_A':return 'min over Voronoi-face neighbors (distance - ASE covalent_radius_neighbor - ASE covalent_radius_mobile); face-restricted proxy, not globally weighted Voronoi','A'
    if 'CN_' in suffix:return 'count periodic atoms within '+suffix.rsplit('_',1)[-1].replace('p','.')+' A; anion proxy element set O,F,S,Se,Te,Cl,Br,I,N; framework cation excludes mobile species','count'
    if suffix=='anion_min_A':return 'minimum certified periodic distance to explicitly defined anion-proxy species','A'
    if suffix=='radial_distortion':return 'mean_k abs(d_k-mean(d))/mean(d), complete 6th-neighbor-tied anion shell','dimensionless'
    if suffix=='Q4':return 'sqrt(mean_kl P4(unit_r_k·unit_r_l)), complete 12th-neighbor-tied anion shell','dimensionless'
    if suffix.startswith('first_shell_radius_'):return suffix.split('_')[-2]+' of distances through complete sixth-neighbor tied shell','A'
    if suffix=='second_shell_radius_mean_A':return 'mean distances beyond sixth-neighbor-tied shell through complete twelfth-neighbor-tied anion shell; empty shell remains missing','A'
    if suffix.startswith('H0_'):return 'finite Rips H0 death '+suffix.split('_')[2]+'; F2 boundary reduction through triangles on certified complete local <=24 point shell','A'
    if suffix.startswith('H1_'):
        return ('number of positive-length/infinite H1 intervals' if 'intervals' in suffix else 'max/sum(death-birth) of positive H1 intervals')+' of local Euclidean Rips filtration; not global channel connectivity',('count' if 'intervals' in suffix else 'A')
    if 'solid_angle_mean' in suffix:return 'sum_k Omega_k*q_k / sum_k Omega_k; positive-area face neighbors','eV' if 'ionization' in suffix else 'A' if 'radius' in suffix else 'dimensionless'
    if 'solid_angle_std' in suffix:return 'sqrt(sum_k Omega_k*(q_k-weighted_mean)^2 / sum_k Omega_k)','eV' if 'ionization' in suffix else 'A' if 'radius' in suffix else 'dimensionless'
    if 'published_weighted_product_mean' in suffix:return 'mean_k[(Omega_k/max_j Omega_j)*q_k]; differs from normalized weighted mean','eV' if 'ionization' in suffix else 'A' if 'radius' in suffix else 'dimensionless'
    if suffix.startswith(('Z_','covalent_radius_A_','electronegativity_','ionization_eV_')):return suffix.rsplit('_',1)[-1]+' of face-neighbor element property; ASE covalent radius / pymatgen Z,Pauling X,first ionization energy','eV' if 'ionization' in suffix else 'A' if 'radius' in suffix else 'dimensionless'
    exact={'voro_min3_A3':('min(V_i,V_f,V_mid)','A^3'),'voro_max3_A3':('max(V_i,V_f,V_mid)','A^3'),'voro_mean3_A3':('(V_i+V_f+V_mid)/3','A^3'),'voro_final_minus_initial_A3':('V_f-V_i','A^3'),'voro_mid_to_endpoint_mean':('2V_mid/(V_i+V_f)','dimensionless'),'voro_relative_endpoint_asymmetry':('2abs(V_f-V_i)/(V_i+V_f)','dimensionless'),
      'segment_clearance_all_A':('min_k min_0<=t<=1 |r_k-t*specified_edge|; certified full periodic sphere','A'),'segment_covalent_clearance_A':('min_k [distance(k,straight segment)-ASE radius(k)] over certified raw-clearance candidate sphere; independent enlarged-sphere audit provided','A'),
      'edge_length_A':('norm of specified periodic edge vector; shortest MIC only if no explicit source image and ambiguity gate passes','A'),'MIC_length_A':('norm of certified shortest periodic endpoint displacement; not necessarily specified edge','A'),
      'host_compositional_entropy':('-sum_s x_s ln(x_s), excluding every mobile-ion-species atom','dimensionless'),'host_element_count':('number of distinct host elements excluding mobile species','count'),'BVSE_input_eV':('max(preconditioner image energies)-min(preconditioner image energies); exact verified paired source','eV')}
    if name in exact:return exact[name]
    if name.startswith('delta_'):return 'final '+name[6:]+' minus initial '+name[6:],'A' if name.endswith('_A') else 'dimensionless/count'
    return 'preserved named CP19/20A definition; see inherited_definition_source and exact original registry; no redefinition inferred','inherited'

def main():
    verify();start=time.monotonic();folder=OUT/'Data';dft=pd.read_csv(folder/'LiTraj_Physics_Features_v1.csv');cat=pd.read_csv(folder/'Cathode_Physics_Features_v1.csv');old=pd.read_csv(folder/'Feature_Registry.csv').set_index('feature_name');registry=[]
    features=[k for k in dft if k in cat and k not in ['source_record_id','material_id','edge_id','structure_group','official_split','target_eV']]
    for k in features:
        base=old.loc[k].to_dict() if k in old.index else dict(blocks='generated_not_in_frozen_model_blocks',leakage_class='pre_target_geometry' if k!='BVSE_input_eV' else 'independent_low_fidelity')
        formula,units=definition(k);base.update(feature_name=k,formula_v2=formula,units_v2=units,inherited_definition_source='results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Feature_Registry.csv;src/models/checkpoint19_geometry.py',
          initial_or_equilibrium_only=False if any(t in k for t in ['midpoint','voro_min','voro_max','voro_mean','voro_mid','segment','delta_','final_','edge_length','hop_length']) else True,
          endpoint_specification_required=k!='BVSE_input_eV',UMA_required=False,target_DFT_path_required=False,
          LiTraj_valid_pct=float(100*np.isfinite(dft[k]).mean()),cathode_valid_pct=float(100*np.isfinite(cat[k]).mean()),
          source_assumptions='element-proxy anions;not assigned charge;no independently verified ionic radii',prediction_availability='separate BVSE path calculation required' if k=='BVSE_input_eV' else 'independent endpoint structures and known mover/edge;not all equilibrium-crystal-only')
        registry.append(base)
    pd.DataFrame(registry).to_csv(folder/'Feature_Registry_v2.csv',index=False)
    # Raw clearance certificate does not automatically certify radius-weighted clearance.
    inputs=json.loads((folder/'independent_endpoint_inputs_v1.json').read_text())['records'];aud=[];lookup=dft.set_index('source_record_id')
    for r in inputs:
        s=as_structure(r['initial']);a=s.cart_coords[0];v=np.array(r['specified_edge_vector_A']);host=list(range(1,len(s)));coords=s.cart_coords[host];z=np.array([s[i].specie.Z for i in host]);length=np.linalg.norm(v);radiusmax=float(property_values(z,'covalent_radius_A').max());oldvalue=float(lookup.loc[r['source_record_id'],'segment_covalent_clearance_A'])
        # Any omitted point at |r|>length+oldvalue+max(radius) has
        # distance(segment)-radius > oldvalue, by the triangle inequality.
        radius=max(length+oldvalue+radiusmax+1e-6,length+1e-6);vec,zz,_,proof=periodic_cloud(s.lattice.matrix,coords,z,a,radius)
        t=np.clip(vec@v/(v@v),0,1);distance=np.linalg.norm(vec-t[:,None]*v,axis=1);new=float(np.min(distance-property_values(zz,'covalent_radius_A')))
        aud.append(dict(source_record_id=r['source_record_id'],old_radius_proxy_A=oldvalue,independently_certified_radius_clearance_A=new,difference_A=new-oldvalue,enlarged_radius_A=radius,sphere_complete=proof['certified_sphere_complete']))
    pd.DataFrame(aud).to_csv(folder/'Radius_Clearance_Integrity_Audit_v1.csv',index=False)
    # Conservative host-only structure relation for possible future transfer purges.
    raw=json.loads((ROOT/'results/ml/Checkpoint20A/XGBoost/sources/devi2025_original_619.json').read_text());raw={f"Devi2025:{r['jid']}":r for r in raw};parents={k:Structure.from_dict(v) for k,v in json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text()).items()};sm=pd.read_csv(folder/'LiTraj_Structure_Manifest.csv').set_index('material_id')
    def host(s):
        s=s.copy();s.remove_species(['Li','Na']);return s
    parenthosts={k:host(s) for k,s in parents.items()};matcher=StructureMatcher(ltol=.05,stol=.05,angle_tol=2,primitive_cell=True,scale=False,attempt_supercell=True);matches=[];counts=[]
    for r in cat.itertuples():
        s=host(as_structure(raw[r.source_record_id]['structure_ini']));possible=[(k,p) for k,p in parenthosts.items() if p.composition.fractional_composition.almost_equals(s.composition.fractional_composition,rtol=1e-7,atol=1e-7)];n=0
        for mid,p in possible:
            try:ok=bool(matcher.fit(s,p));status='host_coordinate_equivalence_candidate_for_transfer_purge' if ok else 'host_composition_only_no_coordinate_match'
            except (ValueError,RuntimeError) as e:ok=False;status='unresolved_coordinate_comparison:'+str(e)
            n+=ok;matches.append(dict(cathode_source_record_id=r.source_record_id,litraj_material_id=mid,litraj_structure_equivalence_group=sm.loc[mid,'structure_equivalence_group'],status=status,coordinate_match=ok,full_vacancy_structure_verified=False,migration_path_correspondence_verified=False,merge_training_labels=False))
        counts.append(dict(cathode_source_record_id=r.source_record_id,composition_candidates=len(possible),host_coordinate_candidates=n))
    pd.DataFrame(matches,columns=['cathode_source_record_id','litraj_material_id','litraj_structure_equivalence_group','status','coordinate_match','full_vacancy_structure_verified','migration_path_correspondence_verified','merge_training_labels']).to_csv(folder/'Cathode_LiTraj_Host_Overlap_v1.csv',index=False);pd.DataFrame(counts).to_csv(folder/'Cathode_LiTraj_Overlap_Summary_v1.csv',index=False)
    report=dict(status='complete',registered_features=len(registry),radius_clearance_changes=int(sum(abs(x['difference_A'])>1e-8 for x in aud)),radius_max_abs_difference_A=float(max(abs(x['difference_A']) for x in aud)),cross_population_comparisons=len(matches),host_coordinate_candidates=sum(x['coordinate_match'] for x in matches),no_cross_cohort_supervised_transfer_performed=True,original_features_modified=False,seconds=time.monotonic()-start)
    (folder/'feature_integrity_supplement_v1.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('feature_integrity_supplement',**report);print(json.dumps(report,indent=2))
if __name__=='__main__':main()
