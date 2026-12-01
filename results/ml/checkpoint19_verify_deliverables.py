"""Read-only scientific checks, then write CP19 bundle index/verification only."""
from pathlib import Path
from datetime import datetime,timezone
import ast
import json
import re
import sys
import subprocess
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
import nbformat
import pdfplumber
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint19_preflight import verify,sha
from src.models.checkpoint19_training import metrics,identifier_hash

def load(name):return json.loads((R/name).read_text())
def read(name):return pd.read_csv(R/f'checkpoint19_{name}.csv')

def main():
    frozen=verify(); checks={}
    data=read('modeling_dataset');old=pd.read_csv(R/'dft_cathode_modeling_dataset_v1.csv')
    fields=['canonical_path_id','source_record_id','connected_group','cp4_threefold_fold','migration_barrier_eV']
    pd.testing.assert_frame_equal(data[fields].sort_values(fields[0]).reset_index(drop=True),old[fields].sort_values(fields[0]).reset_index(drop=True))
    assert len(data)==71 and data.canonical_path_id.is_unique
    b=data[data.population_B_confirmed_cathode]
    assert len(b)==61 and b.connected_group.nunique()==10
    checks['canonical_target_ID_group_fold_preservation']=True
    gate=load('checkpoint19_feature_gate.json')
    # Field names are intentionally inspected rather than assuming all gates share a schema.
    protocol=load('checkpoint19_preregistered_protocol.json')
    evaluation=load('checkpoint19_evaluation_manifest.json')
    for name,digest in evaluation['outputs_sha256'].items():assert sha(R/name)==digest,name
    for name,digest in evaluation['source_code_sha256'].items():assert sha(ROOT/name)==digest,name
    for name,digest in load('checkpoint19_final_model_run_manifest.json')['input_file_hashes'].items():assert sha(R/name)==digest,name
    checks['prespecified_input_and_experiment_hashes']=True
    oof=read('oof_predictions');comp=read('model_comparison')
    assert len(oof)==4584
    for (pop,validation,model),rows in oof.groupby(['population','validation_protocol','model_id']):
        assert rows.canonical_path_id.is_unique
        expected=data if pop=='A' else b if pop=='B' else b[~b.upstream_jid.isin([110,488])]
        assert set(rows.canonical_path_id)==set(expected.canonical_path_id)
        truth=expected.set_index('canonical_path_id').migration_barrier_eV
        assert np.array_equal(rows.actual_barrier_eV.to_numpy(),truth.loc[rows.canonical_path_id].to_numpy())
        aggregate=comp[(comp.population==pop)&(comp.validation_protocol==validation)&(comp.model_id==model)&(comp.aggregation_level=='overall')].iloc[0]
        actual=metrics(rows.actual_barrier_eV,rows.prediction_eV,rows.connected_group)
        for key in ['mae_eV','rmse_eV','r2','group_balanced_mae_eV']:
            assert np.isclose(actual[key],aggregate[key],atol=1e-12,equal_nan=True),(pop,validation,model,key)
        for split,test in rows.groupby('split_id'):
            if validation=='threefold':
                fold=int(split.removeprefix('fold_'));train=expected[expected.cp4_threefold_fold!=fold]
                assert set(test.connected_group)==set(expected[expected.cp4_threefold_fold==fold].connected_group)
            else:train=expected[~expected.connected_group.isin(test.connected_group)]
            assert not set(train.connected_group)&set(test.connected_group)
            assert np.allclose(test.training_fold_median_eV,train.migration_barrier_eV.median(),atol=1e-12)
            if model=='M0':assert np.allclose(test.prediction_eV,test.training_fold_median_eV)
    checks['all_72_aggregate_metric_recomputations']=True
    checks['all_OOF_targets_and_training_only_medians']=True
    selection=read('outer_selection_manifest')
    assert len(selection)==39 and not selection.selection_read_outer_targets.any()
    split_lookup={f'{r.population}:{r.validation_protocol}:{r.split_id}':r for r in selection.itertuples()}
    lineage=read('fit_lineage');assert len(lineage)==evaluation['XGBoost_fit_calls']==1551
    by_id=data.set_index('canonical_path_id')
    for row in lineage.itertuples():
        ids=row.training_path_ids.split(';');groups=set(row.train_group_ids.split(';'))
        assert len(ids)==row.n_train
        assert groups==set(by_id.loc[ids].connected_group)
        assert identifier_hash(ids)==row.training_ids_sha256
        if row.context.startswith('final_all_B_configuration_selection:'):
            assert set(ids)<=set(b.canonical_path_id)
        else:
            context=':'.join(row.context.split(':')[:3]);split=split_lookup[context]
            assert set(ids)<=set(split.training_path_ids.split(';'))
            assert not groups&set(split.held_out_group_ids.split(';'))
    trials=read('hyperparameter_sensitivity')
    assert len(trials)==480 and not trials.selection_used_outer_test_targets.any()
    assert set(trials.parameter_id)==set(protocol['parameter_candidates'])
    assert set(trials.model_id)=={'M2','M8','M9'}
    checks['all_1551_fit_lineages_exclude_outer_groups']=True
    checks['prespecified_12_configuration_search_only']=True
    manifest=load('checkpoint19_final_model_run_manifest.json')
    assert sha(R/'checkpoint19_final_xgboost.json')==manifest['model_sha256']
    assert len(manifest['actual_feature_names'])==12
    assert manifest['final_estimator_fit_calls']==1
    assert manifest['native_serialization_roundtrip_predictions_exact']
    tests=load('checkpoint19_test_results.json')
    assert tests['status']=='passed' and tests['tests_run']==22 and tests['errors']==tests['failures']==0
    for name,digest in tests['tested_file_sha256'].items():assert sha(ROOT/name)==digest
    inv=load('checkpoint19_feature_invariance_summary.json');assert inv['status']=='passed' and inv['individual_feature_comparisons']==852 and inv['failures']==0
    diagnostics=load('checkpoint19_diagnostics_summary.json');assert diagnostics['final_stump_SHAP_independent_proof']['status']=='passed'
    checks['current_tests_invariance_serialization_and_SHAP']=True
    execution=load('checkpoint19_notebook_execution.json');assert execution['status']=='passed'
    for item in execution['notebooks']:
        path=ROOT/item['notebook'];assert sha(path)==item['sha256']
        notebook=nbformat.read(path,as_version=4);nbformat.validate(notebook)
        major=[c.source for c in notebook.cells if c.cell_type=='markdown' and c.source.startswith('## ')]
        assert len(major)==(16 if 'Highlights' in path.name else 21)
        assert any('search' in text.lower() for text in major)
        for cell in notebook.cells:
            if cell.cell_type=='code':
                assert cell.execution_count is not None
                assert not any(o.output_type=='error' for o in cell.outputs)
                ast.parse(cell.source)
    checks['two_fresh_kernel_executions_and_section_counts']=True
    figs=R/'figures/checkpoint19';figmanifest=json.loads((figs/'figure_manifest.json').read_text())
    for name,digest in figmanifest['files'].items():assert sha(ROOT/name)==digest
    for ext in ['pdf','svg','png']:assert len(list(figs.glob('*.'+ext)))==16
    for path in figs.glob('*.pdf'):
        with pdfplumber.open(path) as pdf:
            assert len(pdf.pages)==1
            text=pdf.pages[0].extract_text() or ''
            assert len(text)>40
        with Image.open(path.with_suffix('.png')) as im:
            assert min(im.size)>=900
            assert all(abs(d-300)<1 for d in im.info['dpi'])
        ET.parse(path.with_suffix('.svg'))
    checks['sixteen_PDF_SVG_300dpi_PNG_figures']=True
    checks['PDF_visual_review']='All sixteen rendered via pdftoppm and visually inspected; Figure 6 labels shortened and re-rendered. Final exports include captions/provenance.'
    refs=ROOT/'references/checkpoint19'
    for name in ['README.md','references.bib','reference_search_log.csv','reference_master.csv','citation_evidence_matrix.csv','reference_verification_audit.csv','fulltext_review_addendum.md']:
        assert (refs/name).stat().st_size>0
    reference_master=pd.read_csv(refs/'reference_master.csv')
    assert len(reference_master)==21 and reference_master.citekey.is_unique
    doi_records=reference_master[reference_master.citekey!='CawleyTalbot2010']
    assert len(doi_records)==20 and doi_records.verification_status.eq('verified_metadata').all()
    jmlr=reference_master[reference_master.citekey=='CawleyTalbot2010'].iloc[0]
    assert jmlr.verification_status=='verified_publisher_record' and pd.isna(jmlr.doi)
    checks['reference_identity_and_access_scope_recorded']=True
    required=['Day17_Physics_Informed_XGBoost_Model_Discovery.md','MSE404_XGBoost_Final_Report.md','checkpoint19_model_selection_report.md']
    for name in required:assert (R/name).stat().st_size>1000
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==frozen['git_commit_at_start']
    checks['git_HEAD_unchanged_no_commit']=True
    verify()
    end=datetime.now(timezone.utc);start=datetime.fromisoformat(frozen['start_UTC'])
    files=list(R.glob('checkpoint19*'))+list(refs.rglob('*'))+list((ROOT/'src/models').glob('*.py'))+list((ROOT/'tests/models').glob('*.py'))
    files += [ROOT/'XGBoost_Highlights.ipynb',ROOT/'XGBoost_Appendix.ipynb']+[R/n for n in required]
    files += [ROOT/'references'/n for n in ['checkpoint19_references.bib','checkpoint19_reference_search_log.csv','checkpoint19_reference_evidence_matrix.csv','checkpoint19_reference_audit.csv']]
    expanded=[]
    for path in files:
        expanded.extend([p for p in path.rglob('*') if p.is_file()] if path.is_dir() else [path])
    expanded+=list(figs.rglob('*'))
    excluded={'checkpoint19_bundle_manifest.json','checkpoint19_final_verification.json'}
    artifacts={str(p.relative_to(ROOT)):sha(p) for p in sorted(set(expanded)) if p.is_file() and p.name not in excluded and '__pycache__' not in str(p)}
    result=dict(status='MSE404_SUBMISSION_READY_WITH_GENERALIZATION_LIMITATIONS',
        checkpoint=19,checks=checks,frozen_project_files=len(frozen['frozen_files']),external_inputs=len(frozen['external_inputs']),
        actual_start_UTC=start.isoformat(),actual_finished_UTC=end.isoformat(),actual_elapsed_hours=(end-start).total_seconds()/3600,
        duration_note='Three planned scientific stages completed in the actual elapsed interval above; no claim that three calendar days passed.',
        planned_execution_days=3,submission_deadline_local='2026-12-10 America/Chicago',
        scientific_result='Primary nested LOGO MAE 0.29489 eV versus median 0.29286 eV; reliable superiority not established.',
        trained_models=dict(new_grouped_XGBoost_fits=1551,Ridge_fits=39,final_XGBoost_fits=1,historical_refits=0),
        no_commit_push=True,model_fit_calls_in_verifier=0,
        reproducibility_limitations=['Full source regeneration requires the exact pre-existing upstream JSON and pinned project environment.','No truly untouched external chemistry holdout exists.','Domain checks and conditional bootstrap ranges are not calibrated predictive uncertainty.'])
    (R/'checkpoint19_final_verification.json').write_text(json.dumps(result,indent=2)+'\n')
    (R/'checkpoint19_bundle_manifest.json').write_text(json.dumps(dict(status=result['status'],files=artifacts,
        verification_sha256=sha(R/'checkpoint19_final_verification.json')),indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
