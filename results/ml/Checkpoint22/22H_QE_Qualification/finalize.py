"""Final source,input,payload and review-artifact hashes plus actual work time."""
import sys,json,platform,importlib.metadata
from pathlib import Path
from datetime import datetime
import pandas as pd
from common import ROOT,OUT,G,now,sha,dump,baseline
sys.dont_write_bytecode=True
def main():
    b=baseline();stamp=now()
    prior=['Checkpoint22G_Executive_Report.md','Checkpoint22G_DFT_Environment_and_Resource_Audit.md',
      'Checkpoint22G_Literature_and_Phase_Protocol.md','QE_pseudopotential_candidate_registry.csv',
      'convergence_acceptance_specification.json','frozen_DFT_protocol.json','kpoint_convergence_candidates.csv',
      'magnetic_seed_registry.csv','QE_magnetic_type_mapping.csv','structures/mp559240_parent32_unrelaxed.json',
      'sources/PSlibrary_li.html','sources/PSlibrary_si.html','sources/QE76_PW__Doc__INPUT_PW.def',
      'sources/QE76_Doc__Hubbard_input.tex','sources/QE76_README_GPU.md','sources/QE76_retrieval_receipts.json',
      'preservation_baseline.json','artifact_provenance_manifest.csv']
    paths=[str((G/p).relative_to(ROOT)) for p in prior]
    paths += ['tests/transport/test_checkpoint18_batch_periodic.py','tests/transport/test_checkpoint18_identifiers.py',
      'src/transport/checkpoint18_geometry.py','results/ml/checkpoint18_mp_linkage_audit.py']
    attachment=Path('/Users/zhy/.codex/attachments/f431b40f-53c4-47e8-8d17-8c5c8e9e3b7b/Pasted text.txt')
    if attachment.exists():paths.append(str(attachment))
    inputs=[]
    for name in paths:
        p=Path(name) if Path(name).is_absolute() else ROOT/name;assert p.is_file(),name
        inputs.append(dict(path=name,sha256=sha(p),bytes=p.stat().st_size,role='read-only prior input/test or user brief'))
    pd.DataFrame(inputs).to_csv(OUT/'input_provenance_manifest.csv',index=False)
    receipts=json.loads((OUT/'retrieval_receipts.json').read_text())
    mapping={r['path']:r for r in receipts if r['status']=='retrieved'}
    source=[]
    for p in sorted((OUT/'sources').iterdir()):
        if not p.is_file():continue
        r=mapping.get(str(p.relative_to(OUT)),{})
        source.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,
          URL=r.get('URL','record-specific URLs inside registry'),retrieved_UTC=r.get('attempted_UTC',stamp),
          scope='publicsource/metadata evidence;not a physical result or blanket ghostfree guarantee'))
    pd.DataFrame(source).to_csv(OUT/'source_provenance_manifest.csv',index=False)
    payload=[]
    for p in sorted((OUT/'local_upf_cache').rglob('*.UPF')):
        payload.append(dict(path=str(p.resolve()),sha256=sha(p),bytes=p.stat().st_size,ignored_local_payload=True,
          license_provenance='license_provenance_registry.csv',payload_in_git=False))
    pd.DataFrame(payload).to_csv(OUT/'local_payload_provenance_manifest.csv',index=False)
    # Distinguish fileidentity quartets from cutoff policies.
    members=pd.read_csv(OUT/'coherent_PP_set_members.csv');fingerprints=[]
    for sid,g in members.groupby('set_id'):
        identity=g.sort_values('element')[['element','full_sha256']].to_dict('records')
        policy=g.sort_values('element')[['element','recommended_or_proposed_wfc_Ry','recommended_or_proposed_rho_Ry','cutoff_evidence']].to_dict('records')
        h=lambda obj:__import__('hashlib').sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        fingerprints.append(dict(set_id=sid,PP_identity_quartet_sha256=h(identity),cutoff_policy_sha256=h(policy)))
    pd.DataFrame(fingerprints).to_csv(OUT/'PP_set_fingerprint_registry.csv',index=False)
    versions={k:importlib.metadata.version(k) for k in ['numpy','pandas','scipy','pymatgen','matplotlib','nbformat','nbclient','jupyter_client','ipykernel']}
    dump('execution_environment.json',dict(Python=sys.version,executable=sys.executable,packages=versions,
        scope='Python review/source audit environment only;not actualWSL hardware',notebook_transport='IPC',
        WSL_probe_performed=False,remote_connections=0,physical_or_GPU_benchmarks=0))
    tests=json.loads((OUT/'verification_tests.json').read_text()) if (OUT/'verification_tests.json').exists() else None
    nb=json.loads((OUT/'notebook_execution.json').read_text()) if (OUT/'notebook_execution.json').exists() else None
    recovery=json.loads((OUT/'SSSP_exact_member_recovery.json').read_text())
    env=json.loads((OUT/'QE_build_manifest.json').read_text())
    dump('execution_attempts.json',dict(recorded_public_HTTP_requests=len(receipts),retained_successful_responses=sum(r['status']=='retrieved' for r in receipts),
      failed_requests=[r for r in receipts if r['status']!='retrieved'],
      canonical_archive_stream_requests=1,canonical_archive_compressed_bytes=recovery['compressed_bytes_read'],
      canonical_archive_stored=False,canonical_members_retained=2,
      duplicate_URL_transfers='receipt cache prevents repeat transfer;some discovery links appeared repeatedly butwere cached',
      same_name_identity_issue='Official currentSi/O files fail pinnedSSSP MD5;canonical exactcopies recovered without relabeling currentfiles',
      legacy_format_issue='GBRV files use legacy multi-rootUPF1;parsed with explicit v1 schema,not falsely rejected as corrupt XML2',
      verification_issue_resolved='Firstqualification verification rejected valid PBEshorthand/legacy component aliases because thecheck requiredPBX/PBC only. Parser broadened to documented PBE name/components with negativePBEsol/LDA tests;fullpayloads unchanged.',
      browser_review_scope='Primary author/official-library pages, SSSP archive, original PSLibrary/GBRV/SSSP publications, and NVIDIA architecture/release notes; browser reads are separate from scripted file requests',
      review_equation_issue_resolved='Literal LaTeX restored in the notebook generator for Hubbard energy and plane-wave scaling; executed notebook and regression check verify no escaped control characters remain.',
      WSL_status='postponedbyuser;no localMac re-probe or remote substitution',notebook_execution=nb,
      physical_calculations=0,atomic_tests=0,software_installations=0,remote_connections=0,models=0))
    dump('execution_summary.json',dict(checkpoint='22H',git_HEAD=b['git_HEAD'],started_UTC=b['started_UTC'],finished_UTC=stamp,
      elapsed_source_and_preparation_seconds=(datetime.fromisoformat(stamp)-datetime.fromisoformat(b['started_UTC'])).total_seconds(),
      elapsed_scope='actual source/qualification/review work,not physicalcompute or an overnight allocation',
      status='CONDITIONAL',complete_PP_file_instances=len(payload),complete_set_policies=5,unique_PP_identity_quartets=4,
      WSL_diagnostic_received=env['received'],WSL_verification_status=env['status'],WSL_postponed_by_user=True,
      all_original_four_full_PP_identities_verified=True,source_SSSP_exactidentity_verified=True,
      exact_per_file_ghostfree_certificates=0,Li2MnSiO4_convergence_results=0,
      physical_calculations=0,SCF_jobs=0,atomic_DFT_tests=0,relaxation_jobs=0,NEB_jobs=0,phonon_jobs=0,MD_KMC_jobs=0,
      GPU_benchmarks=0,model_fits=0,predictions=0,software_installs=0,commits=0,pushes=0,
      notebook_executed=bool(nb and nb['executed']),qualification_checks=tests['test_count'] if tests else None,
      checks_passed=tests['passed'] if tests else None,existing_tests=tests['inherited_existing_tests'] if tests else None,
      source_retrieval_attempts='execution_attempts.json',payload_registry='local_payload_provenance_manifest.csv',
      complete=['fullGPLUPF identities/staticcontents/license/provenance','canonicalSSSP sourcechecksum recovery',
        'fivecoherentpolicy comparisons','Mn3d staticprojector compatibility','conditionalresource algebra',
        'frozenprotocol recommendation','safeWSL collector/importer','eightreports andexecutednotebook'],
      pending=['actualWSL QEbinary/version/build/hash andsource-to-binary correspondence',
        'actualGPU/driver/CUDA/nativecode/PTX,host/GPUmemory,MPI,storage',
        'exactfile-specific ghosttest energywindow andoxide/+U transferability limits',
        'materialconvergence and timing onlyafter separateauthorization','explicitbounded32atom benchmark review/approval'],
      next='Stop forreview;ingestfullWSL diagnostic tomorrow without automaticphysical authorization'))
    artifacts=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file() or p.name=='artifact_provenance_manifest.csv' or any(x in p.relative_to(OUT).parts for x in ['local_upf_cache','runtime','__pycache__','.ipynb_checkpoints']):continue
        artifacts.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,
            scope='reviewable qualification artifact;PP payloads are in separateignoredmanifest'))
    pd.DataFrame(artifacts).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    print(json.dumps(dict(artifacts=len(artifacts),source_files=len(source),ignored_PP_files=len(payload),elapsed_minutes=round((datetime.fromisoformat(stamp)-datetime.fromisoformat(b['started_UTC'])).total_seconds()/60,1))))
if __name__=='__main__':main()
