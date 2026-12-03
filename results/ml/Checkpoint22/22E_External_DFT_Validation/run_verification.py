"""Scientific invariants and unchanged CP18 numerical tests; no model fits."""
import copy,gzip,importlib.util,io,json,sys,unittest
import numpy as np
import pandas as pd
from preservation import ROOT,OUT,D,dump
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from audit_targets import SOURCE

def frame(name):return pd.read_csv(OUT/name)

class ReferenceIntegrity(unittest.TestCase):
    def test_source_retention_and_complete_images(self):
        raw=json.loads(gzip.decompress(SOURCE.read_bytes()))
        admission=frame('pathway_admission_registry.csv');images=frame('DFT_reference_image_audit.csv')
        self.assertEqual(set(admission.pathway_key),set(raw['common_pathway_keys']))
        self.assertEqual(len(admission),154);self.assertEqual(len(images),1078)
        self.assertTrue(images.ordered_species_matches_source.all())
        self.assertTrue(images.cell_matches_source.all())
        self.assertTrue(images.groupby('source_record_id').image_index.apply(lambda a:set(a)==set(range(7))).all())

    def test_directional_energy_identity_and_internal_minima(self):
        raw=json.loads(gzip.decompress(SOURCE.read_bytes()))
        target=frame('DFT_target_reconstruction.csv').set_index('pathway_key')
        prior=pd.read_csv(ROOT/'results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_FPDeErr_DFT154.csv').set_index('pathway_key')
        for key,row in raw['pathways'].items():
            energies=np.array([i['energy_total_eV'] for i in sorted(row['dft_neb_reference']['images'],key=lambda i:i['image_index'])])
            current=target.loc[key]
            self.assertAlmostEqual(current.profile_range_eV,np.max(energies)-np.min(energies),places=11)
            self.assertAlmostEqual(current.forward_from_image0_eV-current.reverse_from_image6_eV,current.endpoint_delta_eV,places=11)
            self.assertGreaterEqual(current.profile_range_eV+1e-11,max(current.forward_from_image0_eV,current.reverse_from_image6_eV))
            self.assertAlmostEqual(current.forward_from_image0_eV,prior.loc[key,'forward_barrier_eV'],places=11)
        self.assertEqual(int(target.internal_minimum.sum()),6)
        self.assertFalse(target.endpoint_adjacent_descent.any())

    def test_raw_source_force_endpoint_protocol_not_confounded(self):
        registry=frame('source_protocol_registry.csv').set_index(['branch','parameter'])
        self.assertEqual(float(registry.loc[('FP_endpoints','force_criterion_eV_A'),'value']),.002)
        self.assertEqual(float(registry.loc[('DFT_endpoints','ionic_energy_convergence_eV'),'value']),1e-4)
        self.assertEqual(float(registry.loc[('DFT_NEB','force_criterion_eV_A'),'value']),.05)
        self.assertTrue(registry.loc[('DFT_NEB','images_including_endpoints'),'per_record_parameter_verified'])
        self.assertFalse(registry.drop(index=('DFT_NEB','images_including_endpoints')).per_record_parameter_verified.any())

    def test_parent_groups_do_not_erase_aliases_or_establish_edges(self):
        g=frame('FP_parent_structure_groups.csv')
        self.assertEqual(g.source_record_id.nunique(),154)
        self.assertEqual(g.icsd_id.nunique(),109)
        self.assertEqual(g.endpoint_union_coordinate_group.nunique(),109)
        self.assertEqual(g.conservative_parent_blocking_group.nunique(),106)
        self.assertFalse(g.group_is_synthesized_phase_certificate.any())
        cross=frame('exact_cross_source_matching.csv')
        self.assertFalse(cross.formula_only_match.any())
        self.assertFalse(cross.migration_edge_verified.any())

    def test_winding_checks_do_not_select_tied_predictive_images(self):
        w=frame('post_target_winding_diagnostics.csv')
        a=frame('path_integrity_audit.csv')
        requests=json.loads((OUT/'conditional_source_requests.json').read_text())['records']
        eligible=set(a.loc[a.source_unique_MIC,'source_record_id'])
        self.assertEqual(set(r['source_record_id'] for r in requests),eligible)
        self.assertEqual(len(eligible),148)
        self.assertLess(w.integer_closure_error.max(),1e-10)
        self.assertTrue(w[w.source_MIC_unambiguous].same_winding_as_chosen_source_MIC.all())

    def test_source_only_features_and_density_units(self):
        features=frame('conditional_pre_target_features.csv').set_index('source_record_id')
        requests=json.loads((OUT/'conditional_source_requests.json').read_text())['records']
        requests={r['source_record_id']:r for r in requests}
        self.assertEqual(len(features),104)
        self.assertFalse(any('target' in name.lower() or 'forces' in name.lower() or 'energy' in name.lower() for name in features))
        from pymatgen.core import Structure
        for name,row in features.iterrows():
            s=Structure.from_dict(requests[name]['initial'])
            n=sum(site.specie.symbol=='Li' for site in s)
            self.assertAlmostEqual(row.feat_mobile_ion_density_1e22_cm3,100*n/s.volume,places=10)
        state=json.loads((D/'models/TaskB/XGBoost/model.state.json').read_text())
        required=state['transform']['names']
        self.assertTrue(np.isfinite(features[required].to_numpy(float)).all())
        protocol=json.loads((D/'experimental_protocol_v1.json').read_text())
        self.assertEqual(set(required+['feat_mobile_ion_Na']),set(protocol['feature_blocks']['Sym_Combined']))

    def test_target_payload_rejected_by_existing_interface(self):
        sys.path.insert(0,str(ROOT/'results/ml/Checkpoint21'))
        from inference_inputs import validate
        request=next(r for r in json.loads((OUT/'conditional_source_requests.json').read_text())['records'] if r['mobile_ion']=='Li')
        bad=copy.deepcopy(request);bad['initial']['properties']['energy_total_eV']=-1
        with self.assertRaises(ValueError):validate(bad,'B')

    def test_no_accuracy_fabrication_or_Na_domain_transfer(self):
        admitted=frame('verified_external_Li_test_population.csv')
        self.assertTrue(admitted.empty)
        self.assertEqual(len(frame('separate_Na_population.csv')),45)
        self.assertTrue(frame('external_inference_predictions.csv').empty)
        metrics=frame('external_model_metrics.csv')
        self.assertTrue(metrics.pooled_MAE_eV.isna().all())
        self.assertTrue(metrics.R2.isna().all())
        self.assertEqual(metrics.valid_external_paths.sum(),0)

    def test_retrospective_errors_cannot_enter_prospective_queue(self):
        retrospective=frame('retrospective_DFT_revalidation_queue.csv')
        prospective=frame('prospective_new_calculation_queue.csv')
        self.assertEqual(len(retrospective),25)
        self.assertEqual(retrospective.structure_equivalence_group.nunique(),25)
        self.assertTrue(retrospective.selection_uses_existing_DFT_targets.all())
        self.assertFalse(prospective.uses_known_outer_test_error.any())
        self.assertFalse(prospective.calculation_launch_qualified.any())
        for prohibited in ['target_eV','em_dft','actual_eV','maximum_existing_family_group_MAE_eV']:
            self.assertNotIn(prohibited,prospective)

    def test_cathode_evidence_and_lookup_coverage(self):
        roles=frame('cathode_role_registry.csv')
        lookups=json.loads((OUT/'literature_lookup_registry.json').read_text())
        covered={i for batch in lookups for i in batch['icsd_ids']}
        self.assertEqual(covered,set(roles.icsd_id.astype(str)))
        self.assertEqual(len(roles),109)
        self.assertFalse(roles.record_level_role_verified.any())
        self.assertFalse(roles.verified_cathode_subset_eligible.any())
        self.assertEqual(roles.literature_lead_DOI_or_URL.notna().sum(),8)

    def test_mobility_and_microstructure_limits(self):
        q=frame('mobility_target_readiness_registry.csv')
        self.assertEqual(len(q),14)
        self.assertFalse(q.calculation_executed.any())
        self.assertEqual(q.accepted_real_material_targets.sum(),0)
        m=frame('microstructure_linkage_readiness_registry.csv')
        self.assertFalse(m.verified_atomic_to_NLR_link.any())
        self.assertFalse(m.spatial_blocks_are_independent_ML_samples.any())

    def test_executed_review_notebook(self):
        import nbformat
        notebook=nbformat.read(OUT/'Checkpoint22E_Review.ipynb',as_version=4)
        codes=[c for c in notebook.cells if c.cell_type=='code']
        self.assertTrue(all(c.execution_count is not None for c in codes))
        self.assertFalse(any(o.output_type=='error' for c in codes for o in c.outputs))
        self.assertEqual(sum('image/png' in o.get('data',{}) for c in codes for o in c.outputs),3)
        self.assertEqual(len(list(OUT.glob('Checkpoint22E_*.md'))),10)

def main():
    loader=unittest.TestLoader();suite=loader.loadTestsFromTestCase(ReferenceIntegrity)
    reused=[]
    for filename,cls in [('test_checkpoint18_tst_kmc.py','TSTIntegrity'),
                         ('test_checkpoint18_transport_ontology.py','TransportOntology'),
                         ('test_checkpoint18_batch_periodic.py','BatchPeriodic'),
                         ('test_checkpoint18_balance_graph.py','GlobalBalance')]:
        path=ROOT/'tests/transport'/filename
        spec=importlib.util.spec_from_file_location('cp22e_reuse_'+path.stem,path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        suite.addTests(loader.loadTestsFromTestCase(getattr(module,cls)))
        reused.append(str(path.relative_to(ROOT))+'::'+cls)
    stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    (OUT/'verification_test_log.txt').write_text(stream.getvalue())
    dump('verification_tests.json',dict(tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),
         reused_original_test_classes=reused,model_fits=0,physical_simulations=0,
         note='Only synthetic numerical unit tests are reused;no material rate or KMC trajectory created.'))
    print(stream.getvalue());assert result.wasSuccessful()

if __name__=='__main__':main()
