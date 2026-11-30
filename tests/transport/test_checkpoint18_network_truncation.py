import unittest
import numpy as np
from src.transport.checkpoint18_geometry import PeriodicEdge
from src.transport.checkpoint18_periodic_corrector import reversible_periodic_diffusion
from src.transport.checkpoint18_network_truncation import bound_missing_reversible_events


def fixture():
    f=np.array([[0.,0,0],[.25,0,0],[.5,0,0],[.75,0,0]])
    A=np.diag([4.,5.,6.]);pi=np.array([.1,.2,.3,.4])
    forward=[PeriodicEdge(i,(i+1)%4,(int(i==3),0,0)) for i in range(4)]
    edges=tuple(forward+[e.reverse() for e in forward]);conductances=[.2,.5,.8,.3]
    rates=np.array([c/pi[e.source] for e,c in zip(edges,conductances*2)])
    omitted=(PeriodicEdge(0,2,(0,0,0)),PeriodicEdge(1,3,(0,1,0)))
    return f,A,pi,edges,rates,omitted,np.array([.4,.7])


def bound(f,A,edges,rates,omitted,upper,**kwargs):
    defaults=dict(same_state_space_equilibrium_verified=True,
        omitted_event_list_complete_verified=True,bound_provenance='hypothetical synthetic conductance limits')
    defaults.update(kwargs)
    return bound_missing_reversible_events(f,A,edges,rates,omitted,upper,
        'synthetic retained network',**defaults)


class TruncationBounds(unittest.TestCase):
    def assert_psd(self,matrix,scale):
        self.assertGreaterEqual(np.linalg.eigvalsh(matrix).min(),-1e-10*scale)

    def test_one_state_winding_pair_is_exact_and_not_double_counted(self):
        retained=(PeriodicEdge(0,0,(1,0,0)),PeriodicEdge(0,0,(-1,0,0)))
        out=bound([[0,0,0]],np.diag([2.,3.,4.]),retained,[5.,5.],
            [PeriodicEdge(0,0,(0,1,0))],[7.])
        np.testing.assert_allclose(out['D_retained_tensor_m2_s'],np.diag([20.,0,0])*1e-20,atol=1e-35)
        np.testing.assert_allclose(out['D_upper_envelope_tensor_m2_s'],np.diag([20.,63.,0])*1e-20,atol=1e-35)
        np.testing.assert_allclose(out['D_trial_upper_tensor_m2_s'],out['D_upper_envelope_tensor_m2_s'],atol=1e-35)

    def test_unequal_probabilities_and_partial_actual_rates_obey_both_bounds(self):
        f,A,pi,edges,rates,omitted,upper=fixture();out=bound(f,A,edges,rates,omitted,upper)
        np.testing.assert_allclose(out['equilibrium_probability'],pi,rtol=1e-12)
        for fractions in [(0.,0.),(.01,.9),(.7,.1),(1.,1.)]:
            extended=list(edges);actual=list(rates)
            for e,c,alpha in zip(omitted,upper,fractions):
                if alpha:
                    extended.extend([e,e.reverse()]);actual.extend([alpha*c/pi[e.source],alpha*c/pi[e.target]])
            D=reversible_periodic_diffusion(f,A,extended,actual,'synthetic actual sub-envelope')['D_tensor_m2_s']
            scale=np.max(abs(out['D_trial_upper_tensor_m2_s']))
            self.assert_psd(D-out['D_retained_tensor_m2_s'],scale)
            self.assert_psd(out['D_upper_envelope_tensor_m2_s']-D,scale)
            self.assert_psd(out['D_trial_upper_tensor_m2_s']-D,scale)
        self.assertGreater(np.trace(out['D_trial_upper_tensor_m2_s']-out['D_upper_envelope_tensor_m2_s']),1e-22)

    def test_zero_budget_recovers_retained_and_empty_list_supported(self):
        f,A,pi,edges,rates,omitted,upper=fixture()
        for extra,budget in [(omitted,np.zeros(2)),((),[])]:
            out=bound(f,A,edges,rates,extra,budget)
            np.testing.assert_allclose(out['D_retained_tensor_m2_s'],out['D_upper_envelope_tensor_m2_s'],atol=1e-35)
            np.testing.assert_allclose(out['trial_omission_budget_tensor_m2_s'],0,atol=0)

    def test_rotation_rate_scaling_and_bounded_site_gauge(self):
        f,A,pi,edges,rates,omitted,upper=fixture();reference=bound(f,A,edges,rates,omitted,upper)
        angle=.39;R=np.array([[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1.]])
        offsets=np.array([[.1,-.03,.02],[-.07,.04,0],[.02,.01,-.01],[0,-.02,.03]])
        out=bound(f+offsets@np.linalg.inv(A),A@R.T,edges,rates*13,omitted,upper*13)
        for key in ['D_retained_tensor_m2_s','D_upper_envelope_tensor_m2_s','D_trial_upper_tensor_m2_s']:
            np.testing.assert_allclose(out[key],13*R@reference[key]@R.T,rtol=1e-11,atol=1e-33)

    def test_requires_actual_boolean_scientific_approvals_and_provenance(self):
        f,A,pi,edges,rates,omitted,upper=fixture()
        for value in [False,'True',1,np.nan]:
            for name in ['same_state_space_equilibrium_verified','omitted_event_list_complete_verified']:
                with self.assertRaises(ValueError):bound(f,A,edges,rates,omitted,upper,**{name:value})
        with self.assertRaises(ValueError):bound(f,A,edges,rates,omitted,upper,bound_provenance='')

    def test_rejects_duplicate_present_unmapped_and_invalid_bounds(self):
        f,A,pi,edges,rates,omitted,upper=fixture()
        for extra,budget in [(omitted+omitted[:1],[.4,.7,.4]),
            ([omitted[0],omitted[0].reverse()],[.4,.4]),([edges[0]],[.4]),
            ([PeriodicEdge(4,0,(0,0,0))],[.4]),([PeriodicEdge(0,0,(0,0,0))],[.4]),
            (omitted,[-1,.7]),(omitted,[np.nan,.7]),(omitted,[complex(1,1),.7])]:
            with self.assertRaises(ValueError):bound(f,A,edges,rates,extra,budget)

    def test_no_claim_of_material_rates_completeness_or_predictive_features(self):
        f,A,pi,edges,rates,omitted,upper=fixture();out=bound(f,A,edges,rates,omitted,upper)
        for key in ['independent_material_rates_supplied_by_this_function',
            'physical_network_completeness_verified_by_this_function','predictive_input_eligible_for_same_target']:
            self.assertFalse(out[key])

    def test_rejects_disconnected_or_driven_retained_quotient(self):
        f,A,pi,edges,rates,omitted,upper=fixture()
        with self.assertRaises(ValueError):bound(f,A,edges[:1]+(edges[0].reverse(),),rates[[0,4]],omitted,upper)
        driven=rates.copy();driven[0]*=1.1
        with self.assertRaises(ValueError):bound(f,A,edges,driven,omitted,upper)

    def test_rejects_complex_geometry_or_retained_rates(self):
        f,A,pi,edges,rates,omitted,upper=fixture()
        for ff,AA,rr in [(f.astype(complex),A,rates),(f,A.astype(complex),rates),(f,A,rates.astype(complex))]:
            with self.assertRaises(ValueError):bound(ff,AA,edges,rr,omitted,upper)


if __name__=='__main__':unittest.main()
