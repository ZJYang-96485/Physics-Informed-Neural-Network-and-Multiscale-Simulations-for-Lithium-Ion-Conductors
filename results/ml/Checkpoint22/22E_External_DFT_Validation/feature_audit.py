"""Legitimate source-endpoint descriptor audit; no fitting or inference.

Feature generation does not admit the corresponding target into a benchmark.
Unrelaxed-source MIC requests remain conditional; ambiguous images stay missing.
"""
import os, sys, json, time
from pathlib import Path
sys.dont_write_bytecode=True
from preservation import ROOT, OUT, D, dump, sha
os.environ.setdefault('MPLCONFIGDIR',str(OUT/'runtime/matplotlib'))
sys.path[:0]=[str(ROOT/'results/ml/Checkpoint21'),str(ROOT/'results/ml/Checkpoint21/XGBoost'),str(D),str(ROOT)]
import numpy as np
import pandas as pd
from inference_inputs import physical_frame
from feature_rules import add_symmetry

def main():
    started=time.monotonic()
    source=json.loads((OUT/'conditional_source_requests.json').read_text())['records']
    integrity=pd.read_csv(OUT/'path_integrity_audit.csv')
    xgb=json.loads((D/'models/TaskB/XGBoost/model.state.json').read_text())['transform']['names']
    neural=json.loads((D/'models/TaskB/AIGINN/readout_v1.json').read_text())['transform']['phys_names']
    protocol=json.loads((D/'experimental_protocol_v1.json').read_text())
    blocks=protocol['feature_blocks']
    print('Frozen feature blocks',str(blocks)[:600],flush=True)
    # Existing exported XGBoost uses the same symmetric compact block as the
    # classical B comparators, after their train-only constant-column removal.
    names=list(dict.fromkeys(xgb+neural+['feat_mobile_ion_Na']))
    values=[];certificates=[];failures={}
    for n,request in enumerate(source,1):
        sid=request['source_record_id']
        if request['mobile_ion']!='Li':continue
        try:
            frame,proof=physical_frame(request,'B');frame=add_symmetry(frame)
            values.append(dict(source_record_id=sid,**frame.iloc[0].to_dict()))
            certificates.append(dict(source_record_id=sid,certificate=proof,
                     feature_provenance='full_fp_neb_input only',target_structures_used=False))
        except (ValueError,KeyError,RuntimeError) as error:
            failures[sid]=type(error).__name__+': '+str(error)
        if n%25==0:print('Source endpoint audits',n,'/',len(source),flush=True)
    features=pd.DataFrame(values).set_index('source_record_id') if values else pd.DataFrame()
    features.to_csv(OUT/'conditional_pre_target_features.csv',index=True,index_label='source_record_id',float_format='%.17g')
    dump('conditional_geometry_certificates.json',certificates)
    audits=[];families={'GP':xgb+['feat_mobile_ion_Na'],'RF':xgb+['feat_mobile_ion_Na'],
                       'XGBoost':xgb,'AIGINN':neural,'TaskC_all':['BVSE_input_eV']}
    for record in integrity.itertuples():
        sid=record.source_record_id
        for family,required in families.items():
            for name in required:
                value=features.loc[sid,name] if sid in features.index and name in features else np.nan
                available=bool(np.isfinite(value)) if isinstance(value,(float,int,np.number)) else False
                reason='computed from unrelaxed source endpoints; DFT edge identity remains conditional' if available else (
                    'exact paired independent BVSE absent' if name=='BVSE_input_eV' else
                    'Na outside Li-only B/C domain; no prediction' if record.mobile_ion=='Na' else
                    'source MIC image tie; no image chosen from target' if not record.source_unique_MIC else failures.get(sid,'descriptor missing under unchanged source method'))
                audits.append(dict(source_record_id=sid,model_family=family,feature_name=name,
                    numerical_value_available=available,value=value,predictive_input_class='independent_low_fidelity' if name=='BVSE_input_eV' else 'pre_target_endpoint_geometry',
                    structural_branch='none' if name=='BVSE_input_eV' else 'full_fp_neb_input',
                    target_image_used=False,valid_for_strict_external_benchmark=False,reason=reason))
    # Neural graph inputs cannot be replaced by energy profiles or arbitrary
    # vectors. The existing encoder is preserved; graph encoding is not run
    # before a scientifically admitted external population exists.
    for r in integrity.itertuples():
        audits.append(dict(source_record_id=r.source_record_id,model_family='AIGINN',feature_name='frozen_N1_1024_vector',
          numerical_value_available=False,value=np.nan,predictive_input_class='pre_target_frozen_encoder_representation',
          structural_branch='full_fp_neb_input',target_image_used=False,valid_for_strict_external_benchmark=False,
          reason='source structures exist; encoding deferred until parent/path/protocol admission; no arbitrary embeddings supplied'))
    audit=pd.DataFrame(audits);audit.to_csv(OUT/'feature_availability_leakage_audit.csv',index=False,float_format='%.17g')
    summary=[]
    for family,required in families.items():
        complete=[]
        for sid in features.index:
            complete.append(all(name in features and np.isfinite(features.loc[sid,name]) for name in required))
        summary.append(dict(model_family=family,required_scalar_features=len(required),
          Li_source_paths_with_all_scalars=int(sum(complete)),verified_external_paths=0,
          saved_all_data_weights_available=family in ['XGBoost','AIGINN'],
          graph_encoding_executed=False,model_fit_count=0,inference_count=0))
    pd.DataFrame(summary).to_csv(OUT/'model_feature_coverage.csv',index=False)
    registry=[]
    initial_only={'feat_mobile_ion_Na','feat_mobile_ion_density_1e22_cm3','feat_volume_per_atom_A3',
                  'cp19_host_Z_mean','cp19_host_Z_std','feat_host_fraction_O','feat_host_fraction_F','feat_host_fraction_P'}
    for name in names+['BVSE_input_eV','frozen_N1_1024_vector']:
        requirement='initial source structure and independently identified mobile species' if name in initial_only else 'ordered source endpoints, identified Li mover and independently specified periodic edge'
        units=('eV' if name=='BVSE_input_eV' else '1e22 cm^-3' if 'density_1e22' in name else
               'angstrom^3 per atom' if name=='feat_volume_per_atom_A3' else
               'angstrom^3' if name.endswith('_A3') else
               'angstrom' if name.endswith('_A') or 'covalent_radius_A' in name else 'dimensionless')
        caution=('same parent/edge fidelity contract required' if name=='BVSE_input_eV' else
                 'initial defect/cell convention must match training;pristine bulk counts are not a substitute' if name in initial_only else
                 'source MIC convention is not independent proof of original DFT periodic winding')
        registry.append(dict(feature_name=name,input_requirement='independent corresponding BVSE calculation' if name=='BVSE_input_eV' else requirement,
          available_from_equilibrium_structure_alone=name in initial_only,requires_migration_endpoints=name not in initial_only,
          source_endpoint_relaxation_required_by_frozen_interface=False,
          units=units,requires_UMA_MLIP=False,
          requires_new_DFT_NEB=False,requires_target_output=False,
          requires_frozen_graph_encoder=name.startswith('frozen_'),
          leakage_class='independent_low_fidelity' if name=='BVSE_input_eV' else 'pre_target_endpoint',
          caution=caution,
          method_file='results/ml/Checkpoint21/XGBoost/edge_features.py and generate_features.py; CP22D/feature_rules.py',
          method_unchanged=True))
    pd.DataFrame(registry).to_csv(OUT/'feature_provenance_registry.csv',index=False)
    dump('feature_audit_summary.json',dict(source_requests=len(source),Li_feature_rows=len(features),
         feature_failures=failures,scalar_columns=len(features.columns),graph_encodings=0,new_fits=0,
         target_geometry_used=False,seconds=time.monotonic()-started))
    print((OUT/'feature_audit_summary.json').read_text())

if __name__=='__main__':main()
