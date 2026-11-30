"""Hash-pinned notebook runtime inputs, separate from full historical auditing.

The original workspace still uses checkpoint18_preflight.verify before/after
authoring and execution. A read-only reviewer needs the derived tables, source
helpers and PNGs below, not all historical raw data or the ignored BVEL ZIP.
This manifest is a runtime closure, not a substitute for raw scientific replay.
"""
import argparse,hashlib,json,sys
from importlib.metadata import version
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
MANIFEST='checkpoint18_review_input_manifest.json'
TABLES=[
 'checkpoint18_input_manifest.json','checkpoint18_litraj_barrier_reconciliation.csv',
 'checkpoint18_path_geometry_integrity.csv','checkpoint18_structure_equivalence_summary.json',
 'checkpoint18_cathode_pilot_candidates.csv','checkpoint18_experimental_phase_match.csv',
 'checkpoint18_mp_electrode_identity_crosswalk.csv','checkpoint18_pilot_parent_sites.csv',
 'checkpoint18_dft_mobility_feature_dataset.csv','checkpoint18_parent_structures.json',
 'checkpoint18_network_summary.csv','checkpoint18_source_cell_network_summary.csv',
 'checkpoint18_missing_path_manifest.csv','checkpoint18_kmc_uncertainty_summary.json',
 'checkpoint18_kmc_confirmation_uncertainty_summary.json','checkpoint18_heterogeneous_kmc_validation_summary.json',
 'checkpoint18_interacting_kmc_validation_summary.json','checkpoint18_harmonic_network_validation_summary.json',
 'checkpoint18_tracer_finite_time_summary.json','checkpoint18_calculation_manifest.csv',
 'checkpoint18_prefactor_identifiability.csv','checkpoint18_mobility_feature_registry.csv',
 'checkpoint18_feature_set_manifest.json','checkpoint18_feature_leakage_classification.csv',
 'checkpoint18_xgboost_training_readiness.csv','checkpoint18_grouped_validation_assignments.csv']
TABLES.append('checkpoint18_network_truncation_readiness.csv')
TABLES.append('checkpoint18_phonon_error_readiness.csv')


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_review_inputs(root=None):
    root=Path(root or ROOT).resolve();manifest=json.loads((root/'results/ml'/MANIFEST).read_text());errors=[]
    for name,record in manifest['files'].items():
        if Path(name).is_absolute():raise ValueError('Review dependencies must use relative project paths')
        p=(root/name).resolve()
        if not p.is_relative_to(root):raise ValueError('Review input escapes project root')
        if not p.is_file() or digest(p)!=record['sha256']:errors.append(name)
    if errors:raise RuntimeError('Notebook review dependencies missing or changed: '+str(errors))
    return dict(status='verified',files_verified=len(manifest['files']),
        input_bytes=sum(r['bytes'] for r in manifest['files'].values()),
        raw_archives_required=False,full_historical_preservation_checked_by_this_function=False,
        scope='notebook runtime inputs only; original full-history audit remains separate')


def build():
    sys.path.insert(0,str(R));from checkpoint18_preflight import verify
    verify();files={R/name for name in TABLES}
    files.update((ROOT/'src/transport').glob('checkpoint18*.py'))
    files.update([R/'checkpoint18_training_design.py',R/'checkpoint18_preflight.py',Path(__file__).resolve()])
    for name in ['src/__init__.py','src/transport/__init__.py','results/__init__.py','results/ml/__init__.py']:
        if (ROOT/name).is_file():files.add(ROOT/name)
    files.update((R/'figures/checkpoint18').glob('*.png'))
    if len(list((R/'figures/checkpoint18').glob('*.png')))!=4:raise ValueError('Exactly four current review PNGs required')
    if any(not p.is_file() for p in files):raise FileNotFoundError('Review input missing')
    if any(p.suffix=='.zip' for p in files):raise AssertionError('Raw archive is not a notebook runtime input')
    manifest=dict(schema='CP18_notebook_runtime_review_v1',
        scientific_training_readiness='NOT_READY_TARGET_GENERATION_INCOMPLETE',
        files={str(p.relative_to(ROOT)):dict(sha256=digest(p),bytes=p.stat().st_size) for p in sorted(files)},
        notebook_and_execution_outputs_omitted='not runtime inputs; their hashes are recorded by the independent execution/final manifests',
        full_historical_preservation='mandatory in original workspace via preflight/executor/final verification; not asserted by a minimal review copy',
        raw_scientific_reproduction='requires separately retained source archives and workflow scripts; this runtime closure does not replace them',
        software_versions={name:version(name) for name in ['numpy','pandas','scipy','ase','pymatgen','spglib','IPython']},
        no_download_or_training=True)
    (R/MANIFEST).write_text(json.dumps(manifest,indent=2)+'\n');verify()
    print(json.dumps(verify_review_inputs(),indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--build',action='store_true');args=parser.parse_args()
    if args.build:build()
    else:print(json.dumps(verify_review_inputs(),indent=2))
