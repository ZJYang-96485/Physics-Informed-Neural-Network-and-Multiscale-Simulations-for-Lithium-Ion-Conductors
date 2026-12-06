"""Remove retired entry points/caches; record Git recovery and preserve research bytes."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
RETIRED_NOTEBOOKS=[
 'Checkpoint18_Complete_Network_Preparation.ipynb',
 'Checkpoint20A_XGBoost_Investigation.ipynb',
 'Ionic_Mobility_XGBoost.ipynb',
 'XGBoost_Appendix.ipynb',
 'XGBoost_Highlights.ipynb',
 'XGBoost_Migration_Barrier_Analysis.ipynb',
]
RETIRED_FIGURES=[
 'figure_01_physics_informed_conductivity_model.png',
 'figure_02_obelix_data_audit.png','figure_03_mlp_and_mp_screening_gate.png',
 'figure_04_obelix_structure_manifest.png','figure_05_obelix_mp_structure_matching.png',
 'figure_06_mp_wide_and_occupancy.png','figure_07_frozen_chgnet_pilot.png',
 'figure_08_occupancy_structural_pilot.png','figure_09_training_structural_eda.png',
 'figure_10_two_branch_train_validation.png','figure_11_neural_refinement_ablation.png',
 'figure_12_mp_review_structure_coverage.png','figure_13_effective_label_scale.png',
 'figure_14_experimental_data_expansion.png','figure_15_conductivity_data_quality.png',
]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');parser.add_argument('--baseline',type=Path);args=parser.parse_args()
    paths=RETIRED_NOTEBOOKS+['figures/'+n for n in RETIRED_FIGURES]+['.DS_Store']
    if not args.apply:
        print(json.dumps(dict(retired_files=paths,move={'battery_features.py':'src/data/materials_project_features.py'},cache_names=['__pycache__','.pytest_cache','.ruff_cache','.ipynb_checkpoints']),indent=2));return
    if not args.baseline:raise SystemExit('--baseline is required for safe execution')
    if (ROOT/'docs/cleanup_manifest.json').exists():raise SystemExit('Cleanup already recorded; inspect the manifest before repeating.')
    baseline=json.loads(args.baseline.read_text());changes=[]
    for name in paths:
        p=ROOT/name
        if not p.exists():continue
        assert sha(p)==baseline['files'][name],f'Concurrent change: {name}'
        changes.append(dict(path=name,action='removed_obsolete_entry_point' if name.endswith('ipynb') else 'removed_old_prototype_figure' if name.startswith('figures/') else 'removed_OS_metadata',sha256=sha(p),bytes=p.stat().st_size,recover_from_commit=baseline['HEAD']))
        p.unlink()
    source=ROOT/'battery_features.py';dest=ROOT/'src/data/materials_project_features.py'
    if source.exists():
        assert sha(source)==baseline['files']['battery_features.py'];assert not dest.exists()
        source.rename(dest);changes.append(dict(path='battery_features.py',action='moved',destination=str(dest.relative_to(ROOT)),sha256=sha(dest),bytes=dest.stat().st_size))
    cache_dirs=[]
    for current,dirs,_ in os.walk(ROOT):
        dirs[:]=[d for d in dirs if d not in ['.git','.agents','.codex','.aws']]
        for name in dirs[:]:
            if name in ['__pycache__','.pytest_cache','.ruff_cache','.ipynb_checkpoints']:
                p=Path(current)/name
                if p.is_symlink():continue
                assert p.resolve().is_relative_to(ROOT)
                cache_dirs.append(p);dirs.remove(name)
    cache_bytes=cache_files=0
    for p in cache_dirs:
        for f in p.rglob('*'):
            if f.is_file() and not f.is_symlink():cache_bytes+=f.stat().st_size;cache_files+=1
        shutil.rmtree(p)
    manifest=dict(completed_UTC=datetime.now(timezone.utc).isoformat(),baseline_commit=baseline['HEAD'],changes=changes,cache_directories=len(cache_dirs),cache_files=cache_files,cache_bytes=cache_bytes,source_datasets_deleted=0,fitted_models_deleted=0,checkpoint_outputs_deleted=0,Git_history_rewritten=False,commit_or_push=False,recovery='git show <baseline_commit>:<path> > <path> (create parent directory first)')
    (ROOT/'docs/cleanup_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({k:v for k,v in manifest.items() if k!='changes'},indent=2))
if __name__=='__main__':main()
