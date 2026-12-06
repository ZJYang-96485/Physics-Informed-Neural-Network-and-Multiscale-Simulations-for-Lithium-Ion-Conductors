"""No-fit tests for leakage, posterior integrity, budget lineage and scientific contracts."""
import unittest,gc
import numpy as np,pandas as pd,pdfplumber
from PIL import Image
from common import *
environment()
import models
from train import data,split
class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d,cls.z,cls.r=data();cls.lookup={s:i for i,s in enumerate(cls.d.source_record_id)};cls.models=list((OUT/'jobs').glob('*/outer/*/model.json'))+list((OUT/'jobs').glob('*/inner/*/model.json'));cls.GP=list(OUT.glob('jobs/**/GP*/model.json'))+list(OUT.glob('learning/**/GP/**/model.json'))+list(OUT.glob('acquisition/**/GP_*/model.json'))+list(OUT.glob('calibration/*/model.json'))
    def test_frozen_population(self):
        self.assertEqual(sha(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv'),sha(M/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv'));self.assertEqual(len(self.d),1681);self.assertEqual(self.d.source_record_id.nunique(),1681);self.assertEqual(len(self.z),1681)
    def test_original_locks(self):
        for f in ['locked_outer_splits.csv','locked_inner_splits.csv','group_registry.csv']:self.assertEqual(sha(OUT/f),sha(M/f))
    def test_target_contract(self):
        self.assertEqual(set(self.d.mobile_ion),{'Li'});self.assertFalse(self.d.strict_directional_barrier_qualified.any());self.assertTrue((self.d.units=='eV').all());self.assertTrue(self.d.target_definition.str.contains('max-minus-min').all());self.assertEqual(self.d.family.notna().sum(),0)
    def test_all_outer_partitions(self):
        for s in ['framework','host_chemistry','alternative']:
            test=[]
            for k in range(3):
                tr,te,_,g=split(s,k,self.d,self.r);self.assertFalse(set(g[tr])&set(g[te]));test.extend(te)
            self.assertEqual(sorted(test),list(range(1681)))
    def test_reproduced_scores(self):
        q=pd.read_csv(OUT/'22M_reproduced_scores.csv');v=q.query("scheme=='host_chemistry'").set_index('model');self.assertAlmostEqual(v.loc['AIGINN','group_MAE_eV'],.24410461455,places=8);self.assertAlmostEqual(v.loc['Median','group_MAE_eV'],.507852199586,places=8);self.assertLess(pd.read_csv(OUT/'22M_saved_model_replay.csv').max_difference_eV.max(),2e-5)
    def test_model_inputs_and_train_lineage(self):
        for p in self.models:
            s=js(p);self.assertTrue(set(s['features'])<=set(js(OUT/'refinement_feature_blocks.json')['BVSE']));self.assertFalse(set(s['features'])&{'material_id','formula','target_eV','structure_group','source_record_id','publication_id'});self.assertEqual(set(s['training_ids']),set(s['transform_fit_ids']));self.assertEqual(s['dataset_sha256'],sha(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv'))
            self.assertFalse(set(s.get('epoch_train_ids',[]))&set(s.get('epoch_validation_ids',[])))
            if 'epoch_train_ids' in s:
                a=[self.lookup[x] for x in s['epoch_train_ids']];b=[self.lookup[x] for x in s['epoch_validation_ids']];self.assertTrue(set(a+b)<=set(self.lookup[x] for x in s['training_ids']));self.assertFalse(set(self.r.host_component.iloc[a])&set(self.r.host_component.iloc[b])) if s['context'].startswith(('host_chemistry','alternative')) else None
    def test_nested_models_never_see_outer_test(self):
        for p in self.models:
            s=js(p);scheme,fold,*_=s['context'].split('/');fold=int(fold)
            if scheme=='deployment':continue
            _,te,_,g=split(scheme,fold,self.d,self.r);ix=[self.lookup[x] for x in s['training_ids']];self.assertFalse(set(g[ix])&set(g[te]))
    def test_every_GP_saved_posterior(self):
        self.assertGreater(len(self.GP),300)
        for p in self.GP:
            s=js(p);m=models.load(p.parent);ix=[self.lookup[x] for x in s['training_ids']];self.assertEqual(len(ix),len(m.est.X_train_));self.assertTrue(np.isfinite(m.est.alpha_).all());self.assertTrue((np.diag(m.est.L_)>0).all());np.testing.assert_allclose(m.est.X_train_[0],m.scaler.transform(self.d.iloc[[ix[0]]][m.names].to_numpy(float))[0]);self.assertAlmostEqual(float(m.est._y_train_mean),float(self.d.target_eV.iloc[ix].mean()),places=8)
            pp,sd=m.predict(self.d.iloc[:1],self.z[:1],True);self.assertTrue(np.isfinite(pp).all() and np.isfinite(sd).all() and (sd>=0).all());del m;gc.collect()
    def test_persisted_outer_replay(self):
        q=pd.concat([pd.read_csv(p) for p in (OUT/'jobs').glob('*/replay.csv')]);self.assertLess(q.max_change.max(),1e-7)
    def test_acquisition_equal_budgets_and_lineage(self):
        for folder in (OUT/'acquisition').iterdir():
            if not folder.is_dir():continue
            q=pd.read_csv(folder/'scores.csv');self.assertEqual(len(q),90);self.assertTrue((q.groupby('fraction').training_groups.nunique()==1).all());a=pd.read_csv(folder/'acquired_groups.csv')
            for p in folder.glob('*/*/GP_*/model.json'):
                s=js(p);strategy=p.parents[2].name;frac=float(p.parents[1].name);expected=set(a[(a.strategy==strategy)&(a.fraction<=frac)].group);self.assertEqual(set(s['training_groups']),expected)
    def test_learning_budget_local_fits(self):
        q=pd.read_csv(OUT/'learning_curve_scores.csv');self.assertEqual(len(q),135)
        for p in (OUT/'learning').glob('*/*/*/inner*/model.json'):
            s=js(p);outer=js(p.parents[1]/'outer/model.json');self.assertTrue(set(s['training_groups'])<set(outer['training_groups']))
    def test_conformal_disjoint_groups(self):
        q=pd.read_csv(OUT/'group_conformal_split_lock.csv')
        for fold,v in q.groupby('fold'):
            a,b,c=[set(v[v.role==k].group) for k in ['proper_train','calibration','test']];self.assertFalse(a&b or a&c or b&c);s=js(OUT/f'calibration/fold{fold}/model.json');self.assertEqual(set(s['training_groups']),a)
        q=pd.read_csv(OUT/'group_conformal_predictions.csv');self.assertTrue((q['rank']<=q.calibration_groups).all());self.assertTrue((q.lower_eV<=q.upper_eV).all())
    def test_external_NO_GO_and_overlap(self):
        s=js(OUT/'external_feasibility.json');self.assertEqual(s['GitHub_records'],619);self.assertEqual(s['Zenodo_records'],621);q=pd.read_csv(OUT/'external_overlap_audit.csv');self.assertFalse(q.strict_directional_eligible.any() or q.profile_range_eligible.any());self.assertEqual(len(q.query("source=='Zenodo' and classification=='UNRESOLVED'")),2);self.assertEqual(js(OUT/'Zenodo_release_delta.json')['same_target'],619)
    def test_neural_nonnegative_and_seed_count(self):
        q=pd.read_csv(OUT/'outer_predictions_per_seed.csv.gz');q=q[q.model.isin(['AIGINN','PhysicalMLP'])];self.assertTrue((q.prediction_eV>=0).all());self.assertTrue((q.groupby(['scheme','fold','block','model','source_record_id']).seed.nunique()==3).all())
    def test_ensemble_inner_weights(self):
        for p in (OUT/'jobs').glob('*/ensemble_weights.json'):
            s=js(p);self.assertFalse(s['outer_test_used']);self.assertAlmostEqual(sum(s['weights']),1.,places=6);self.assertTrue(min(s['weights'])>=0)
    def test_transfer_control(self):
        s=js(OUT/'transfer_cache_provenance.json');self.assertLess(s['bulk_equality_max_difference'],1e-6);q=pd.read_csv(OUT/'transfer_readout_predictions.csv.gz');self.assertEqual(q.encoder.nunique(),2);self.assertTrue((q.groupby(['encoder','block']).source_record_id.nunique()==1681).all());self.assertEqual(len(pd.read_csv(OUT/'transfer_learning_curve_random.csv')),27)
    def test_backbone_pilot_scope(self):
        s=js(OUT/'transfer_backbone_manifest.json');self.assertEqual(s['fit_count'],8);self.assertEqual(s['train_groups'],8);self.assertEqual(s['test_groups'],4)
        for v in s['fits']:
            self.assertFalse(v['convergence_qualified']);self.assertEqual(len(v['updated_state_tensors'])==0,v['mode']=='frozen_bulk');self.assertEqual(v['steps'],32)
    def test_portfolio_unsupported_explicit(self):
        q=pd.read_csv(OUT/'fifteen_material_coverage.csv');self.assertEqual(len(q),15);self.assertEqual((q.predicted_paths>0).sum(),2);self.assertFalse(q.Li_to_Na_validation.any());p=pd.read_csv(OUT/'candidate_predictions_per_seed.csv');self.assertTrue(p.training_parent_seen.all());self.assertEqual(p[p.prospective_geometry].path_id.nunique(),4)
    def test_figure_outputs(self):
        q=pd.read_csv(OUT/'figure_manifest.csv');self.assertEqual(len(q),15)
        for v in q.itertuples():
            for ext in ['png','pdf','svg']:self.assertTrue((OUT/f'figures/{v.stem}.{ext}').exists())
            with pdfplumber.open(OUT/f'figures/{v.stem}.pdf') as pdf:self.assertEqual(len(pdf.pages),1);self.assertEqual(len(pdf.pages[0].images),0)
            with Image.open(OUT/f'figures/{v.stem}.png') as im:self.assertAlmostEqual(im.info['dpi'][0],300,delta=.1)
        with pdfplumber.open(OUT/'Checkpoint22N_Presentation_Figures.pdf') as pdf:self.assertEqual(len(pdf.pages),7)
    def test_reports_have_no_control_characters(self):
        for p in OUT.glob('*.md'):
            bad=[c for c in p.read_text() if ord(c)<32 and c not in '\n\t\r'];self.assertFalse(bad,p.name)
    def test_protocol_and_current_HEAD(self):
        s=js(OUT/'protocol.json');self.assertEqual(s['outer_sha256'],sha(OUT/'locked_outer_splits.csv'));self.assertEqual(s['external_lock_sha256'],sha(OUT/'locked_external_validation.json'));self.assertEqual(subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),js(OUT/'preservation_baseline.json')['git_HEAD'])
def main():
    tick=time.monotonic();suite=unittest.defaultTestLoader.loadTestsFromTestCase(Checks);result=unittest.TextTestRunner(verbosity=2).run(suite);dump('verification_tests.json',dict(completed_UTC=now(),tests=result.testsRun,failures=[str(v[0])+': '+v[1] for v in result.failures],errors=[str(v[0])+': '+v[1] for v in result.errors],passed=result.wasSuccessful(),seconds=time.monotonic()-tick));assert result.wasSuccessful()
if __name__=='__main__':main()
