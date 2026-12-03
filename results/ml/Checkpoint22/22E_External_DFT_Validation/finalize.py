"""Finalize non-circular manifests and verify preservation of all prior work."""
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
from pathlib import Path
import json,sys,platform,importlib.metadata
import pandas as pd
from preservation import ROOT,OUT,D,sha,dump,verify,initialize
sys.dont_write_bytecode=True

def main():
    baseline=initialize()
    paths={
      'results/ml/Checkpoint20A/XGBoost/sources/fpdeerr_ion_migration_neb_reference.json.gz':'original DFT energy/force/structural source;published hash checked',
      'results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_FPDeErr_DFT154.csv':'prior derived reconstruction comparison;not an independent stored source scalar',
      'results/ml/Checkpoint20B/Data/02_FPDeErr154_Review.csv':'historical quarantine context',
      'results/ml/Checkpoint20A/XGBoost/sources/devi2025_original_619.json':'original619 endpoints;no labels overwritten',
      'results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Source_Audit_619.csv':'original mover/source identities',
      'results/ml/checkpoint18_parent_structures.json':'867 archived LiTraj parent coordinates',
      'results/ml/Checkpoint21/Data/independent_endpoint_inputs_v1.json':'source-independent LiTraj endpoints and explicit images',
      'results/ml/Checkpoint21/Data/LiTraj_Structure_Manifest.csv':'original867 IDs and826 training blocking groups',
      'results/ml/Checkpoint21/Data/LiTraj_Path_Manifest.csv':'original1681 DFT/BVSE path and target contracts',
      'results/ml/Checkpoint21/Data/Cathode_Physics_Features_v1.csv':'existing61 cathode IDs;no merge',
      'results/ml/Checkpoint21/Data/BVSE_DFT_Matching_Audit.csv':'exact existing preconditioner correspondence ledger',
      'results/ml/Checkpoint21/Data/LiTraj_BVSE122k_Index_v1.csv':'separate scalar source;not an FP paired preconditioner',
      'results/ml/Checkpoint21/Hybrid/retrospective_DFT_revalidation_rank.csv':'retrospective label review only',
      'results/ml/Checkpoint21/Hybrid/prospective_geometric_acquisition_rank.csv':'new-edge target-free priority evidence',
      'results/ml/Checkpoint21/Hybrid/active_learning_protocol.md':'separate prospective and retrospective selection definitions',
      'results/ml/Checkpoint22/22D_Model_Generalization/experimental_protocol_v1.json':'frozen recipes and feature definitions',
      'results/ml/Checkpoint22/22D_Model_Generalization/input_provenance_manifest.csv':'CP22D input verification',
      'results/ml/Checkpoint22/22D_Model_Generalization/artifact_provenance_manifest.csv':'CP22D output/model verification',
      'results/ml/Checkpoint22/22D_Model_Generalization/difficult_structure_groups.csv':'held-out group errors;retrospective only',
      'results/ml/Checkpoint22/22D_Model_Generalization/generalization_stress_metrics.csv':'existing conditional stress tests',
      'results/ml/Checkpoint22/22D_Model_Generalization/calibrated_GP_intervals.csv':'existing source-domain calibration diagnosis',
      'results/ml/Checkpoint22/22D_Model_Generalization/error_complementarity.csv':'existing error dependence diagnosis',
      'results/ml/Checkpoint22/22D_Model_Generalization/model_metrics_summary.csv':'internal-domain context;not external scores',
      'results/ml/Checkpoint22/22B_Physics_Feasibility/atomic_feasibility_summary.json':'candidate rates,basins,orbits and conditional cost',
      'results/ml/Checkpoint22/22B_Physics_Feasibility/Checkpoint22B_Atomic_Mobility_Feasibility.md':'atomic evidence and scope',
      'results/ml/checkpoint18_olivine_alternative_readiness.json':'LiFePO4 comparison and SOC/cell limits',
      'results/ml/checkpoint18_sources/Hatz2021_Li3NbS4_phase_evidence.json':'Li3NbS4 experimental phase and nontransferable source barrier',
      'results/ml/checkpoint18_candidate_target_readiness_manifest.csv':'existing candidate status ledger',
      'data/raw/computational_transport/figshare_32221506_metadata.json':'original UMA source context only;not DFT labels',
      'data/raw/computational_transport/ADMA-38-e75410-s004.xlsx':'inspected existing supplement schema only;no features/labels imported',
    }
    for relative in ['results/ml/Checkpoint21/inference_inputs.py','results/ml/Checkpoint21/generate_features.py',
       'results/ml/Checkpoint21/XGBoost/edge_features.py','results/ml/Checkpoint22/22D_Model_Generalization/feature_rules.py',
       'results/ml/Checkpoint20A/XGBoost/checkpoint20a_features.py','src/models/checkpoint19_geometry.py',
       'src/transport/checkpoint18_geometry.py','src/transport/checkpoint18_tst.py','src/transport/checkpoint18_transport_ontology.py',
       'src/transport/checkpoint18_balance_graph.py']:
        paths[relative]='unchanged reused geometry/physical contract or inference-input code'
    for p in (D/'models').rglob('*'):
        if p.is_file():paths[str(p.relative_to(ROOT))]='frozen existing model state or manifest;not refitted'
    for p in [ROOT/'tests/transport'/name for name in ['test_checkpoint18_tst_kmc.py','test_checkpoint18_transport_ontology.py','test_checkpoint18_batch_periodic.py','test_checkpoint18_balance_graph.py']]:
        paths[str(p.relative_to(ROOT))]='unchanged selected synthetic numerical test classes'
    attachment=Path('/Users/zhy/.codex/attachments/95e494a8-8a78-4c28-8fdf-9d790afac005/Pasted text.txt')
    paths[str(attachment)]='user-authorized CP22E scope'
    pd.DataFrame([dict(path=name,sha256=sha(ROOT/name),bytes=(ROOT/name).stat().st_size,role=role)
                  for name,role in sorted(paths.items())]).to_csv(OUT/'input_provenance_manifest.csv',index=False)
    environment=dict(python=sys.version,executable=sys.executable,platform=platform.platform(),
        versions={name:importlib.metadata.version(name) for name in ['numpy','pandas','pymatgen','scipy','matplotlib','nbformat','nbclient','jupyter-client']})
    dump('execution_environment.json',environment)
    tests=json.loads((OUT/'verification_tests.json').read_text());assert tests['failures']==tests['errors']==0
    notebook=json.loads((OUT/'notebook_execution.json').read_text());assert notebook['errors']==0
    assert notebook['code_cells']==notebook['executed_code_cells']
    protection=verify()
    attempts=json.loads((OUT/'execution_attempts.json').read_text())
    attempts=[x for x in attempts if x.get('status')!='completed']
    attempts.append(dict(operation='final notebook execution',transport='IPC',status='completed',
         local_socket_exception_used=True,code_cells=notebook['executed_code_cells'],errors=0))
    dump('execution_attempts.json',attempts)
    artifacts=[]
    omitted={'artifact_provenance_manifest.csv','execution_summary.json'}
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and 'runtime' not in p.relative_to(OUT).parts and '__pycache__' not in p.relative_to(OUT).parts and p.name not in omitted:
            artifacts.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,
                                  role='new CP22E review/audit/reproduction artifact'))
    pd.DataFrame(artifacts).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    # Replay every new artifact digest; this is not merely recording it.
    assert all(sha(ROOT/r['path'])==r['sha256'] for r in artifacts)
    finished=datetime.now(timezone.utc);started=datetime.fromisoformat(baseline['started_UTC'])
    summary=dict(status='bounded audit completed;strict external evaluation and physical target qualification remain NO-GO',
        started_UTC=started.isoformat(),completed_UTC=finished.isoformat(),
        started_local=started.astimezone(ZoneInfo('America/Chicago')).isoformat(),
        completed_local=finished.astimezone(ZoneInfo('America/Chicago')).isoformat(),
        measured_wall_elapsed_seconds=(finished-started).total_seconds(),
        timing_scope='from fresh preservation-baseline completion to final verification;includes analysis and blocked notebook attempts;not a CPU or DFT cost estimate',
        git_HEAD=baseline['git_HEAD'],initial_status_before_first_22E_file='clean',
        preservation_baseline_status=baseline['initial_worktree'],prior_files_preserved=protection['protected_files'],
        prior_manifest_checks=baseline['verified_manifest_checks'],changed_prior_files=0,
        historical_HEAD_assertions_called=False,tests=tests,notebook=notebook,
        scientific_counts=json.loads((OUT/'qualification_summary.json').read_text()),
        input_manifest_rows=len(paths),artifact_manifest_rows=len(artifacts),
        input_manifest_sha256=sha(OUT/'input_provenance_manifest.csv'),
        artifact_manifest_sha256=sha(OUT/'artifact_provenance_manifest.csv'),
        artifact_manifest_self_exclusions=sorted(omitted),
        new_model_fits=0,new_inference_predictions=0,additional_dataset_downloads=0,
        physical_DFT_NEB_MD_KMC_runs=0,commit_or_push=False,ready_for_user_review=True)
    dump('execution_summary.json',summary)
    print(json.dumps({k:v for k,v in summary.items() if k not in ['scientific_counts','tests','notebook']},indent=2))

if __name__=='__main__':main()
