"""Verify review outputs and preservation; never train or alter prior artifacts."""
from pathlib import Path
from datetime import datetime,timezone
import ast,json,sys,subprocess,gzip
import numpy as np
import pandas as pd
import nbformat
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];sys.path[:0]=[str(ROOT),str(HERE)]
from checkpoint20a_preflight import verify,sha,SOURCE

def main():
    old=verify();required=['Checkpoint20A_XGB_Current_Model_Audit.md','Checkpoint20A_XGB_Error_Analysis.md',
       'Checkpoint20A_XGB_Feature_Registry.csv','Checkpoint20A_XGB_Feature_Block_Ablation.csv','Checkpoint20A_XGB_Algorithm_Comparison.csv',
       'Checkpoint20A_XGB_Specialized_Task_Design.md','Checkpoint20A_XGB_Validation_Protocol.md','Checkpoint20A_XGB_Improvement_Recommendations.md']
    for name in required:assert (HERE/name).stat().st_size>100
    for path in HERE.glob('*.py'):ast.parse(path.read_text())
    from checkpoint20a_training import FIT_CALLS
    assert FIT_CALLS==0
    tests=json.loads((HERE/'Checkpoint20A_XGB_Test_Results.json').read_text())
    assert tests['status']=='passed' and tests['tests']==14 and tests['failures']==tests['errors']==tests['new_estimator_fit_calls']==0
    for name,digest in tests['source_sha256'].items():assert sha(HERE/name)==digest,name
    protocol=json.loads((HERE/'Checkpoint20A_XGB_Controlled_Protocol.json').read_text())
    if 'metadata_revision' in protocol:
        before=pd.read_csv(HERE/'Checkpoint20A_XGB_Feature_Registry_v1.csv')
        after=pd.read_csv(HERE/'Checkpoint20A_XGB_Feature_Registry.csv')
        pd.testing.assert_frame_equal(before.drop(columns='physical_interpretation'),after.drop(columns='physical_interpretation'))
        old_protocol=json.loads((HERE/'Checkpoint20A_XGB_Controlled_Protocol_v1.json').read_text())
        scientific=lambda m:{k:v for k,v in m.items() if k not in {'metadata_revision','registry_sha256'}}
        assert scientific(protocol)==scientific(old_protocol)
    for file,key in [('Checkpoint20A_XGB_Endpoint_Features_71.csv','dataset_sha256'),('Checkpoint20A_XGB_Feature_Registry.csv','registry_sha256'),('Checkpoint20A_XGB_Source_Audit_619.csv','source_roster_sha256')]:assert sha(HERE/file)==protocol[key]
    frame=pd.read_csv(HERE/'Checkpoint20A_XGB_Endpoint_Features_71.csv');canonical=pd.read_csv(ROOT/'results/ml/checkpoint19_modeling_dataset.csv')
    pd.testing.assert_frame_equal(frame[['source_record_id','connected_group','cp4_threefold_fold','migration_barrier_eV']],canonical[['source_record_id','connected_group','cp4_threefold_fold','migration_barrier_eV']])
    registry=pd.read_csv(HERE/'Checkpoint20A_XGB_Feature_Registry.csv');assert len(registry)==35
    assert registry.feature_name.is_unique and not registry.NEB_TS_required.any()
    planned=pd.read_csv(HERE/'Checkpoint20A_XGB_Algorithm_Comparison.csv');assert planned[planned.status=='planned_not_trained'].mae_eV.isna().all()
    assert len(protocol['recipes'])==10 and len(protocol['feature_blocks'])==9
    ledger=pd.read_csv(HERE/'Checkpoint20A_XGB_Curated_Database_v2.csv');assert len(ledger)==773 and not ledger.cross_source_pooled_training_eligible.any()
    assert ledger.source_record_id.is_unique
    source=json.loads(SOURCE.read_text());original={f"Devi2025:{x['jid']}":x['target'] for x in source}
    for row in ledger[ledger.source=='Devi2025_literature'].itertuples():assert row.target_eV==original[row.source_record_id]
    assert sha(HERE/'sources/fpdeerr_ion_migration_neb_reference.json.gz')=='e211dc4a88fe5739218d6b1e47404624225c5a0d787f4dcce3ef61a5574087c4'
    assert sha(HERE/'sources/devi2025_original_619.json')=='fe8347abbbdb6d941805f645b7d5651eb919ecd3649c12f44535b948a737d8cd'
    crosswalk=pd.read_csv(HERE/'Checkpoint20A_XGB_New_Source_Crosswalk.csv');assert not crosswalk.path_identity_verified.any()
    exclusions=pd.read_csv(HERE/'Checkpoint20A_XGB_Cathode_Exclusion_Manifest.csv');assert len(exclusions)==6190
    assert not exclusions[exclusions.exclude_from_broad_training].eligible_if_not_excluded.any()
    notebook=ROOT/'Checkpoint20A_XGBoost_Investigation.ipynb';nb=nbformat.read(notebook,as_version=4);nbformat.validate(nb)
    execution=json.loads((HERE/'Checkpoint20A_XGB_Notebook_Execution.json').read_text())
    assert execution['status']=='passed' and sha(notebook)==execution['notebook_sha256'] and execution['new_model_fits']==0
    for cell in nb.cells:
        if cell.cell_type=='code':assert cell.execution_count is not None and not any(o.output_type=='error' for o in cell.outputs)
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==old['git_HEAD']
    verify()
    record=dict(status='PREPARED_FOR_NEXT_CONTROLLED_TRAINING_WITH_DATA_GATES',decision='D: independent verified data required before improvement can be claimed',
      current_CP19_unchanged=True,preserved_project_inputs=len(old['files']),preexisting_CP19_bundle_difference=old['CP19_historical_bundle_differences_at_start'],
      tests_passed=14,fresh_notebook_execution=True,new_model_fits=0,new_hyperparameter_selection_runs=0,
      endpoint_paths=71,primary_cathode_paths=61,primary_connected_groups=10,registered_predictor_candidates=35,
      planned_recipes=10,planned_feature_blocks=9,
      staged_source_path_records=773,new_DFT_reference_paths=154,new_pooled_training_paths_admitted=0,original_barrier_labels_changed=0,
      broad_scope_mover_gate_passes=468,broad_feature_generation_executed=False,
      current_scope='Preparation plus user-authorized, source-separated database expansion; no new model comparisons.',
      limitations=['No measured XGBoost2 improvement.','Detailed DFT protocol and target-direction alignment incomplete.','New154 source roles, orientation and duplicate/path correspondence require review.','Published neural performance is a literature reference; matched grouped project benchmark pending.'],
      finished_UTC=datetime.now(timezone.utc).isoformat(),no_commit_push=True)
    (HERE/'Checkpoint20A_XGB_Final_Verification.json').write_text(json.dumps(record,indent=2)+'\n')
    excluded={'Checkpoint20A_XGB_Artifact_Manifest.json'}
    files={str(p.relative_to(ROOT)):sha(p) for p in sorted(HERE.rglob('*')) if p.is_file() and '__pycache__' not in str(p) and p.name not in excluded}
    files[str(notebook.relative_to(ROOT))]=sha(notebook)
    (HERE/'Checkpoint20A_XGB_Artifact_Manifest.json').write_text(json.dumps(dict(status=record['status'],files=files),indent=2)+'\n')
    print(json.dumps(record,indent=2))

if __name__=='__main__':main()
