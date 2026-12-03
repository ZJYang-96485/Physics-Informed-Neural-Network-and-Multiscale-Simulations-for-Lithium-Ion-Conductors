"""Integrity tests for CP22A scientific boundaries and relational data."""
from pathlib import Path
import sys,json,sqlite3,unittest,io,hashlib,zipfile
import pandas as pd
import numpy as np
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3];sys.path.insert(0,str(OUT))
from repository_audit import verify,sha

class Integrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db=sqlite3.connect(OUT/'multiscale_registry.sqlite');cls.db.execute('PRAGMA foreign_keys=ON');cls.s=json.loads((OUT/'audit_summary.json').read_text())
    @classmethod
    def tearDownClass(cls):cls.db.close()
    def scalar(self,q):return self.db.execute(q).fetchone()[0]
    def test_01_preserve_original_sources_and_prior_checkpoints(self):
        b=verify();self.assertEqual(b['CP21_verified_artifacts'],433);self.assertEqual(b['CP21_mismatches'],[])
    def test_02_relational_integrity(self):
        self.assertEqual(self.db.execute('PRAGMA foreign_key_check').fetchall(),[]);self.assertEqual(self.scalar('PRAGMA integrity_check'),'ok')
    def test_03_all_required_tables_exist(self):
        expected={'materials_phases','processing_conditions','electrode_samples','particle_samples','grain_records','microstructure_features','atomistic_structures','migration_paths','kinetic_networks','transport_labels','source_registry','crosswalk_registry'}
        actual={r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")};self.assertTrue(expected<=actual)
    def test_04_no_invented_particles_grains_or_kinetic_targets(self):
        for t in ['particle_samples','grain_records']:self.assertEqual(self.scalar('SELECT count(*) FROM '+t),0)
        self.assertEqual(self.scalar('SELECT sum(qualified_material_transport_target+complete_rates_verified) FROM kinetic_networks'),0)
    def test_05_dataset_membership_not_inflated(self):
        self.assertEqual(self.scalar('SELECT count(*) FROM migration_paths WHERE eligible_cathode_exploration=1'),61)
        self.assertEqual(self.scalar('SELECT count(*) FROM migration_paths'),619+1681+1681)
    def test_06_exact_original_literature_labels_preserved(self):
        data=json.loads((ROOT/'results/ml/Checkpoint20A/XGBoost/sources/devi2025_original_619.json').read_text())
        for v in data:
            actual=self.db.execute('SELECT value FROM transport_labels WHERE label_id=?',('Devi2025:'+str(v['jid'])+':barrier',)).fetchone()[0];self.assertEqual(actual,float(v['target']))
    def test_07_original_litraj_target_and_directional_values(self):
        d=pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/LiTraj_Path_Manifest.csv');self.assertEqual(len(d),1681)
        for v in d.itertuples():
            for quantity,col in [('DFT_profile_energy_range','DFT_original_profile_range_eV'),('DFT_forward_profile_barrier','DFT_forward_eV'),('DFT_reverse_profile_barrier','DFT_reverse_eV')]:
                actual=self.db.execute('SELECT value FROM transport_labels WHERE label_id=?',(v.source_record_id+':'+quantity,)).fetchone()[0];self.assertEqual(actual,getattr(v,col))
        self.assertEqual(int(d.DFT_minimum_internal.sum()),262)
    def test_08_fidelity_and_quantity_are_separate(self):
        allowed={r[0] for r in self.db.execute('SELECT DISTINCT quantity FROM transport_labels')}
        self.assertEqual(allowed,{'DFT_profile_energy_range','DFT_forward_profile_barrier','DFT_reverse_profile_barrier','BVSE_preconditioner_range','literature_DFT_path_barrier','solid_electrolyte_sigma_reported'})
        self.assertEqual(self.scalar("SELECT count(*) FROM transport_labels WHERE quantity='BVSE_preconditioner_range' AND fidelity='BVSE'"),1681)
    def test_09_no_formula_matching_or_label_pooling(self):
        self.assertEqual(self.scalar('SELECT sum(merge_training_labels) FROM crosswalk_registry'),0)
        self.assertEqual(self.scalar('SELECT sum(paired_feature_use_eligible) FROM crosswalk_registry'),1681)
        self.assertEqual(self.scalar("SELECT count(*) FROM crosswalk_registry WHERE relationship IN ('composition_only_lead','host_coordinate_only') AND paired_feature_use_eligible=1"),0)
    def test_10_schema_rejects_unverified_pair_eligibility(self):
        a,b=self.db.execute('SELECT from_context_id,to_context_id FROM crosswalk_registry LIMIT 1').fetchone()
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute('INSERT INTO crosswalk_registry VALUES(?,?,?,?,?,?,?)',('invalid-formula-pair',a,b,'composition_only_lead','test',0,1))
        self.db.rollback()
    def test_11_schema_rejects_label_pooling(self):
        a,b=self.db.execute('SELECT from_context_id,to_context_id FROM crosswalk_registry LIMIT 1').fetchone()
        with self.assertRaises(sqlite3.IntegrityError):self.db.execute('INSERT INTO crosswalk_registry VALUES(?,?,?,?,?,?,?)',('invalid-pooling',a,b,'verified_paired_source_path','test',1,1))
        self.db.rollback()
    def test_12_experimental_no_assumed_exact_temperature(self):
        self.assertEqual(self.scalar("SELECT count(*) FROM transport_labels WHERE quantity='solid_electrolyte_sigma_reported'"),906)
        self.assertEqual(self.scalar("SELECT count(*) FROM record_contexts WHERE context_id LIKE 'experimental:%' AND temperature_K IS NOT NULL"),0)
    def test_13_experimental_missing_protocol_and_uncertainty(self):
        d=pd.read_csv(OUT/'missingness_quality_audit.csv');self.assertEqual(int(d.method_present.sum()),0);self.assertEqual(int(d.uncertainty_present.sum()),0);self.assertEqual(int(d.verified_structure_training.sum()),159)
    def test_14_units_do_not_change_domain(self):
        for quantity,units in self.db.execute('SELECT DISTINCT quantity,units FROM transport_labels'):
            self.assertEqual(units,'S/cm' if quantity=='solid_electrolyte_sigma_reported' else 'eV')
    def test_15_all_contexts_have_required_provenance(self):
        for field in ['source_id','original_identifier','method','quality_status','source_locator','metadata_json']:
            self.assertEqual(self.scalar('SELECT count(*) FROM record_contexts WHERE '+field+" IS NULL OR "+field+"=''"),0)
        for raw, in self.db.execute('SELECT metadata_json FROM record_contexts'):self.assertIsInstance(json.loads(raw),dict)
    def test_16_coordinate_locators_and_source_hashes(self):
        cache={};zip_members={}
        for locator,digest in self.db.execute('SELECT coordinates_locator,source_file_sha256 FROM atomistic_structures'):
            name=locator.split('#')[0];file=ROOT/name
            if name not in cache:cache[name]=sha(file)
            self.assertEqual(cache[name],digest)
            if file.suffix=='.zip':
                if name not in zip_members:
                    with zipfile.ZipFile(file) as z:zip_members[name]=set(z.namelist())
                member=locator.split('#',1)[1].split('?')[0];self.assertIn(member,zip_members[name])
    def test_17_NLR_labels_and_frame_counts(self):
        d=pd.read_csv(OUT/'representative_image_integrity.csv');self.assertEqual(len(d),2);self.assertEqual(int(d.n_images.sum()),619)
        for v in d.itertuples():
            counts=json.loads(v.labels_json);self.assertEqual(sum(counts.values()),int(np.prod(json.loads(v.shape_zyx_json))));self.assertEqual(v.voxel_um,.398);self.assertTrue(v.all_frames_checked);self.assertFalse(v.crystallographic_orientation_available)
    def test_18_NLR_source_fractions_and_family_scope(self):
        d=pd.read_csv(OUT/'NLR_cathode_conditions.csv');self.assertEqual(len(d),7);np.testing.assert_allclose(d[['pore_fraction_recipe','active_fraction_recipe','CBD_fraction_recipe']].sum(axis=1),1,atol=.0011)
        self.assertEqual(d.chemistry.nunique(),1);self.assertEqual(d['sample'].str.split('-').str[0].nunique(),4)
        files=pd.read_csv(OUT/'NLR_image_file_manifest.csv');self.assertEqual(len(files),33);self.assertEqual(int(files.downloaded.sum()),2)
    def test_19_BIL_namespace_and_representative(self):
        raw=json.loads((OUT/'sources/BIL_catalog_original.json').read_text());index={v['scanID']:v for v in raw};self.assertEqual(len(index),128);self.assertEqual(index[98]['sampleID'],52);self.assertIn('EDS',index[14]['scanModality'])
        a=json.loads((OUT/'sources/BIL_EBSD14_record.json').read_text());self.assertEqual(a['files'][0]['size'],1706587959);self.assertEqual(a['metadata']['license']['id'],'cc-by-4.0')
        f=OUT/'sources/EBSD_processed_area2.7z';self.assertEqual(hashlib.md5(f.read_bytes()).hexdigest(),'591daac15546b9e89ec04db52193b5b2')
        m=json.loads((OUT/'sources/BIL_processed_area2_archive_members.json').read_text());self.assertEqual(len(m['members']),6);self.assertFalse(m['indexed_orientation_numeric_files_present'])
    def test_20_NO_extra_simulations_or_transport_conversions(self):
        self.assertEqual(self.s['trained_models'],0);self.assertEqual(self.s['new_simulations'],0);self.assertEqual(self.s['new_verified_atomic_to_microstructure_links'],0)
        self.assertEqual(self.scalar("SELECT count(*) FROM transport_labels WHERE quantity IN ('collective_charge_diffusion','chemical_diffusion','particle_effective_diffusion','pore_effective_diffusion','electrode_effective_conductivity','directional_hopping_rate')"),0)
    def test_21_csv_exports_equal_sql_tables(self):
        for t,n in self.s['relational_table_counts'].items():
            d=pd.read_csv(OUT/'tables'/(t+'.csv'));self.assertEqual(len(d),n);self.assertEqual(n,self.scalar('SELECT count(*) FROM '+t))
    def test_22_prior_feature_registry_preserved(self):
        a=pd.read_csv(OUT/'feature_availability_registry.csv');b=pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/Feature_Registry_v3.csv');self.assertEqual(len(a),221);self.assertEqual(a.feature_name.tolist(),b.feature_name.tolist())
    def test_23_actual_acquisition_bytes_and_formats(self):
        m=json.loads((OUT/'metadata_acquisition_manifest.json').read_text())
        for v in m['sources']:
            if v['status'] in ['downloaded','cached_original']:
                f=OUT/v['path'];self.assertLessEqual(f.stat().st_size,v['max_bytes']);self.assertEqual(f.stat().st_size,v['bytes']);self.assertEqual(sha(f),v['sha256'])
        self.assertFalse(m['raw_EBSD_or_full_library_downloaded'])

def run():
    stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromTestCase(Integrity);result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    (OUT/'integrity_test_log.txt').write_text(stream.getvalue());summary=dict(tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),successful=result.wasSuccessful(),failed_tests=[str(t) for t,_ in result.failures+result.errors]);(OUT/'integrity_test_results.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
    return result.wasSuccessful()
if __name__=='__main__':sys.exit(0 if run() else 1)
