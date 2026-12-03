"""Input/output/source provenance and actual preparation resource accounting."""
import json,sys,platform,importlib.metadata
from pathlib import Path
from datetime import datetime
import pandas as pd
from common import ROOT,OUT,F,now,sha,dump,baseline
sys.dont_write_bytecode=True
def main():
    b=baseline();stamp=now()
    files=[
      'results/ml/checkpoint18_parent_structures.json','results/ml/checkpoint18_sources/Sato2012_table_reconstruction.cif',
      'results/ml/checkpoint18_sources/Sato2012_crystallographic_evidence.json',
      'results/ml/checkpoint18_pilot_crystallographic_basis_audit.csv','results/ml/checkpoint18_proposed_magnetic_initializations.csv',
      'results/ml/checkpoint18_first_pilot_execution_brief.md','results/ml/checkpoint18_physics_protocol_charter.md',
      'results/ml/checkpoint18_sources/MAGNDATA_1_78_provenance.json','results/ml/checkpoint18_sources/scripts__ase_run_vasp.py',
      'src/transport/checkpoint18_geometry.py','src/transport/dft_provenance.py',
      'results/ml/Checkpoint21/Checkpoint21_Executive_Report.md','results/ml/Checkpoint21/Data/LiTraj_Path_Manifest.csv',
      'results/ml/Checkpoint22/22A_Dataset_Audit/Checkpoint22A_Executive_Report.md',
      'results/ml/Checkpoint22/22B_Physics_Feasibility/Checkpoint22B_Executive_Report.md',
      'results/ml/Checkpoint22/22C_RVE_Qualification/Checkpoint22C_Executive_Report.md',
      'results/ml/Checkpoint22/22D_Model_Generalization/Checkpoint22D_Executive_Report.md',
      'results/ml/Checkpoint22/22E_External_DFT_Validation/Checkpoint22E_Executive_Report.md',
      'references/checkpoint18/batch_cathode_magnetic_protocol.json','references/checkpoint18/batch_cathode_phase_SOC_protocol.json']
    files += [str((F/x).relative_to(ROOT)) for x in ['Checkpoint22F_Li2MnSiO4_Pilot_Readiness.md','pilot_input_manifest.csv','preservation_baseline.json','artifact_provenance_manifest.csv']]
    g=json.loads((OUT/'structure_preparation_summary.json').read_text());archive=Path(g['existing_archive_path'])
    files.append(str(archive.relative_to(ROOT)) if archive.is_relative_to(ROOT) else str(archive))
    attachment=Path('/Users/zhy/.codex/attachments/e0825791-8b32-422f-bb16-702dab8ea998/Pasted text.txt')
    if attachment.exists():files.append(str(attachment))
    inputs=[]
    for name in files:
        p=Path(name) if Path(name).is_absolute() else ROOT/name;assert p.exists(),name
        inputs.append(dict(path=name,sha256=sha(p),bytes=p.stat().st_size,role='read-only prior input or user brief'))
    pd.DataFrame(inputs).to_csv(OUT/'input_provenance_manifest.csv',index=False)
    http=json.loads((OUT/'retrieval_receipts.json').read_text())
    github=json.loads((OUT/'sources/QE76_retrieval_receipts.json').read_text())
    mapping={r['path']:dict(source_URL=r['URL'],retrieved_UTC=r['attempted_UTC'],scope='primary document/official catalog;not a physical result') for r in http if r['status']=='retrieved'}
    mapping.update({r['path']:dict(source_URL=r['URL'],retrieved_UTC=r['retrieved_UTC'],scope='officialQE76 version-pinned documentation;byte-verified Git blob') for r in github})
    source=[]
    for p in sorted((OUT/'sources').iterdir()):
        if p.is_file():
            rel=str(p.relative_to(OUT));v=mapping.get(rel,dict(source_URL='see record-specific URLs inside this registry',retrieved_UTC=stamp,scope='derived source/metadata registry;not original PP payload'))
            source.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,**v))
    pd.DataFrame(source).to_csv(OUT/'source_provenance_manifest.csv',index=False)
    versions={k:importlib.metadata.version(k) for k in ['numpy','pandas','scipy','pymatgen','ase','matplotlib','nbformat','nbclient','jupyter_client','ipykernel']}
    dump('execution_environment.json',dict(Python=sys.version,executable=sys.executable,platform=platform.platform(),packages=versions,
        notebook_transport='IPC',physical_environment='current macOS only;reported WSL2 is not connected',
        threads='OPENBLAS_NUM_THREADS=1',bytecode_disabled=True))
    tests=json.loads((OUT/'verification_tests.json').read_text()) if (OUT/'verification_tests.json').exists() else None
    nb=json.loads((OUT/'notebook_execution.json').read_text()) if (OUT/'notebook_execution.json').exists() else None
    prefix=json.loads((OUT/'sources/QE_candidate_UPF_header_metadata.json').read_text())
    dump('execution_attempts.json',dict(scripted_document_requests=len(http),successful_documents=sum(r['status']=='retrieved' for r in http),
       failed_document_requests=[r for r in http if r['status']!='retrieved'],
       pinned_QE_document_requests=len(github),QE_tree_inventory_requests=1,
       public_UPF_prefix_requests=len(prefix),maximum_UPF_bytes_per_request=16384,total_UPF_prefix_bytes_read=sum(r.get('bytes_read',0) for r in prefix),
       full_UPF_payloads_saved=0,attempts_scope='exact scripted and recorded GitHub requests;primary browser review is separately documented in sources/literature_web_evidence.json',
       local_environment_issue='Initial direct sysctl denied by sandbox;read-only escalation succeeded. MPI available;no authorized VASP.',
       structure_issue_resolved='Unaligned archive comparison initially differed due to source centering;one exact full-species translation/permutation now verified unchanged across both endpoints.',
       physical_execution_gate='Explicit user prohibition until separateQE protocol/PP qualification and approval;no timing job launched',
       physical_runs=0,DFT_failures=0,physical_job_restarts=0,notebook_execution=nb))
    dump('execution_summary.json',dict(checkpoint='22G',started_UTC=b['started_UTC'],finished_UTC=stamp,
       elapsed_preparation_seconds=(datetime.fromisoformat(stamp)-datetime.fromisoformat(b['started_UTC'])).total_seconds(),
       elapsed_scope='actual preparation/retrieval/review elapsed time;not activeDFT or an overnight computation',
       git_HEAD=b['git_HEAD'],DFT_jobs=0,DFT_core_hours=0,GPU_hours=0,DFT_wall_seconds=0,
       SCF_iterations=0,ionic_steps=0,queue_wait_seconds=0,completed_physical_runs=0,failed_physical_runs=0,incomplete_physical_runs=0,
       NEB_jobs=0,phonon_jobs=0,MD_KMC_jobs=0,model_fits=0,predictions=0,commits=0,pushes=0,
       overnight_window_started=False,physical_execution_approved=False,decision='NO-GO',
       notebook_executed=bool(nb and nb['executed']),verification_tests=tests['test_count'] if tests else None,
       verification_passed=tests['passed'] if tests else None,
       completed_preparation=['parent32/experimental16 prototype map','pristine128 and neutral127 IS/FS candidates',
          'exact native/replica/atom/edge maps and common archived-centering match','four existingmagnetic seeds acrossthree configurations',
          'literature/U boundaries','version-pinnedQE76 technical audit','four bounded publicPPheader inspections',
          'frozen preexecution acceptance and sequential plan','nine reports and review notebook'],
       incomplete=['fullUPF identities/test/orbital qualification and approval','actualWSL/GPU/build/memory audit',
          'pristine electronic/magnetic/U/convergence benchmark','independent IS/FS relaxation and hole localization',
          'electronic-cohort consistency and stable basin acceptance','separateNEB review'],
       next='Stop for review;no physical job until all alternativeprotocol/PP qualification and explicit user approval gates pass'))
    rows=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file() or p.name=='artifact_provenance_manifest.csv' or any(v in p.relative_to(OUT).parts for v in ['runtime','__pycache__','.ipynb_checkpoints','raw_calculations']):continue
        rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,role='CP22G evidence/preparation artifact;not physical run output'))
    pd.DataFrame(rows).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    print(json.dumps(dict(artifacts=len(rows),source_files=len(source),input_files=len(inputs),elapsed_minutes=round((datetime.fromisoformat(stamp)-datetime.fromisoformat(b['started_UTC'])).total_seconds()/60,1))))
if __name__=='__main__':main()
