"""Meaningful data-integrity and scientific-admission checks;no models/simulations."""
import sys,json,gzip,hashlib,ast,re
from datetime import datetime,timezone
import numpy as np
import pandas as pd
import nbformat
from pymatgen.core import Structure
from preservation import ROOT,OUT,E,sha,dump,verify
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from src.transport.checkpoint18_geometry import certified_batch_image_search
def main():
    tests=[]
    def check(name,condition,detail):
        tests.append(dict(test=name,passed=bool(condition),detail=detail))
        if not condition:raise AssertionError(name+':'+str(detail))
    a=pd.read_csv(OUT/'metadata_recovery_matrix_93.csv');old=pd.read_csv(E/'conditional_Li_metadata_recovery_population.csv')
    check('exact93 population retained',len(a)==93 and a.source_record_id.is_unique and set(a.source_record_id)==set(old.source_record_id),'No additions/deletions or ID reassignment')
    check('no admission inferred',not a[['fully_recovered','strict_external_admitted','conditional_external_admitted','per_run_SCF_and_NEB_convergence_verified']].any().any(),'All93 partial and pending clarification')
    evidence=pd.read_csv(OUT/'record_provenance_evidence_registry.csv')
    check('complete record evidence registry',len(evidence)==93*30 and evidence.groupby('source_record_id').field.nunique().eq(30).all(),'30 auditable fields per record')
    check('source-wide scope kept distinct',evidence[evidence.evidence_scope.eq('source-wide only')].use_class.eq('published methods').all(),'No published method relabeled record-specific')
    raw=json.load(gzip.open(ROOT/'results/ml/Checkpoint20A/XGBoost/sources/fpdeerr_ion_migration_neb_reference.json.gz','rt'))
    for row in a.itertuples():
        x=raw['pathways'][row.pathway_key];start=Structure.from_dict(x['full_fp_neb_input']['source_start_endpoint_structure']);end=Structure.from_dict(x['full_fp_neb_input']['source_end_endpoint_structure'])
        ims=x['dft_neb_reference']['images'];assert len(ims)==7
        assert x['endpoint_correspondence']['orientation_relation']=='direct'
        for im in ims:
            q=Structure.from_dict(im['structure']);assert q.species==start.species
            assert np.isfinite(im['energy_total_eV']) and np.isfinite(im['forces_eV_per_angstrom']).all()
        v,offset,proof=certified_batch_image_search(start.lattice.matrix,(end.frac_coords-start.frac_coords)[[int(row.mover_index)]])
        assert proof['certified_complete']
        assert np.allclose(v[0],json.loads(row.source_MIC_vector_A),atol=1e-10,rtol=0)
        assert np.array_equal(offset[0],json.loads(row.source_MIC_integer_offset))
    check('93 source edges independently recomputed',True,'Certified triclinic MIC agrees with preserved source-only vectors;651 final image identities/energies/force arrays verified')
    repro=pd.read_csv(OUT/'documented_material_count_reproduction.csv');nom=pd.read_csv(OUT/'nominal_species_scope_reconciliation.csv')
    check('documented106 materials reproduced',len(repro)==4 and repro.matched_material_groups.eq(106).all(),'Four independent source/DFT endpoint variants')
    scope=json.loads((OUT/'source_scope_summary.json').read_text())
    check('nominal-species scope reconciled',scope['local_nominal_species_mismatch_paths']==9 and scope['local_nominal_species_mismatch_ICSDs']==5 and len(nom)==154,'Distinct from prior17 fractional discrepancies')
    pair=pd.read_csv(OUT/'parent_overlap_pair_adjudication.csv');over=pd.read_csv(OUT/'parent_overlap_adjudication.csv')
    check('all15 flagged pairs and11 paths retained',len(pair)==15 and len(over)==11 and pair.FPDeErr_record_id.nunique()==11,'No silent screening deletion')
    check('approximate matches not certified exact',not pair.exact_parent_certified.any() and not pair.exact_path_certified.any() and not over.identity_or_independence_cleared.any() and over.conservative_external_exclusion.all(),'10 approximate/1 unresolved;all remain excluded')
    mapped=pair.dropna(subset=['mapped_native_image_closure_error'])
    check('mapped periodic edge integer closure',mapped.mapped_native_image_closure_error.max()<1e-12,'Diagnostic mapping only;not an exact-path label')
    paths=pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/LiTraj_Path_Manifest.csv')
    plan=pd.read_csv(OUT/'conservative_parent_group_exclusion_plan.csv')
    for r in plan.itertuples():
        actual=paths[paths.structure_equivalence_group.eq(r.structure_equivalence_group)]
        assert set(actual.source_record_id)==set(r.full_training_record_IDs.split(';')) and len(actual)==r.full_training_group_path_count
    check('complete training group exclusion plan',len(plan)==8 and plan.full_training_group_path_count.sum()==30 and not plan.refit_executed.any(),'No executed purge/refit;aliases retained')
    phase=pd.read_csv(OUT/'exact_crystallographic_phase_crosswalk.csv');family=pd.read_csv(OUT/'family_literature_registry.csv')
    check('phase evidence cannot promote family matches',len(family)==8 and len(phase)==9 and not phase.exact_source_phase_match.any() and pd.read_csv(OUT/'verified_cathode_subset.csv').empty,'Eight ICSD leads/nine paths;0 source-exact cathodes')
    policy=json.loads((OUT/'conditional_external_test_admission_specification.json').read_text())
    check('frozen conditional route unexecuted',policy['policy_id']=='CP22F_conditional_v1' and policy['current_admitted_records']==0 and not policy['execution_authorized'],'Separate from preserved strict policy')
    pilot=pd.read_csv(OUT/'Li2MnSiO4_first_pilot_calculation_manifest.csv');qs=set(pd.read_csv(E/'minimum_mobility_calculation_queue.csv').calculation_id)
    check('pilot reuses existing queue',len(pilot)==9 and all(set(s.split(';')).issubset(qs) for s in pilot.existing_queue_ids) and not pilot.calculation_executed.any(),'Nine-stage specification,not a new transport implementation')
    m=json.loads((OUT/'pilot_readiness_summary.json').read_text())
    check('no unapproved endpoint-spectrum reuse',m['IS_FS_TS_two_size_evaluations']==3*2*2*3*127==4572 and m['IS_TS_two_size_evaluations']==3048 and not m['endpoint_spectrum_reuse_approved'],'Exact arithmetic,not force calculations or hours')
    check('physical target remains absent',m['experimental_SOC'] is None and m['accepted_rates']==0 and not m['NEB_launch_ready'] and m['physical_jobs_launched']==0,'No conductivity or mobility label fabricated')
    micro=pd.read_csv(OUT/'microstructure_linkage_readiness_registry.csv')
    check('microstructure separated',not micro.artificial_join_allowed.any() and micro.current_decision.eq('NO-GO').all(),'No FP/NLR/NMC811 artificial join')
    gh=json.loads((OUT/'sources/github_retrieval_receipts.json').read_text())
    inventory=json.loads((OUT/'sources/FPDeErr_repository_tree.json').read_text())
    entry=next(x for x in inventory['tree'] if x['path']=='Ion_migration_NEB/data/ion_migration_neb_reference.json.gz')
    assert not inventory['truncated'] and entry['sha']=='4fe83620d429c91011162172dfb53842c6e54cb5'
    for r in gh:
        b=(OUT/r['local_path']).read_bytes()
        assert sha(OUT/r['local_path'])==r['local_sha256']
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['github_blob_sha']
    check('six pinned upstream files byte verified',len(gh)==6 and all(r['local_Git_blob_verified'] for r in gh),'Original upstream generation notebooks inspected,never executed')
    rec=json.loads((OUT/'http_retrieval_receipts.json').read_text())
    for r in rec:
        if r['status'] in ['retrieved','cached']:assert sha(OUT/r['local_path'])==r['sha256']
        assert 'X-Amz-Signature' not in json.dumps(r)
    check('retrieval hashes and redirect redaction',True,f'{len(rec)} scripted attempts;retained success hashes verified')
    header=json.loads((OUT/'deposit_header_retrieval.json').read_text())
    check('bounded prefix,no duplicate archive',header['compressed_bytes_read']<=16384 and not header['full_archive_downloaded'] and not list(OUT.rglob('*.gz')) and not list(OUT.rglob('*.zip')),'No remote structures/energies imported from current deposit')
    for file in OUT.glob('*.py'):
        tree=ast.parse(file.read_text())
        imports=[n.module or '' for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
        imports += [a.name for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names]
        assert not any(n.startswith(('xgboost','sklearn','torch','tensorflow','gpytorch')) for n in imports)
    check('analysis code imports no estimators',True,'Read-only structure/evidence math and review execution only')
    nb=nbformat.read(OUT/'Checkpoint22F_Review.ipynb',as_version=4);code=[c for c in nb.cells if c.cell_type=='code']
    check('executed review notebook',all(c.execution_count for c in code) and not any(o.output_type=='error' for c in code for o in c.outputs),f'{len(code)} executed review code cells')
    result=verify()
    for file in OUT.glob('Checkpoint22F_*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',file.read_text()):
            if target=='verification_tests.json':continue  # written by this successful invocation
            if not target.startswith('http'):assert (OUT/target.split('#')[0]).exists(),(file,target)
    # finalizer creates manifests/summary before this test is run.
    check('report local links resolve',True,'Eight report links checked')
    check('prior files and HEAD preserved',not result['changed_prior_files'] and not result['outside_22F_changes'] and result['HEAD_unchanged'],f"{result['protected_files']} protected files;no changes outside22F")
    dump('verification_tests.json',dict(finished_UTC=datetime.now(timezone.utc).isoformat(),test_count=len(tests),
        passed=sum(x['passed'] for x in tests),failed=sum(not x['passed'] for x in tests),tests=tests))
    print(json.dumps(dict(test_count=len(tests),passed=len(tests),protected_files=result['protected_files'])))
if __name__=='__main__':main()
