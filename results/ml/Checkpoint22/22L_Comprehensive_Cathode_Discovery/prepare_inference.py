"""Build target-free requests for existing paths; quarantine ambiguous inputs."""
import importlib.util
import numpy as np,pandas as pd
from pymatgen.core import Structure
from common import *
from portfolio import BASE
environment()
def module():
    # Only import existing deterministic inputs/feature definitions. No old main.
    sys.path[:0]=[str(C21),str(C21/'XGBoost'),str(ROOT),str(R/'Checkpoint20A/XGBoost')]
    spec=importlib.util.spec_from_file_location('cp22l_input_contract',C21/'inference_inputs.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def work():
    m=module();raw={f'Devi2025:{r["jid"]}':r for r in js(R/'Checkpoint20A/XGBoost/sources/devi2025_original_619.json')}
    a=pd.read_csv(R/'Checkpoint20A/XGBoost/Checkpoint20A_XGB_Source_Audit_619.csv').set_index('source_record_id')
    paths=pd.read_csv(OUT/'DFT_LiNa_path_inventory.csv').set_index('source_record_id')
    membership=pd.read_csv(OUT/'candidate_path_membership.csv')
    requested=[];features=[];failures=[];encoding=[];quarantine=[]
    # Cross-check original raw and previously processed representations, without correction.
    q0=pd.read_csv(K/'candidate_endpoint_geometry.csv').set_index(['source_record_id','endpoint'])
    for sid in ['Devi2025:208','Devi2025:252','Devi2025:420']:
        for endpoint,k in [('initial','structure_ini'),('final','structure_fin')]:
            d=raw[sid][k];s=Structure(d['lattice_mat'],d['elements'],d['coords'],coords_are_cartesian=d.get('cartesian',False))
            dist=s.distance_matrix;np.fill_diagonal(dist,np.inf);i,j=np.unravel_index(dist.argmin(),dist.shape)
            quarantine.append(dict(source_record_id=sid,endpoint=endpoint,original_source_file=str((R/'Checkpoint20A/XGBoost/sources/devi2025_original_619.json').relative_to(ROOT)),
                raw_structure_sha256=hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                formula=s.composition.formula,actual_P_O=s.composition['P']/s.composition['O'],expected_named_P_O=.25,
                min_periodic_P_pair_A=float(dist[i,j]),pair=f'{i}:{s[i].specie.symbol}--{j}:{s[j].specie.symbol}',
                matches_22K_minimum=abs(float(dist[i,j])-q0.loc[(sid,endpoint),'min_interatomic_distance_A'])<1e-9,
                anomaly_present_before_our_processing=True,original_DFT_or_release_conversion_origin='unresolved; original run files/SI coordinates not recovered',
                quarantine_reason='near-coincident phosphorus and incompatible named-host stoichiometry',
                training_or_inference_query_permitted=False,automatic_repair=False))
    pd.DataFrame(quarantine).to_csv(OUT/'NAMP_structural_quarantine_manifest.csv',index=False)
    # Source-provided endpoint pairs only. Do not invent a B-task periodic edge.
    literature=membership[(membership.source=='Devi2025_literature') & membership.candidate_id.isin(BASE)]
    for row in literature.itertuples():
        sid=row.source_record_id;meta=paths.loc[sid]
        record=dict(candidate_id=row.candidate_id,path_id=sid,source_record_id=sid,population='legacy_A_source_endpoints',
            formula=meta.actual_endpoint_formula,polymorph=meta.declared_spacegroup,framework_id=meta.coordinate_framework_group,
            source_paper_key=meta.source_paper_key,task='A',input_provenance='original source reconstructed endpoints; no target images/energies',
            equilibrium_minimum_verified=False,source_path_information='endpoint pair and identified mover; original target sequence absent')
        try:
            if row.candidate_id=='NAMP':raise ValueError('NAMP structural quarantine')
            if not bool(meta.strict_single_mover_gate) or pd.isna(a.loc[sid,'mover_index']):raise ValueError('unique mover/endpoint correspondence unresolved; cached completeness does not override structure gate')
            mover=int(a.loc[sid,'mover_index']);entry=raw[sid]
            request=dict(initial=entry['structure_ini'],final=entry['structure_fin'],mover_index=mover,mobile_ion=meta.mobile_ion,
                lattice_units='angstrom',final_endpoint_independently_available=True)
            m.validate(request,'A')
            frame,certificate=m.physical_frame(request,'A')
            stem=sid.replace(':','_');dump('requests/'+stem+'.json',request)
            features.append(dict(path_id=sid,**frame.iloc[0].to_dict()))
            for endpoint in ['initial','final']:encoding.append(dict(key=sid+':'+endpoint,structure=request[endpoint],mover_index=mover,bank_indices=[],bank_distances_A=[]))
            record.update(input_status='AVAILABLE',request_file='requests/'+stem+'.json',encoder_needed=True,
                geometry_certificate=json.dumps(certificate,default=str))
        except Exception as exc:
            record.update(input_status='UNSUPPORTED',reason=type(exc).__name__+': '+str(exc));failures.append(record.copy())
        requested.append(record)
    # Exact frozen B/C caches are permitted because their pre-target provenance is retained.
    bdata=pd.read_csv(C21/'Data/LiTraj_Physics_Features_v1.csv')
    manifest=pd.read_csv(C21/'Data/LiTraj_Path_Manifest.csv').set_index('source_record_id')
    # LNP is an explicit chemistry control, not silently added to the final portfolio.
    known=membership[(membership.source=='LiTraj_DFT') & membership.candidate_id.isin(BASE+['LNP'])]
    for row in known.itertuples():
        sid=row.source_record_id;meta=paths.loc[sid];r=manifest.loc[sid]
        assert bool(r.geometry_verified) and bool(r.paired_training_eligible)
        requested.append(dict(candidate_id=row.candidate_id,path_id=sid,source_record_id=sid,population='frozen_BC_source_path',
            formula=meta.reported_formula,polymorph=meta.declared_spacegroup,framework_id=meta.coordinate_framework_group,source_paper_key=meta.source_paper_key,
            task='B/C',input_status='AVAILABLE',input_provenance='existing independently verified endpoint/edge features and original exactly paired BVSE preconditioner',
            equilibrium_minimum_verified=False,encoder_needed=False,control_outside_shortlist=row.candidate_id=='LNP'))
    # Retain the four already verified prospective LMSO edges exactly, including 0->18 basis.
    prospective=pd.read_csv(I/'endpoint_manifest.csv')
    for row in prospective.itertuples():
        request=js(I/row.request_path);m.validate(request,'B')
        requested.append(dict(candidate_id='LMSO',path_id=row.candidate_id,source_record_id=None,population='22I_prospective_LMSO',
            formula='Li31Mn16Si16O64',polymorph='Pmn21 parent; vacancy endpoints unrelaxed',framework_id='parent_equivalence_6e1cd91494b2',
            task='B',input_status='AVAILABLE',input_provenance='CP22I verified requests and frozen cached feature/embedding outputs; CP22J qualified with limitations',
            request_file=str((I/row.request_path).relative_to(ROOT)),equilibrium_minimum_verified=False,encoder_needed=False,
            source_path_information='exact CP22J edge; 0->18 supercell translation zero, parent translation already in site18'))
    pd.DataFrame(requested).to_csv(OUT/'path_prediction_input_registry.csv',index=False)
    pd.DataFrame(features).to_csv(OUT/'legacy_A_candidate_physical_features.csv',index=False)
    dump('legacy_A_encoder_requests.json',dict(structures=encoding,target_labels_present=False,source='existing original independent endpoint pairs only'))
    dump('inference_input_failures.json',failures)
    rows=[]
    for cid in BASE:
        d=pd.DataFrame(requested);q=d[d.candidate_id.eq(cid)];ok=q[q.input_status.eq('AVAILABLE')]
        rows.append(dict(candidate_id=cid,available_paths=len(ok),unavailable_source_paths=int(q.input_status.ne('AVAILABLE').sum()),
            prediction_input_status='AVAILABLE' if len(ok) else 'UNSUPPORTED',
            explanation='verified existing path inputs; domain/model quality still separate' if len(ok) else 'No verified local path pair with a unique mover; a crystal/formula/BVEL threshold alone is insufficient',
            formula_only_prediction_generated=False))
    pd.DataFrame(rows).to_csv(OUT/'candidate_prediction_availability.csv',index=False)
    # Byte-identical helper sends its runtime caches into CP22L via its own __file__.
    (OUT/'encode_candidate.py').write_bytes((D/'encode_candidate.py').read_bytes())
    dump('input_preparation_summary.json',dict(available_paths=sum(r.get('input_status')=='AVAILABLE' for r in requested),legacy_A_paths=len(features),
        neural_endpoint_structures_to_encode=len(encoding),new_paths_generated=0,target_energies_used_as_inputs=False,
        NAMP_queries_admitted=0,unresolved_unique_movers_suppressed=len(failures),new_relaxations=0,
        prospective_LMSO_paths=4,source_28_284_population_labels_unchanged=True))
def outputs():
    return ['NAMP_structural_quarantine_manifest.csv','path_prediction_input_registry.csv','legacy_A_candidate_physical_features.csv',
        'legacy_A_encoder_requests.json','inference_input_failures.json','candidate_prediction_availability.csv','encode_candidate.py','input_preparation_summary.json']+sorted(str(p.relative_to(OUT)) for p in (OUT/'requests').glob('*.json'))
INPUTS=[OUT/'candidate_path_membership.csv',OUT/'DFT_LiNa_path_inventory.csv',K/'candidate_endpoint_geometry.csv',
    R/'Checkpoint20A/XGBoost/sources/devi2025_original_619.json',R/'Checkpoint20A/XGBoost/Checkpoint20A_XGB_Source_Audit_619.csv',
    C21/'Data/LiTraj_Path_Manifest.csv',C21/'Data/LiTraj_Physics_Features_v1.csv',I/'endpoint_manifest.csv',
    C21/'inference_inputs.py',C21/'XGBoost/edge_features.py',D/'encode_candidate.py',Path(__file__),OUT/'common.py',OUT/'portfolio.py']
if __name__=='__main__':stage('05a_prepare_target_free_inputs',INPUTS,outputs,work)
