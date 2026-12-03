"""Integration checks of sampling, physical acceptance, gates and preservation.

These tests validate the declared calculation and decision, not an expectation
that a specimen will pass RVE qualification. No physical cases are rerun.
"""
import sys,json,time,unittest
from datetime import datetime
sys.dont_write_bytecode=True
import numpy as np
import pandas as pd
from preflight import OUT,ROOT,sha,verify
from study_common import load_image,load_roi,mask_for,mask_hash

class QualificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=json.loads((OUT/'RVE_protocol_v1.json').read_text())
        cls.s=json.loads((OUT/'scientific_summary.json').read_text())
        cls.plan=pd.read_csv(OUT/'case_manifest.csv')
        cls.r=pd.read_csv(OUT/'per_ROI_transport_results.csv')
        cls.m=pd.read_csv(OUT/'resource_memory_log.csv')

    def test_preservation_and_preregistration(self):
        verify()
        for name,digest in self.p['preregistration_file_hashes'].items():self.assertEqual(sha(OUT/name),digest)
        first=min(datetime.fromisoformat(t) for t in self.r.attempt_started_UTC)
        self.assertLess(datetime.fromisoformat(self.p['frozen_UTC']),first)
        self.assertEqual(sha(ROOT/self.p['existing_solver_path']),self.p['existing_solver_sha256'])

    def test_octant_sampling_and_physical_scale(self):
        d=pd.read_csv(OUT/'roi_sampling_manifest.csv')
        self.assertEqual(len(d),24)
        self.assertEqual(set(d.size_vox),{96,112,126})
        occupancy=np.zeros((252,252,252),np.uint8)
        for r in d.itertuples():
            bits=[int(v) for v in r.octant[1:]]
            expected=[126*b+(126-r.size_vox)//2 for b in bits]
            self.assertEqual([r.origin_z,r.origin_y,r.origin_x],expected)
            self.assertAlmostEqual(r.side_um,r.size_vox*.398)
            if r.size_vox==126:
                z,y,x=expected;occupancy[z:z+126,y:y+126,x:x+126]+=1
        self.assertTrue(np.all(occupancy==1))
        self.assertAlmostEqual(self.p['imaged_thickness_um'],252*.398)
        self.assertLess(self.p['imaged_thickness_um'],self.p['nominal_coating_thickness_um'])

    def test_all_cases_and_failures_retained(self):
        self.assertTrue(self.plan.case_id.is_unique and self.r.case_id.is_unique)
        accept=pd.read_csv(OUT/'solver_acceptance_log.csv')
        self.assertEqual(set(accept.case_id),set(self.plan.case_id))
        self.assertTrue(set(self.r.case_id)<=set(self.plan.case_id))
        self.assertEqual(self.plan.stage.value_counts().to_dict(),dict(primary=72,CBD=24,BC=24,segmentation=12))
        self.assertEqual(int(accept.accepted.sum()),self.s['accepted_cases'])
        self.assertEqual(len(self.r),self.s['attempted_cases'])
        self.assertEqual(self.s['planned_cases'],132)

    def test_source_registration_and_original_masks(self):
        reg=pd.read_csv(OUT/'source_registry.csv')
        arrays={}
        for recon,digest in self.p['source_sha256'].items():
            rows=self.plan[self.plan.reconstruction==recon]
            path=ROOT/rows.source_file.iloc[0]
            self.assertEqual(sha(path),digest)
            arrays[recon]=load_image(path)
        self.assertTrue(np.array_equal(arrays['w001']==1,arrays['w099']==1))
        self.assertEqual(len(reg),2)
        # Each distinct declared ROI/scenario is checked once, independent of axis.
        for r in self.plan.drop_duplicates(['reconstruction','roi_id','scenario']).itertuples():
            a=arrays[r.reconstruction][r.origin_z:r.origin_z+r.size_vox,r.origin_y:r.origin_y+r.size_vox,r.origin_x:r.origin_x+r.size_vox]
            mask=mask_for(a,r.scenario)
            self.assertEqual(mask_hash(mask),r.mask_sha256)
            self.assertFalse(np.any(mask&(a==1)))

    def test_accepted_numerical_results(self):
        r=self.r[self.r.accepted]
        self.assertTrue((r.status=='converged').all())
        self.assertTrue((r.CG_info==0).all())
        self.assertTrue((r.unknowns<=1500000).all())
        self.assertTrue((r.iterations<=3000).all())
        for c in ['flux_balance_relative','energy_flux_relative']:self.assertTrue((r[c]<=2e-5).all())
        self.assertTrue((r.linear_residual_relative<=1.01e-8).all())
        self.assertTrue((r.concentration_min>=-1e-7).all())
        self.assertTrue((r.concentration_max<=1+1e-7).all())
        self.assertTrue((r.factor>=0).all())
        self.assertTrue((r.factor<=r.total_accessible_fraction+1e-7).all())
        self.assertTrue((r.tau_factor>=1-1e-7).all())
        self.assertEqual(set(r.solver_sha256),{self.p['existing_solver_sha256']})

    def test_resource_limits_and_accounting(self):
        r=self.r;state=json.loads((OUT/'run_state.json').read_text())
        self.assertAlmostEqual(float(r.charged_attempt_seconds.sum()),state['charged_wall_seconds'],places=6)
        self.assertLessEqual(state['charged_wall_seconds'],1800)
        good=r[r.accepted]
        self.assertTrue((good.charged_attempt_seconds<=90).all())
        self.assertTrue((good.resource_max_estimated_or_sampled_fraction<=.5).all())
        self.assertTrue((good.resource_poll_samples>0).all())
        self.assertTrue((good.resource_peak_worker_RSS_bytes>0).all())
        self.assertTrue((good.estimated_solver_peak_bytes<=.5*good.resource_available_at_start_bytes).all())
        self.assertTrue((self.m.max_estimated_or_sampled_fraction<=.5).all())

    def test_pairing_and_sensitivity_decisions(self):
        raw=self.r.set_index('case_id')
        for filename in ['paired_CBD_reconstruction_comparison.csv','boundary_condition_sensitivity_summary.csv']:
            d=pd.read_csv(OUT/filename);self.assertEqual(len(d),24)
            for r in d.itertuples():
                a,b=raw.loc[r.reference_case_id],raw.loc[r.comparison_case_id]
                for col in ['roi_id','origin_z','origin_y','origin_x','size_vox','axis','source_AM_fraction']:self.assertEqual(a[col],b[col])
                expected=abs(a.factor-b.factor)/max(abs(a.factor),abs(b.factor))
                self.assertAlmostEqual(r.symmetric_relative_difference,expected)
                self.assertEqual(r.robustness_pass,bool(a.accepted and b.accepted and expected<=.05))
                if filename.startswith('boundary'):self.assertEqual(a.mask_sha256,b.mask_sha256)

    def test_size_and_spatial_summaries(self):
        c=pd.read_csv(OUT/'ROI_size_convergence_summary.csv')
        self.assertEqual(len(c),48);self.assertEqual(int(c.promotion_pair.sum()),24)
        for r in c.itertuples():
            delta=abs(r.f_large-r.f_small)/max(abs(r.f_large),abs(r.f_small))
            self.assertAlmostEqual(r.delta_size,delta)
            self.assertEqual(r.passed,bool(r.both_numerically_accepted and delta<=.05))
        d=pd.read_csv(OUT/'spatial_block_summary.csv')
        for r in d.itertuples():
            values=self.r[(self.r.stage==r.stage)&(self.r.reconstruction==r.reconstruction)&(self.r.side_bc==r.side_bc)&(self.r.size_vox==r.size_vox)&(self.r.axis==r.axis)].factor
            self.assertEqual(r.n_planned,8);self.assertEqual(r.n_reported_finite,len(values))
            self.assertAlmostEqual(r.mean,float(values.mean()))
            self.assertAlmostEqual(r.median,float(values.median()))
            self.assertAlmostEqual(r.standard_deviation,float(values.std(ddof=1)))
            self.assertAlmostEqual(r.relative_range,float((values.max()-values.min())/values.max()))

    def test_segmentation_gate_and_AM_preservation(self):
        seg=self.r[self.r.stage=='segmentation']
        self.assertTrue(set(seg.octant)<={'O000','O111'})
        self.assertTrue((seg.dilation_into_original_AM_voxels==0).all())
        if len(seg):
            self.assertTrue(self.r[self.r.stage=='primary'].accepted.all())
            self.assertTrue(self.s['segmentation_gate'].startswith('permitted'))
            required=self.r[self.r.stage!='segmentation']
            self.assertLess(max(required.sequence),min(seg.sequence))

    def test_gates_and_evidence_scope(self):
        g=pd.read_csv(OUT/'RVE_acceptance_gates.csv').set_index('gate')
        self.assertEqual(len(g),6)
        c=pd.read_csv(OUT/'ROI_size_convergence_summary.csv');c=c[c.promotion_pair]
        spatial=pd.read_csv(OUT/'spatial_block_summary.csv')
        spatial=spatial[(spatial.stage=='primary')&(spatial.size_vox==126)]
        bc=pd.read_csv(OUT/'boundary_condition_sensitivity_summary.csv')
        cbd=pd.read_csv(OUT/'paired_CBD_reconstruction_comparison.csv')
        required=self.r[self.r.stage!='segmentation']
        independent=[(120,int((~required.accepted).sum())),(24,int((~c.passed).sum())),
            (3,int((~spatial.location_gate_pass).sum())),(24,int((~bc.robustness_pass).sum())),
            (24,int((~cbd.robustness_pass).sum())),(1,1)]
        for (_,row),(count,failed) in zip(g.iterrows(),independent):
            self.assertEqual(row.checks,count);self.assertEqual(row.failed,failed)
            self.assertEqual(row.passed,failed==0)
        core=bool(g.passed.iloc[:3].all())
        expected='NO-GO' if not core else 'CONDITIONAL' if not g.passed.iloc[3:5].all() else 'GO'
        self.assertTrue(self.s['decision'].startswith(expected))
        self.assertFalse(self.s['whole_coating_property_qualified'])
        self.assertFalse(self.s['full252_solve_performed'])
        self.assertFalse(self.s['octants_are_independent_specimens'])
        self.assertEqual(self.s['independent_specimens'],1)
        self.assertEqual(self.s['new_ML_training_rows'],0)
        self.assertTrue(self.p['criteria']['no_inferential_CIs'])
        self.assertFalse(self.p['D0_assigned'])
        self.assertTrue(json.loads((OUT/'analytical_test_results.json').read_text())['successful'])

    def test_controller_budget_and_memory_boundaries(self):
        from run_study import budget_allows,memory_allows
        self.assertTrue(budget_allows(1708));self.assertFalse(budget_allows(1708.01))
        self.assertTrue(memory_allows(500,1000));self.assertFalse(memory_allows(501,1000))

def main():
    start=time.monotonic()
    with (OUT/'qualification_test_log.txt').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(QualificationTests))
    data=dict(successful=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),seconds=time.monotonic()-start,calculation_mode='integrity and saved-result verification;no transport or training rerun')
    (OUT/'qualification_test_results.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data,indent=2))
    if not result.wasSuccessful():print((OUT/'qualification_test_log.txt').read_text());raise SystemExit(1)
if __name__=='__main__':main()
