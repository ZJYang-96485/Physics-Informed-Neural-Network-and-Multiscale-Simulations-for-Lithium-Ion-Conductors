"""Read-only preservation audits plus immutable delivery inventory and log."""
from pathlib import Path
from datetime import datetime,timezone
import os,sys,json,ast,hashlib,subprocess,re
import pandas as pd
import nbformat
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path.insert(0,str(OUT))
from preflight import verify,sha,log

REQUIRED=['README.md','Checkpoint20B_Executive_Report.md','Checkpoint20B_Data_Readiness_Report.md','Checkpoint20B_Grouping_and_Validation_Report.md',
 'Checkpoint20B_Cooperative_Model_Design.md','Checkpoint20B_Model_Comparison_Report.md','Checkpoint20B_Scientific_Limitations.md','Checkpoint20B_Go_NoGo_Decision.md',
 'Checkpoint20B_Integrated_Analysis.ipynb','Validation/relationship_edges.csv','Validation/group_assignments.csv','Validation/split_manifest.csv','Validation/leakage_tests.json',
 'XGBoost/model_comparison.csv','XGBoost/fold_predictions.csv','XGBoost/group_metrics.csv','XGBoost/feature_ablation.csv','XGBoost/weighting_sensitivity.csv','XGBoost/error_analysis.md','XGBoost/training_protocol.json','XGBoost/selected_model_manifest.json',
 'IonPath_ALIGNN/published_model_audit.md','IonPath_ALIGNN/environment.yml','IonPath_ALIGNN/weight_compatibility.json','IonPath_ALIGNN/pathway_audit.csv','IonPath_ALIGNN/inference_smoke_test.json','IonPath_ALIGNN/embedding_manifest.csv','IonPath_ALIGNN/architecture_design.md','IonPath_ALIGNN/novelty_attribution.csv',
 'Hybrid/embedding_dataset_manifest.json','Hybrid/frozen_endpoint_path_embeddings_v1.npz','Hybrid/hybrid_model_comparison.csv','Hybrid/cooperative_prediction_analysis.md','Hybrid/active_learning_protocol.md','Hybrid/simulation_feedback_protocol.md','Tests/test_results.json','Tests/test_log.txt']
EXCLUDED={'.venv','__pycache__','.cache','.mpl_cache','.dgl_cache','.pip_cache','.ipython','.jupyter_runtime','inference_runtime','.ipynb_checkpoints'}

def files():
    for directory,dirs,names in os.walk(OUT):
        dirs[:]=sorted(x for x in dirs if x not in EXCLUDED)
        for name in sorted(names):yield Path(directory)/name

def main():
    manifest=OUT/'Checkpoint20B_Artifact_Manifest.json'
    if manifest.exists():raise FileExistsError('Final manifest immutable; version a later checkpoint')
    frozen=verify();now=datetime.now(timezone.utc);elapsed=(now-datetime.fromisoformat(frozen['started_UTC'])).total_seconds()
    assert elapsed<12*3600
    for name in REQUIRED:assert (OUT/name).is_file() and (OUT/name).stat().st_size>0,name
    results=json.loads((OUT/'Tests/test_results.json').read_text());assert results['status']=='passed' and results['failed']==0
    notebook_run=json.loads((OUT/'Tests/notebook_execution.json').read_text());assert notebook_run['status']=='passed' and notebook_run['notebook_sha256']==sha(OUT/'Checkpoint20B_Integrated_Analysis.ipynb')
    book=nbformat.read(OUT/'Checkpoint20B_Integrated_Analysis.ipynb',as_version=4);nbformat.validate(book)
    assert all(c.execution_count is not None and not any(o.output_type=='error' for o in c.outputs) for c in book.cells if c.cell_type=='code')
    for name in ['Tests/independent_neural_route.json','IonPath_ALIGNN/memory_profile.json']:assert json.loads((OUT/name).read_text())['status']=='passed'
    # Current evaluation output checksums still bind all completed scientific CSVs.
    for model in ['XGBoost','Hybrid']:
        m=json.loads((OUT/model/'evaluation_manifest.json').read_text())
        for name,digest in m['output_sha256'].items():assert sha(OUT/model/name)==digest,(model,name)
        assert m['protocol_sha256']==sha(OUT/'XGBoost/training_protocol.json')
    compatibility=json.loads((OUT/'IonPath_ALIGNN/weight_compatibility.json').read_text());assert sha(OUT/'IonPath_ALIGNN/weights/bulk_mpt_tensor_state.pt')==compatibility['tensor_state_sha256'];assert sha(OUT/'IonPath_ALIGNN/weights/bulk_mpt_best_model_all.pt.bz2')==compatibility['source_sha256']
    snapshots=json.loads((OUT/'IonPath_ALIGNN/third_party_source_manifest.json').read_text())
    for entry in snapshots['files']:
        f=OUT/entry['local_path'];data=f.read_bytes();assert sha(f)==entry['sha256'];assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==entry['git_blob_sha1']
    # Unknown papers remain unavailable, never an inferred equivalence class.
    group=pd.read_csv(OUT/'Validation/group_assignments.csv');unknown=group.source_paper.isna()|group.source_paper.eq('');assert unknown.sum()==76;assert group.loc[unknown,'source_paper_group'].isna().all()
    b=pd.read_csv(OUT/'Validation/cathode_modeling_table.csv');new=group.set_index('source_record_id').loc[b.source_record_id];assert (new.source_paper_group.to_numpy()==b.source_paper_group.to_numpy()).all()
    status=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True);head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();assert head==frozen['git_HEAD'];assert all(line[3:].strip('"').startswith('results/ml/Checkpoint20B/') for line in status.splitlines())
    sources=list(OUT.glob('*.py'))+list((OUT/'IonPath_ALIGNN').glob('*.py'))
    for path in sources:ast.parse(path.read_text())
    missing=[];links=0
    for path in list(OUT.glob('*.md'))+list((OUT/'XGBoost').glob('*.md'))+list((OUT/'Hybrid').glob('*.md')):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            if '://' in target or target.startswith('#'):continue
            # Final log/manifest are created below; all other review links resolve now.
            dest=(path.parent/target.split('#')[0]).resolve();links+=1
            if not dest.exists() and dest.name not in ['Checkpoint20B_Execution_Log.md','Checkpoint20B_Artifact_Manifest.json']:missing.append(str(dest))
    assert not missing,missing
    inventory=[]
    for f in files():
        if f.suffix=='.csv':
            if f.stat().st_size<=1:inventory.append(dict(path=str(f.relative_to(OUT)),status='preserved historical zero-warning file; superseded by header-valid current output'));continue
            frame=pd.read_csv(f);inventory.append(dict(path=str(f.relative_to(OUT)),rows=len(frame),columns=len(frame.columns)))
    audit=dict(status='passed',frozen_original_files=len(frozen['files']),HEAD=head,only_CP20B_worktree_changes=True,
      required_deliverables_present=len(REQUIRED),scientific_test_checks_passed=results['passed'],independent_neural_route_passed=True,
      fresh_kernel_passed=True,weight_checksums_verified=True,third_party_blobs_verified=len(snapshots['files']),AST_parsed_sources=len(sources),local_review_links_checked=links,
      unknown_papers_not_inferred=76,primary_memberships_unchanged=True,csv_inventory=inventory,git_status=status,
      source_version_note='Delivery source hashes include documented metadata/overwrite/CSV-format guards added after completed numerical runs; immutable scientific protocol and outcome hashes are retained.')
    (OUT/'Tests/delivery_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    log('final_delivery_checks_passed',frozen_files=len(frozen['files']),tests_passed=results['passed'],standalone_neural_check=True,notebook_fresh_kernel=True,HEAD=head,elapsed_wall_seconds=elapsed,no_commit_push=True)
    events=[json.loads(line) for line in (OUT/'execution_events.jsonl').read_text().splitlines()]
    ledger='| UTC | Event | Command / recorded action |\n|---|---|---|\n'+'\n'.join('| '+e['UTC']+' | '+e['event']+' | '+str(e.get('command','See execution_events.jsonl for details')).replace('|','/')+' |' for e in events)
    text=f'''# Actual execution log

Started UTC: **{frozen['started_UTC']}**. Final checks UTC: **{now.isoformat()}**. Actual elapsed wall time: **{elapsed/60:.1f}minutes ({elapsed/3600:.2f}hours)**, within the authorized maximum12 productive hours. No claim of a12-hour run is made. No artificial idle work was added. Times below are actual event timestamps; phase budgets were maximum allocations, not measured phase durations.

## Completed work and commands

{ledger}

Major entry points are reproducible Python scripts in this folder, invoked from the repository root. Dependency installation used the isolated Python3.11 interpreter and pinned CPU packages; exact installed packages are in both requirements-lock files. Public GitHub app reads inspected complete author source forwards/dataset handling and one small test-data schema without importing its labels. `acquire_neural.py` downloaded only the public bulk-property checkpoint and dependency metadata. Local619/154 source datasets were inspected, not reacquired. Root/current Git status, HEAD and recent commits were frozen at preflight.

Additional actual integrity commands included isolated `IonPath_ALIGNN/extract_bulk_state.py`, `test_encoder.py`, `encoder.py --input .../structure_requests.json --output .../frozen_structure_embeddings_v1.npz`, `profile_encoder.py`, main-environment `pip freeze`, source/blob hashing, direct standalone neural routing with its tabular loader prohibited, fresh-kernel `execute_review_notebook.py`, and final `finalize.py`. Read-only `rg`, CSV inspections, image views and primary-literature/source lookups supported these steps. Environment setup, architecture inspection, source matching, feature extraction, implementation and documentation occupy elapsed time; recorded scientific XGB fitting took105s, completed hybrid fitting17s and253 corrected graph encodings426s. These are wall durations of the specific runs, not a measure of total thinking/installation time.

## Problems, corrections and decisions

1. The documented CP19 historical hash difference is only cleared outputs/execution counts of `XGBoost_Appendix.ipynb`; current bytes were preserved. All20A hashes matched. The final audit verifies all1,379 frozen input files and unchanged HEAD.
2. Plain weights-only loading rejected optimizer/scheduler pickle objects. A checksum-pinned restricted loader exported tensor-only weights, verified tensor equality and strict architecture compatibility. No unrestricted arbitrary pickle resolution or barrier-fine-tuned checkpoint was used.
3. The first embedding-request attempt used the generic strict-mover index and encountered nulls for cross-cell cathode records. It was corrected to use the existing path-specific verified mover audit. No fabricated mover or pathway was substituted.
4. The published graph neighbor search failed independent-periodic-image invariance for unwrapped atoms (embedding difference about0.75). The running first extraction was stopped before output/modeling. Initial name-matching stop attempts did not match the capitalized Python process; narrow process identification followed by termination of the verified PID succeeded (exit143). Wrapping fractional coordinates corrected the gauge error. Failed and passed smoke-test versions remain. The corrected253-structure extraction alone feeds the completed experiment.
5. Initial hybrid final export detected mixed float32/float64 preprocessing replay differences. Partial outcomes/models were preserved in `Hybrid/serialization_failure_v1/`; explicit float64 preprocessing fixed numerical export, with unchanged models/splits/selection protocol. The final controlled run passes round-trip checks. A numeric outcome comparison records small tree-threshold sensitivity; it did not select a model.
6. The first integrity-suite failure was a validator prefix-parser error for an outer PCA context equal to the split prefix. Its failed log is preserved; correcting the validator produced25 passing checks without changing models. A separate direct neural-route test also passed with tabular loading prohibited.
7. A zero-warning CSV originally contained a blank line. A header-only format correction and both manifest versions are retained; scientific metrics/weights were unchanged. Training code now writes that valid header and completed-generation scripts refuse accidental overwrite.
8. Jupyter's fresh local kernel required localhost ports that the sandbox initially blocked. The narrowly scoped local execution was approved and passed, then was repeated after the provenance-only notebook addendum. No approval review rejected an action; no cloud/GPU service or external message was used.
9. Final source review found76 literal SELF references without recoverable BibTeX. Their source-paper group IDs are now unresolved rather than a shared inferred paper. The previous registry is preserved. None of the61 cathode memberships, splits, targets, predictors or fitted results changed.
10. Strict geometry features completed467/468 rows; the Mg phosphide/ruthenide record lacks a recognized anion proxy. All151 unresolved originals and154 new references remain documented. New154 pooling and broad-transfer training were not attempted because role/endpoint/protocol/target gates remain open.

## Scientific outcome and remaining work

Bulk encoder inference is **GO**. Further tabular, neural and cooperative development is **CONDITIONAL**; promotion to an improved unseen-material predictor is **NO-GO** on current evidence. The final inner ensemble selects neural weight0. Complete scores, per-group errors, feature ablations, inner selections and limitations are retained. No outer-label-driven tuning, new supervised backbone training, DFT/MD/kMC/phase-field simulation, commit or push occurred.

Before the next training checkpoint, review source/cathode roles and exact path/endpoints, harmonize directional/protocol conventions, obtain genuinely independent cathode frameworks, and prepare a separately immutable broad-transfer or limited local-neural protocol. No missing feature or simulation result was fabricated. Review the executive report and notebook before further development.
'''
    (OUT/'Checkpoint20B_Execution_Log.md').write_text(text)
    verify();allfiles=[f for f in files() if f!=manifest]
    m=dict(version='Checkpoint20B_delivery_v1',status='complete_developmental_not_promoted',created_UTC=now.isoformat(),started_UTC=frozen['started_UTC'],elapsed_wall_minutes=elapsed/60,
      maximum_hours=12,git_HEAD=head,no_commit_push=True,preserved_input_files=len(frozen['files']),prior_CP19_discrepancy_preserved=frozen['prior_manifest_discrepancies'],
      excluded_rebuildable_directories=sorted(EXCLUDED),scope='All new deliverables under results/ml/Checkpoint20B; manifest does not hash itself.',
      decisions=dict(XGBoost_development='CONDITIONAL',XGBoost_promotion='NO-GO',bulk_encoder_inference='GO',neural_supervised_training='CONDITIONAL',cooperation_promotion='NO-GO',conductivity_or_prospective_materials_ranking='NO-GO'),
      actual_artifacts=len(allfiles),total_artifact_bytes=sum(f.stat().st_size for f in allfiles),files={str(f.relative_to(ROOT)):sha(f) for f in sorted(allfiles)})
    manifest.write_text(json.dumps(m,indent=2)+'\n');print(json.dumps({k:v for k,v in m.items() if k!='files'},indent=2))

if __name__=='__main__':main()
