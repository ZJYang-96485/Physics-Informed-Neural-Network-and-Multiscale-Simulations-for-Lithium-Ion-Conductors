"""Final preservation check,timing and source/output checksum manifest for CP22A."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,subprocess,shutil
import importlib.metadata as metadata
import pandas as pd
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3];sys.path.insert(0,str(OUT))
from repository_audit import verify,sha,event

def main():
    baseline=verify();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();assert head==baseline['git_HEAD']
    assert subprocess.check_output(['git','diff','--name-only'],cwd=ROOT,text=True).strip()==''
    assert subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT,text=True).strip()==''
    prefix=str(OUT.relative_to(ROOT))+'/'
    others=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines();unexpected=[p for p in others if not p.startswith(prefix)];assert not unexpected,unexpected
    checks=json.loads((OUT/'integrity_test_results.json').read_text());assert checks['successful']
    nb=json.loads((OUT/'notebook_execution.json').read_text());assert nb['errors']==0
    required=['Executive_Report','Dataset_Inventory','Microstructure_Dataset_Review','Transport_Data_Quality_Report','Cross_Scale_Linkage_Report','Generalization_Readiness_Report','Go_NoGo_Decision']
    for name in required:assert (OUT/('Checkpoint22A_'+name+'.md')).is_file()
    acquired=json.loads((OUT/'metadata_acquisition_manifest.json').read_text());count=sum(v['status'] in ['downloaded','cached_original'] for v in acquired['sources']);nbytes=sum(v.get('bytes',0) for v in acquired['sources'])
    now=datetime.now(timezone.utc);elapsed=(now-datetime.fromisoformat(baseline['started_UTC'])).total_seconds()
    versions={k:metadata.version(k) for k in ['pandas','numpy','beautifulsoup4','Pillow','pyarrow','matplotlib','nbformat','nbclient','ipykernel','requests']}
    (OUT/'environment_versions.json').write_text(json.dumps(versions,indent=2)+'\n')
    # Log completion BEFORE hashing the log. Avoid circular self/summary hashes.
    event('checkpoint22A_complete',elapsed_seconds=elapsed,tests=checks['tests_run'],notebook_code_cells=nb['executed_code_cells'],new_models=0,new_physical_simulations=0,commit_push=False)
    rows=[];excluded={'data_provenance_manifest.csv','execution_summary.json'}
    for f in sorted(OUT.rglob('*')):
        if not f.is_file() or f.name in excluded or any(x in f.relative_to(OUT).parts for x in ['runtime','__pycache__','.ipynb_checkpoints']):continue
        relative=str(f.relative_to(OUT));kind='new_source_snapshot' if relative.startswith('sources/') else 'new_review_artifact'
        rows.append(dict(path=str(f.relative_to(ROOT)),role=kind,bytes=f.stat().st_size,sha256=sha(f)))
    # Only physically referenced old source/manifests,not copies of all old artifacts.
    names=set(pd.read_csv(OUT/'tables/atomistic_structures.csv').coordinates_locator.str.split('#').str[0])
    names.update(['results/ml/Checkpoint21/Data/LiTraj_Path_Manifest.csv','results/ml/Checkpoint21/Data/LiTraj_Structure_Manifest.csv','results/ml/Checkpoint21/Data/BVSE_DFT_Path_Crosswalk.csv','results/ml/Checkpoint21/Data/BVSE_Known_Parent_Supercell_Audit_v1.csv','results/ml/Checkpoint21/Data/Cathode_Physics_Features_v1.csv','results/ml/Checkpoint21/Data/Feature_Registry_v3.csv','data/processed/experimental_conductivity_quality_audit.csv','data/processed/cathode_migration_barrier_leads.csv','results/ml/checkpoint18_cathode_pilot_candidates.csv','results/ml/checkpoint18_complete_network_registry.csv','results/ml/checkpoint18_mobility_feature_registry.csv','src/transport/checkpoint18_transport_ontology.py'])
    names.update(pd.read_csv(OUT/'existing_parquet_inventory.csv').path.tolist())
    for name in sorted(names):
        f=ROOT/name;rows.append(dict(path=name,role='existing_input_reference_only',bytes=f.stat().st_size,sha256=sha(f)))
    manifest=OUT/'data_provenance_manifest.csv';pd.DataFrame(rows).to_csv(manifest,index=False)
    result=dict(checkpoint='22A',status='audit_complete_handoff_only',started_UTC=baseline['started_UTC'],completed_UTC=now.isoformat(),elapsed_wall_seconds=elapsed,elapsed_wall_minutes=elapsed/60,time_basis='actual wall time since repository preservation baseline,not a claim of scheduled research hours',git_HEAD=head,prior_CP21_manifest_files_verified=baseline['CP21_verified_artifacts'],all_preservation_baseline_files_unchanged=True,only_new_checkpoint_untracked=True,staged_files=0,tests=checks,notebook=nb,source_responses_or_cached_snapshots=count,bounded_acquired_source_bytes=nbytes,full_EBSD_libraries_downloaded=False,figures_png=2,figures_svg=2,trained_models=0,new_physical_simulations=0,new_cross_scale_transport_tuples=0,commit_push=False,remaining_limitations=['No verified atomic-to-imaged-particle-to-electrode transport tuple','No numeric3D EBSD orientation array acquired; representative processed2D area2 has rendered images only','A geometry endpoints404;D direct publisher403 and no actual1200cases acquired','Large UCL/Wang source arrays not downloaded','No qualified real-material mobility label or new transport fit'],data_provenance_manifest_sha256=sha(manifest),manifest_rows=len(rows),new_audit_bytes=sum(r['bytes'] for r in rows if r['role']!='existing_input_reference_only'),disk_free_bytes=shutil.disk_usage(OUT).free)
    (OUT/'execution_summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
