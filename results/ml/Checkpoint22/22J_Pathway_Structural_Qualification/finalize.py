"""Read-only source inventory, preservation and CP22J review provenance."""
import sys, json, platform, importlib.metadata
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import nbformat
from cp22j_common import *
environment()

def context_inventory():
    paths=[ROOT/'Checkpoint18_Complete_Network_Preparation.ipynb',
        R/'checkpoint18_candidate_mp559240_target_readiness.md',
        R/'checkpoint18_idpp_input_preparation.py',
        R/'checkpoint19_model_selection_report.md',
        ROOT/'Ionic_Mobility_XGBoost.ipynb',ROOT/'Checkpoint20A_XGBoost_Investigation.ipynb',
        R/'Checkpoint20B/Checkpoint20B_Executive_Report.md',
        R/'Checkpoint20B/Checkpoint20B_Integrated_Analysis.ipynb',
        R/'Checkpoint21/Checkpoint21_Executive_Report.md',
        R/'Checkpoint21/Checkpoint21_Integrated_Analysis.ipynb']
    for directory in sorted(OUT.parent.iterdir()):
        if directory.is_dir() and directory.name[:3] in [f'22{c}' for c in 'ABCDEFGHI']:
            paths+=sorted(directory.glob('*Executive_Report.md'))
            paths+=sorted(directory.glob('*.ipynb'))
    paths+= [I/'checkpoint22i_prospective_screening.py',G/'checkpoint22g_electronic_qualification.py']
    rows=[]
    for p in dict.fromkeys(paths):
        if not p.exists():continue
        source=p.read_text()
        if p.suffix=='.ipynb':
            nb=nbformat.reads(source,as_version=4)
            narrative='\n'.join(c.source for c in nb.cells if c.cell_type=='markdown')
            headings=[line for line in narrative.splitlines() if line.startswith('#')]
            row=dict(kind='notebook narrative; code cells not executed',cell_count=len(nb.cells),
                markdown_characters=len(narrative),headings=json.dumps(headings,ensure_ascii=False),
                narrative_excerpt=narrative[:1400])
        else:
            headings=[line for line in source.splitlines() if line.startswith('#')]
            row=dict(kind='source code inspected, not executed' if p.suffix=='.py' else 'historical report inspected',
                cell_count='',markdown_characters='',headings=json.dumps(headings[:20],ensure_ascii=False),
                narrative_excerpt=source[:1400])
        rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,
            use='Historical scope, provenance and preparation context; no prior checkpoint main executed',**row))
    pd.DataFrame(rows).to_csv(OUT/'checkpoint_context_inventory.csv',index=False)
    return rows

def source_registry(context):
    sources={}
    def add(p,role):
        p=Path(p)
        assert p.is_file(),p
        key=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)
        if key not in sources:sources[key]=dict(path=key,sha256=sha(p),bytes=p.stat().st_size,role=role)
        else:sources[key]['role']+='; '+role
    for row in pd.read_csv(OUT/'structural_source_registry.csv').itertuples():
        add(ROOT/row.path,'Exact endpoint/initializer structural input')
    for base,names,role in [
        (G,['structures/mp559240_parent32_unrelaxed.json','structures/mp559240_pristine128_unrelaxed.json',
            'supercell_site_mapping.csv','initial_final_endpoint_mapping.csv'],'Independent source-cell/site provenance'),
        (I,['endpoint_manifest.csv','periodic_edge_crosswalk.csv','endpoint_atom_identity_registry.csv',
            'path_image_resolution.json','candidate_physical_features.csv','candidate_symmetry_expanded_edges.csv',
            'network_acquisition_value.csv','DFT_acquisition_priority_queue.csv'],'Frozen CP22I contract; compared after independent geometry'),
        (F,['pilot_six_orbit_evidence_index.csv'],'Six-orbit evidence identity cross-check'),
        (H,['QE_build_manifest.json'],'Archived environment-status evidence only; no current hardware/build inspection'),
        (R,['checkpoint18_parent_structures.json','checkpoint18_missing_path_input_proposal_manifest.csv',
            'checkpoint18_IDPP_initializer_manifest.csv','checkpoint18_source_cell_vacancy_events.csv',
            'checkpoint18_source_cell_vacancy_states.csv'],'Historical geometric proposals and source-cell event provenance'),
        (ROOT,['tests/transport/test_checkpoint18_batch_periodic.py','tests/transport/test_checkpoint18_identifiers.py'],
            'Existing read-only geometric regression tests')]:
        for name in names:add(base/name,role)
    for row in context:add(ROOT/row['path'],row['use'])
    brief=Path('/Users/zhy/.codex/attachments/c798385d-dd84-4338-8f93-d9ccb0f264f8/Pasted text.txt')
    if brief.exists():add(brief,'Original user CP22I screening plan; prior user-approved image resolution separately retained in CP22I')
    pd.DataFrame(sorted(sources.values(),key=lambda r:r['path'])).to_csv(OUT/'source_provenance_manifest.csv',index=False)
    return list(sources.values())

def run():
    context=context_inventory();sources=source_registry(context);b=baseline();end=now()
    dt=(datetime.fromisoformat(end)-datetime.fromisoformat(b['started_UTC'])).total_seconds()
    geom=js(OUT/'geometry_audit_execution.json');decision=js(OUT/'qualification_decision.json')
    execution=js(OUT/'notebook_execution.json') if (OUT/'notebook_execution.json').exists() else {'executed':False}
    tests=js(OUT/'verification_tests.json') if (OUT/'verification_tests.json').exists() else {'status':'pending first verification'}
    dependencies={name:importlib.metadata.version(name) for name in
        ['numpy','pandas','scipy','pymatgen','spglib','ase','matplotlib','nbformat','nbclient']}
    dump('development_environment.json',dict(python=sys.version,platform=platform.platform(),
        executable=sys.executable,packages=dependencies,scope='Existing Mac development environment only',
        WSL2_or_QE_probed=False,software_installations=0))
    preserved=preserve()
    dump('execution_summary.json',dict(checkpoint='22J',started_UTC=b['started_UTC'],finished_UTC=end,
        user_timezone='America/Chicago',started_local=datetime.fromisoformat(b['started_UTC']).astimezone(ZoneInfo('America/Chicago')).isoformat(),
        finished_local=datetime.fromisoformat(end).astimezone(ZoneInfo('America/Chicago')).isoformat(),
        actual_elapsed_wall_seconds=dt,actual_elapsed_wall_minutes=dt/60,
        time_definition='Elapsed wall time from the fresh CP22J preservation baseline through the latest finalization; includes analysis, writing, figure review and tests, not CPU time or person-hours.',
        latest_geometry_audit_seconds=geom['seconds'],latest_geometry_peak_RSS_bytes=geom['process_peak_RSS_bytes'],
        candidates=4,endpoint_structure_copies=8,existing_trajectory_images_inspected=56,complete_pair_matrices_cross_validated=64,
        unique_input_count_note='Eight exact screened endpoints plus 56 stored trajectory frames, including repeated endpoint geometry; not 64 independent material samples.',
        maximum_periodic_distance_difference_A=geom['maximum_PBC_reference_difference_A'],
        sources_registered=len(sources),historical_context_files_inspected=len(context),
        model_fits=0,model_inference=0,physical_calculations=0,new_intermediate_generation=0,optimizer_calls=0,
        additional_dataset_downloads=0,software_installations=0,WSL_configuration_or_remote_access=False,
        Git_commits=0,Git_pushes=0,prior_checkpoint_main_execution=False,
        notebook=execution,tests=tests,status_counts=decision['status_counts'],
        protected_prior_files=preserved['protected_files'],prior_file_changes=0,HEAD_unchanged=preserved['HEAD_unchanged'],
        physical_calculation_authorized=False,
        pending=['Accepted defect endpoint minima and energies/forces','Consistent electronic/magnetic/polaron branch',
            'Accepted transition states and converged paths','Justified relaxed-structure symmetry/image maps',
            'Separate CP22H environment/protocol qualification and user authorization'],
        completion='Review-ready structural qualification; stop for review; no physical calculations authorized'))
    # The manifest excludes itself (no circular self-hash), runtime caches and bytecode.
    rows=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file() or any(x in ['runtime','__pycache__','.ipynb_checkpoints'] for x in p.relative_to(OUT).parts):continue
        if p.name=='artifact_provenance_manifest.csv':continue
        rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,
            artifact_type=p.suffix.lstrip('.') or 'configuration'))
    pd.DataFrame(rows).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    print(json.dumps(dict(sources=len(sources),context=len(context),artifacts=len(rows),
        elapsed_minutes=round(dt/60,2),preserved_files=preserved['protected_files'],
        notebook_executed=execution['executed'],tests=tests.get('passed','pending'))))

if __name__=='__main__':run()
