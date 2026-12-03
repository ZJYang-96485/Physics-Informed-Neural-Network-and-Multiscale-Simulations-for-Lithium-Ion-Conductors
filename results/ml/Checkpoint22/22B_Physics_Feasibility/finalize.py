"""Preservation,dependency provenance,execution counts and final22B handoff."""
import sys,json,subprocess,shutil,importlib.metadata as metadata
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
sys.dont_write_bytecode=True
import pandas as pd,nbformat
from preflight import OUT,ROOT,A,verify,sha,log

def main():
    baseline=verify();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();assert head==baseline['git_HEAD']
    assert not subprocess.check_output(['git','diff','--name-only'],cwd=ROOT,text=True).strip();assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT,text=True).strip()
    prefix=str(OUT.relative_to(ROOT))+'/'
    others=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines();assert all(x.startswith(prefix) for x in others)
    suites={name:json.loads((OUT/name).read_text()) for name in ['new_physics_tests.json','existing_CP18_test_results.json','integration_test_results.json']};assert all(v['successful'] for v in suites.values())
    notebook=json.loads((OUT/'notebook_execution.json').read_text());assert notebook['errors']==0
    nb=nbformat.read(OUT/'Checkpoint22B_Physics_Feasibility.ipynb',as_version=4);nbformat.validate(nb);assert all(c.execution_count for c in nb.cells if c.cell_type=='code');assert not [o for c in nb.cells if c.cell_type=='code' for o in c.outputs if o.output_type=='error']
    versions={k:metadata.version(k) for k in ['numpy','scipy','pandas','Pillow','threadpoolctl','matplotlib','ase','pymatgen','nbformat','nbclient','ipykernel']};versions.update(python=sys.version);(OUT/'environment_versions.json').write_text(json.dumps(versions,indent=2)+'\n')
    dependencies=set(A.glob('Checkpoint22A_*.md'));dependencies.update([A/'Checkpoint22A_Dataset_Audit.ipynb',A/'multiscale_registry.sqlite',A/'transport_quantity_registry.csv',A/'source_inventory.csv',A/'data_provenance_manifest.csv',A/'execution_summary.json'])
    dependencies.update(A/'sources'/n for n in ['nmc-1-uncal-blackisporepluscbd.tif','nmc-1-uncal-withcbd-w001-binarized.tif','NLR_page.html','NLR_complete_data_software_notice.txt','BIL_EBSD14_record.json','BIL_catalog_original.json','BIL_processed_area2_archive_members.json','EBSD_processed_area2.7z'])
    R=ROOT/'results/ml'
    dependencies.update(R/n for n in ['checkpoint18_parent_structures.json','checkpoint18_cathode_pilot_candidates.csv','checkpoint18_source_cell_vacancy_events.csv','checkpoint18_source_cell_vacancy_states.csv','checkpoint18_source_cell_network_summary.csv','checkpoint18_source_cell_ideal_event_orbits.csv','checkpoint18_source_cell_symmetry_tolerance.csv','checkpoint18_pilot_endpoint_state_ledger.csv','checkpoint18_calculation_manifest.csv','checkpoint18_calculation_resource_accounting.csv','checkpoint18_path_geometry_integrity.csv','checkpoint18_candidate_readiness_summary.json','checkpoint18_source_cell_state_graph_summary.json'])
    dependencies.update([R/'Checkpoint21/Data/LiTraj_Path_Manifest.csv',R/'Checkpoint21/Data/sources/nebDFT2k.zip',ROOT/'results/ml/checkpoint6_litraj_feature_audit.py'])
    dependencies.update(ROOT/p for p in pd.read_csv(OUT/'reused_tools_registry.csv').path)
    dependencies.update(ROOT/'src/transport'/n for n in ['detailed_balance.py','transition_state_theory.py','checkpoint18_balance_graph.py','checkpoint18_markov_validation.py','checkpoint18_configuration_kmc.py'])
    dependencies.update(ROOT/'tests/transport'/v['file'] for v in suites['existing_CP18_test_results.json']['suites'])
    inputs=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p),role='existing source/code/doc;reference only,no copy') for p in sorted(dependencies)]
    pd.DataFrame(inputs).to_csv(OUT/'input_provenance_manifest.csv',index=False)
    pilot=json.loads((OUT/'pore_pilot_summary.json').read_text());science=json.loads((OUT/'scientific_assessment_summary.json').read_text());atomic=json.loads((OUT/'atomic_feasibility_summary.json').read_text());probe=json.loads((OUT/'bounded_source_probe_manifest.json').read_text())
    now=datetime.now(timezone.utc);elapsed=(now-datetime.fromisoformat(baseline['started_UTC'])).total_seconds();totaltests=sum(v['tests'] for v in suites.values())
    log('checkpoint22B_complete',elapsed_wall_seconds=elapsed,tests=totaltests,pilot_cases=pilot['solver_cases'],numerically_accepted=pilot['accepted_numerical_cases'],RVE_pass=False,material_KMC=False,models_trained=0,commit_push=False)
    exclude={'artifact_provenance_manifest.csv','execution_summary.json'};artifacts=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file() or p.name in exclude or any(x in p.relative_to(OUT).parts for x in ['runtime','__pycache__','.ipynb_checkpoints']):continue
        artifacts.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p),role='original same-condition source' if p.suffix=='.tif' else 'CP22B review/reproducibility artifact'))
    manifest=OUT/'artifact_provenance_manifest.csv';pd.DataFrame(artifacts).to_csv(manifest,index=False)
    result=dict(checkpoint='22B',status='bounded_physics_feasibility_complete;stop_for_review',started_UTC=baseline['started_UTC'],completed_UTC=now.isoformat(),completed_America_Chicago=now.astimezone(ZoneInfo('America/Chicago')).isoformat(),elapsed_wall_seconds=elapsed,elapsed_wall_minutes=elapsed/60,time_basis='actual wall time since preservation baseline;not a claim of scheduled project hours',git_HEAD=head,protected_prior_files=len(baseline['files']),all_CP17_to_CP22A_files_unchanged=True,CP22A_prior_manifest_rows_verified=baseline['CP22A_manifest_rows_verified'],only_new_checkpoint_untracked=True,staged_files=0,models_trained=0,DFT_NEB_jobs_launched=0,MD_campaigns=0,real_material_KMC_runs=0,PFM_solver_built=False,particle_material_predictions=0,new_ML_training_rows=0,tests=dict(total_passed=totaltests,suites=suites),notebook=notebook,pore_pilot=pilot,scientific_assessment=science,atomic_accepted_rates=atomic['accepted_rates'],orientation_indexing_attempted=False,new_source_image_bytes=probe['CBD_variant']['bytes'],EBSD_range_probe_bytes=probe['EBSD_probe']['fetched_bytes'],full_EBSD_archive_downloaded=False,figures=dict(PNG=4,SVG=4,visually_reviewed=True,captions_and_attribution=True),input_manifest_rows=len(inputs),artifact_manifest_rows=len(artifacts),artifact_manifest_sha256=sha(manifest),new_artifact_bytes=sum(v['bytes'] for v in artifacts),disk_free_bytes=shutil.disk_usage(OUT).free,commit_push=False,remaining_limits=['Finite ROIs fail representative-volume qualification;full native volume transport not solved','No absolute D0/kappa0 or matched wetting/saturation/conductivity experiment','No accepted atomic state free energies/rates/prefactors or stable finite-SOC kinetic model','No calibrated numeric grain orientation field or particle transport parameters','PFM interface specified;material thermodynamic/kinetic/elastic inputs missing'])
    (OUT/'execution_summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['tests','pore_pilot','scientific_assessment','remaining_limits']},indent=2))
if __name__=='__main__':main()
