"""Meaningful geometry, no-leakage and source-label checks; no estimator fits."""
from pathlib import Path
import io,json,sys,unittest,gzip
from unittest.mock import patch
import numpy as np
import pandas as pd
from pymatgen.core import Structure
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];sys.path[:0]=[str(ROOT),str(HERE)]
from checkpoint20a_preflight import verify,sha,SOURCE
from checkpoint20a_features import endpoint_features,directional_geometry,local_endpoint
import checkpoint20a_training as training

class IntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=pd.read_csv(HERE/'Checkpoint20A_XGB_Endpoint_Features_71.csv')
        cls.b=cls.data[cls.data.population_B_confirmed_cathode].copy()
        cls.raw={int(x['jid']):x for x in json.loads(SOURCE.read_text())}
    def test_group_weight_totals(self):
        w=training.group_weights(self.b);totals=pd.Series(w,index=self.b.index).groupby(self.b.connected_group).sum()
        np.testing.assert_allclose(totals,6.1);self.assertAlmostEqual(w.sum(),61.)
    def test_training_only_preprocessing(self):
        train=self.b.iloc[:12].copy();names=['feat_volume_per_atom_A3','x20_line_anion_clearance_A']
        transform=training.FoldTransform().fit(train,names,scale=True)
        before=transform.medians.copy();test=self.b.iloc[12:14].copy();test['feat_volume_per_atom_A3']=1e12
        transform.transform(test);pd.testing.assert_series_equal(transform.medians,before)
        np.testing.assert_allclose(transform.medians,train[transform.names].median())
    def test_identifiers_cannot_be_predictors(self):
        for name in ['migration_barrier_eV','upstream_jid','connected_group','cp4_threefold_fold']:
            with self.assertRaises(ValueError):training.FoldTransform().fit(self.b,[name])
    def test_transfer_purges_entire_components(self):
        roster=pd.read_csv(HERE/'Checkpoint20A_XGB_Source_Audit_619.csv');test=roster[roster.CP19_connected_group=='A-C01']
        kept=training.purge_overlap(roster,test)
        self.assertFalse(set(kept.global_connected_group)&set(test.global_connected_group));self.assertEqual(len(kept),235)
    def test_frozen_cathode_splits(self):
        pool,target=training.load_task('Cathode');seen=[]
        for name,a,b in training.outer_splits(pool,target,'threefold'):
            self.assertFalse(set(a.connected_group)&set(b.connected_group));seen.extend(b.source_record_id)
        self.assertEqual(set(seen),set(self.b.source_record_id));self.assertEqual(len(seen),61)
    def test_outer_group_guard_before_any_fit(self):
        with patch.object(training.RecipeFit,'fit',side_effect=AssertionError('A fit must not occur')):
            with self.assertRaises(ValueError):training.select(self.b,{}, {},forbidden_groups=[self.b.connected_group.iloc[0]])
    def test_exact_segment_clearance_and_rotation(self):
        a=Structure(np.eye(3)*8,['Li','O','Al'],[[0,0,0],[.0625,.25,0],[.6,.6,.6]])
        b=a.copy();b.translate_sites([0],[.125,0,0],frac_coords=True,to_unit_cell=True)
        values,audit=directional_geometry(a,b,0);self.assertTrue(audit['segment_image_bound_certified'])
        self.assertAlmostEqual(values['x20_line_anion_clearance_A'],2.,places=10)
        q=np.array([[0.,-1,0],[1,0,0],[0,0,1]])
        aa=Structure(a.lattice.matrix@q,a.species,a.frac_coords);bb=Structure(b.lattice.matrix@q,b.species,b.frac_coords)
        other,_=directional_geometry(aa,bb,0)
        np.testing.assert_allclose(list(values.values()),list(other.values()),atol=1e-10)
    def test_general_cation_geometry_definition(self):
        a=Structure(np.eye(3)*8,['Li','O','Al'],[[0,0,0],[.0625,.25,0],[.6,.6,.6]])
        mg=Structure(a.lattice,['Mg','O','Al'],a.frac_coords)
        left,_=local_endpoint(a,0);right,_=local_endpoint(mg,0)
        for name in left:self.assertAlmostEqual(left[name],right[name],places=10)
    def test_numerical_noise_not_a_path_identifier(self):
        pair=self.b[self.b.upstream_jid.isin([110,488])]
        for name in [c for c in pair if c.startswith('x20_')]:
            values=pair[name].to_numpy(np.float32)
            self.assertEqual(values[0],values[1],name)
        self.assertEqual(sorted(pair.migration_barrier_eV),[.17,.25])
    def test_source_labels_preserved(self):
        for row in self.data.itertuples():self.assertEqual(row.migration_barrier_eV,self.raw[row.upstream_jid]['target'])
    def test_new_reference_energy_labels(self):
        d=json.loads(gzip.decompress((HERE/'sources/fpdeerr_ion_migration_neb_reference.json.gz').read_bytes()))
        table=pd.read_csv(HERE/'Checkpoint20A_XGB_FPDeErr_DFT154.csv').set_index('pathway_key')
        for key in d['common_pathway_keys']:
            images=sorted(d['pathways'][key]['dft_neb_reference']['images'],key=lambda x:x['image_index']);energy=np.array([x['energy_total_eV'] for x in images])
            row=table.loc[key];self.assertEqual(len(images),7)
            self.assertAlmostEqual(row.forward_barrier_eV,float(energy.max()-energy[0]),places=10)
            self.assertAlmostEqual(row.forward_barrier_eV-row.reverse_barrier_eV,row.endpoint_energy_difference_eV,places=10)
    def test_no_staged_source_silently_enters_training(self):
        ledger=pd.read_csv(HERE/'Checkpoint20A_XGB_Curated_Database_v2.csv')
        self.assertEqual(len(ledger),773);self.assertFalse(ledger.cross_source_pooled_training_eligible.any())
        self.assertEqual(int(sum(ledger.source=='FPDeErr2026_DFT_reference')),154)
    def test_fixed_small_search_and_unrun_scores(self):
        protocol=json.loads((HERE/'Checkpoint20A_XGB_Controlled_Protocol.json').read_text());self.assertEqual(len(protocol['recipes']),10)
        self.assertEqual(len(protocol['feature_blocks']),9)
        planned=pd.read_csv(HERE/'Checkpoint20A_XGB_Algorithm_Comparison.csv');self.assertTrue(planned.loc[planned.status=='planned_not_trained','mae_eV'].isna().all())
    def test_representative_endpoint_invariance(self):
        from src.models.checkpoint19_geometry import as_structure
        movers=pd.read_csv(ROOT/'results/ml/xgboost_source_structure_recovery_audit.csv').set_index('upstream_jid')
        q=np.array([[0.,-1,0],[1,0,0],[0,0,1]]);u=np.array([[1,1,0],[0,1,0],[0,0,1]])
        for jid in [6,9,95,110,213,614]:
            raw=self.raw[jid];a=as_structure(raw['structure_ini']);b=as_structure(raw['structure_fin']);m=int(movers.loc[jid,'mobile_ion_mover_index_zero_based'])
            original=self.data[self.data.upstream_jid==jid].iloc[0]
            aa=Structure(a.lattice.matrix@q,a.species,a.frac_coords);bb=Structure(b.lattice.matrix@q,b.species,b.frac_coords)
            rotated,_=endpoint_features(aa,bb,m)
            aa=Structure(u@a.lattice.matrix,a.species,a.frac_coords@np.linalg.inv(u));bb=Structure(u@b.lattice.matrix,b.species,b.frac_coords@np.linalg.inv(u))
            rebased,_=endpoint_features(aa,bb,m)
            for name in rotated:
                np.testing.assert_allclose([rotated[name],rebased[name]],[original[name],original[name]],atol=2e-8,rtol=1e-8,equal_nan=True,err_msg=f'{jid}: {name}')

def main():
    verify();log=io.StringIO();result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(IntegrityTests))
    (HERE/'Checkpoint20A_XGB_Tests.log').write_text(log.getvalue());verify()
    record=dict(status='passed' if result.wasSuccessful() else 'failed',tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),
      new_estimator_fit_calls=training.FIT_CALLS,representative_invariance='Six real records, rotation and unimodular basis, 23 new descriptors; includes tied-image and strained-cell cases.',
      source_sha256={p.name:sha(p) for p in HERE.glob('checkpoint20a_*.py')})
    (HERE/'Checkpoint20A_XGB_Test_Results.json').write_text(json.dumps(record,indent=2)+'\n');print(log.getvalue());print(json.dumps(record,indent=2))
    if not result.wasSuccessful():sys.exit(1)

if __name__=='__main__':main()
