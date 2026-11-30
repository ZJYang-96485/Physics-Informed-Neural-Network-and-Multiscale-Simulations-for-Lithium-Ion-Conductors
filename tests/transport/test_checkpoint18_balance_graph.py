"""Global equilibrium consistency includes parallel and winding paths."""
import unittest
import numpy as np
from src.transport.checkpoint18_geometry import PeriodicEdge
from src.transport.checkpoint18_balance_graph import audit_log_rate_network
from src.transport.checkpoint18_tst import KB_EV


def triangle():
    direct=[PeriodicEdge(0,1,(0,0,0)),PeriodicEdge(1,2,(0,0,0)),PeriodicEdge(2,0,(1,0,0))]
    return tuple(direct+[edge.reverse() for edge in direct])


class GlobalBalance(unittest.TestCase):
    def test_one_global_free_energy_satisfies_every_cycle(self):
        edges=triangle();G=np.array([.02,.03,-.01]);T=350.
        log_rates=np.array([10.-(.2+(G[e.target]-G[e.source])/2)/(KB_EV*T) for e in edges])
        result=audit_log_rate_network(3,edges,log_rates,G,T)
        self.assertTrue(result['rate_ratios_integrable'])
        self.assertTrue(result['matches_provided_node_free_energies'])
        self.assertLess(result['maximum_cycle_log_affinity'],1e-13)
        self.assertEqual(result['geometric_max_component_dimension'],1)

    def test_path_specific_state_spectra_can_create_a_false_equilibrium_cycle(self):
        edges=triangle();log_rates=np.array([0.,0.,0.,np.log(2),np.log(2),np.log(2)])
        result=audit_log_rate_network(3,edges,log_rates)
        self.assertFalse(result['rate_ratios_integrable'])
        self.assertAlmostEqual(result['maximum_cycle_log_affinity'],np.log(8),places=12)

    def test_periodic_self_edges_detect_external_driving(self):
        edges=(PeriodicEdge(0,0,(1,0,0)),PeriodicEdge(0,0,(-1,0,0)))
        self.assertTrue(audit_log_rate_network(1,edges,[2.,2.])['rate_ratios_integrable'])
        driven=audit_log_rate_network(1,edges,[2.1,1.9])
        self.assertFalse(driven['rate_ratios_integrable'])
        self.assertAlmostEqual(driven['maximum_cycle_log_affinity'],.2,places=12)

    def test_integrable_ratios_can_still_disagree_with_supplied_thermodynamics(self):
        edges=triangle();G=np.array([0.,.01,.02]);T=300.
        logs=[-(G[e.target]-G[e.source])/(2*KB_EV*T) for e in edges]
        result=audit_log_rate_network(3,edges,logs,np.zeros(3),T)
        self.assertTrue(result['rate_ratios_integrable'])
        self.assertFalse(result['matches_provided_node_free_energies'])
        with self.assertRaises(ValueError):audit_log_rate_network(3,edges[:-1],logs[:-1])


if __name__=='__main__':unittest.main()
