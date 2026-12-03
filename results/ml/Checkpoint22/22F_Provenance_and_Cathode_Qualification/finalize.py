"""CP22F source/input/artifact manifests and honest execution accounting.

Manifests exclude their own content hashes to avoid circular self-reference.
Run again after notebook execution/verification to capture final artifacts.
"""
import sys,json,subprocess,platform,importlib.metadata
from pathlib import Path
from datetime import datetime,timezone
import pandas as pd
from preservation import ROOT,OUT,E,sha,dump
sys.dont_write_bytecode=True

def main():
    http=json.loads((OUT/'http_retrieval_receipts.json').read_text())
    gh=json.loads((OUT/'sources/github_retrieval_receipts.json').read_text())
    bypath={r['local_path']:dict(URL=r['requested_URL'],retrieved_UTC=r['attempted_UTC'],
             source_kind=r['source_kind'],evidence_level='public document/metadata;not per-run original DFT inputs')
            for r in http if r['status'] in ['retrieved','cached']}
    bypath.update({r['local_path']:dict(URL=r['source_url'],retrieved_UTC=r['retrieved_UTC'],source_kind=r['source_kind'],
            evidence_level='pinned official repository bytes;original generator code not executed') for r in gh})
    prefix=json.loads((OUT/'deposit_header_retrieval.json').read_text())
    bypath['sources/Figshare_v2_recovered_root_metadata.json']=dict(URL=prefix['requested_URL'],retrieved_UTC=prefix['attempted_UTC'],
          source_kind='bounded gzip metadata prefix',evidence_level='leading metadata only;full deposit payload not independently verified')
    snapshot=json.loads((OUT/'sources/FPDeErr_upstream_snapshot.json').read_text())
    bypath['sources/FPDeErr_repository_tree.json']=dict(URL='https://api.github.com/repos/mogroupumd/FP-DeErr/git/trees/main?recursive=1',
        retrieved_UTC=snapshot['observed_UTC'],source_kind='complete recursive repository inventory',evidence_level='current main;commit/tree are recorded separately')
    bypath['sources/FPDeErr_upstream_snapshot.json']=dict(URL=snapshot['branch_URL'],retrieved_UTC=snapshot['observed_UTC'],
        source_kind='compact branch/release snapshot',evidence_level='commit/tree/date and empty release inventory;unnecessary personal API fields not retained')
    rows=[]
    for p in sorted((OUT/'sources').iterdir()):
        if not p.is_file():continue
        rel=str(p.relative_to(OUT));r=bypath.get(rel,dict(URL='',retrieved_UTC='',source_kind='retrieval or review registry',evidence_level='derived audit metadata'))
        rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,**r))
    pd.DataFrame(rows).to_csv(OUT/'source_provenance_manifest.csv',index=False)
    names=[
      'results/ml/Checkpoint20A/XGBoost/sources/fpdeerr_ion_migration_neb_reference.json.gz',
      'results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_FPDeErr_DFT154.csv',
      'results/ml/checkpoint18_parent_structures.json','results/ml/checkpoint18_first_pilot_execution_brief.md',
      'results/ml/checkpoint18_calculation_manifest.csv','results/ml/checkpoint18_proposed_magnetic_initializations.csv',
      'results/ml/checkpoint18_parent_structure_crosswalk.csv','results/ml/checkpoint18_pilot_crystallographic_basis_audit.csv',
      'results/ml/checkpoint18_experimental_phase_match.csv','results/ml/checkpoint18_sources/Sato2012_table_reconstruction.cif',
      'results/ml/Checkpoint21/Data/LiTraj_Structure_Manifest.csv','results/ml/Checkpoint21/Data/LiTraj_Path_Manifest.csv',
      'results/ml/Checkpoint21/Hybrid/prospective_geometric_acquisition_rank.csv',
      'results/ml/Checkpoint21/Hybrid/retrospective_DFT_revalidation_rank.csv',
      'results/ml/Checkpoint22/22D_Model_Generalization/difficult_structure_groups.csv']
    enames=['Checkpoint22E_Executive_Report.md','Checkpoint22E_FPDeErr_Source_Qualification.md',
      'Checkpoint22E_Cross_Source_Linkage.md','Checkpoint22E_Cathode_Role_Assessment.md',
      'Checkpoint22E_Ionic_Mobility_Readiness.md','Checkpoint22E_DFT_Acquisition_Priorities.md',
      'conditional_Li_metadata_recovery_population.csv','conditional_Li_source_population.csv',
      'pathway_admission_registry.csv','source_protocol_registry.csv','parent_path_duplicate_registry.csv',
      'path_integrity_audit.csv','post_target_winding_diagnostics.csv','exact_cross_source_matching.csv',
      'cathode_role_registry.csv','material_phase_diagnostics.csv','minimum_mobility_calculation_queue.csv',
      'microstructure_linkage_readiness_registry.csv','preservation_baseline.json',
      'input_provenance_manifest.csv','artifact_provenance_manifest.csv']
    names += [str((E/n).relative_to(ROOT)) for n in enames]
    names += [f'results/ml/Checkpoint22/22B_Physics_Feasibility/{n}' for n in ['atomic_source_path_audit.csv','atomic_orbit_requirements.csv','atomic_feasibility_summary.json']]
    names += ['src/transport/checkpoint18_geometry.py']
    inputs=[]
    for name in names:
        p=ROOT/name;assert p.is_file(),name
        inputs.append(dict(path=name,sha256=sha(p),bytes=p.stat().st_size,role='preserved prior input;never modified'))
    temp=Path('/tmp/checkpoint17_nebDFT2k.zip')
    if temp.exists():inputs.append(dict(path=str(temp),sha256=sha(temp),bytes=temp.stat().st_size,
       role='reused existing temporary source archive;two selected members verified;not copied or downloaded'))
    pd.DataFrame(inputs).to_csv(OUT/'input_provenance_manifest.csv',index=False)
    base=json.loads((OUT/'preservation_baseline.json').read_text());now=datetime.now(timezone.utc)
    tests=json.loads((OUT/'verification_tests.json').read_text()) if (OUT/'verification_tests.json').exists() else None
    execution=json.loads((OUT/'notebook_execution.json').read_text()) if (OUT/'notebook_execution.json').exists() else None
    env={name:importlib.metadata.version(name) for name in ['numpy','pandas','scipy','pymatgen','ase','matplotlib','nbformat','nbclient','jupyter_client','ipykernel']}
    dump('execution_environment.json',dict(Python=sys.version,executable=sys.executable,platform=platform.platform(),packages=env,
       threads='OPENBLAS_NUM_THREADS=1',bytecode='PYTHONDONTWRITEBYTECODE=1',notebook_transport='IPC',
       runtime_location=str(OUT/'runtime'),downloaded_generator_notebooks_executed=False))
    fails=[dict(kind=r['source_kind'],URL=r['requested_URL'],error_type=r.get('error_type'),error=r.get('error')) for r in http if r['status']=='failed']
    dump('execution_attempts.json',dict(scripted_HTTP_attempts=len(http),unique_scripted_URLs=len(set(r['requested_URL'] for r in http)),
       scripted_HTTP_successes=sum(r['status'] in ['retrieved','cached'] for r in http),
       initial_environment_DNS_failures=sum('nodename nor servname' in r.get('error','') for r in http),
       retry_policy='one retry only for initial sandbox DNS failures after approved public-network access;genuine HTTP/timeouts not retried',
       failed_scripted_requests=fails,pinned_GitHub_file_requests=6,GitHub_tree_branch_release_requests=3,
       bounded_deposit_prefix_requests=1,bounded_compressed_bytes=16384,
       count_scope='Exact scripted/tool retrieval accounting;additional browser primary-page/search reviews are recorded separately in source_review_notes.json,not falsely counted as HTTP file transfers',
       notebook_execution=execution,PDF_parsing_note='Poppler font-weight warnings on Jun2022;extracted title/DOI checked;LiVOPO4 Table1 rendered and inspected',
       upstream_byte_note='Two notebooks had connector-added final newline;removed it and verified original Git blob SHA1 for all six files',
       operations_not_performed=['model training/refit','external predictions','DFT/NEB/phonon','MD/KMC','author contact','git commit/push']))
    dump('execution_summary.json',dict(started_UTC=base['started_UTC'],finished_UTC=now.isoformat(),
       elapsed_seconds=(now-datetime.fromisoformat(base['started_UTC'])).total_seconds(),
       elapsed_scope='actual wall-clock preparation/retrieval/review time,not compute allocation',
       git_HEAD=base['git_HEAD'],checkpoint='22F',scripted_HTTP_attempts=len(http),
       retrieval_attempt_registry='execution_attempts.json',notebook_executed=bool(execution and execution['executed']),
       verification_test_count=tests['test_count'] if tests else None,verification_passed=tests['passed'] if tests else None,
       fully_recovered93=0,strict_external_admitted=0,conditional_external_admitted=0,exact_cathode_phases=0,
       model_trainings=0,model_refits=0,predictions=0,physical_simulation_jobs=0,contacts_sent=0,commits=0,pushes=0,
       incomplete=['Original93 parent/edge/reference-run inputs and convergence histories not recovered',
         'All11 possible overlaps lack exact identity/independence clearance',
         'Eight literature leads lack exact source-phase/defect/SOC cathode correspondence',
         'Li2MnSiO4 electronic states,independent stable endpoints,verified saddle/spectra/rates absent',
         'No matched atomic-to-microstructure specimen or qualified RVE'],
       next_action='Stop for review;unsent author draft and staged physical-input specification available'))
    excluded={'artifact_provenance_manifest.csv'}
    artifacts=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file() or p.name in excluded or any(x in p.relative_to(OUT).parts for x in ['runtime','__pycache__','.ipynb_checkpoints']):continue
        artifacts.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,
            kind='source evidence' if 'sources' in p.relative_to(OUT).parts else 'CP22F audit/preparation artifact'))
    pd.DataFrame(artifacts).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    print(json.dumps(dict(artifacts=len(artifacts),source_files=len(rows),prior_inputs=len(inputs),elapsed_minutes=round((now-datetime.fromisoformat(base['started_UTC'])).total_seconds()/60,1))))
if __name__=='__main__':main()
