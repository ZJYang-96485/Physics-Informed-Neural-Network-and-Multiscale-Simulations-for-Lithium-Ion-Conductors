import itertools,unittest
import numpy as np
from src.transport.checkpoint18_geometry import PeriodicEdge,graph_topology
from src.transport.checkpoint18_winding_lattice import (
    winding_lattice_invariants,audit_periodic_lift,finite_torus_component_prediction)


def explicit_torus_components(n,edges,L):
    points=[(i,*r) for i in range(n) for r in itertools.product(range(L),repeat=3)]
    adjacency={p:set() for p in points}
    for p in points:
        for e in edges:
            if e.source==p[0]:
                q=(e.target,*tuple((p[a+1]+e.image[a])%L for a in range(3)))
                adjacency[p].add(q)
    unseen=set(points);count=0
    while unseen:
        count+=1;todo=[unseen.pop()]
        while todo:
            for q in adjacency[todo.pop()]:
                if q in unseen:unseen.remove(q);todo.append(q)
    return count


class ExactWindingLattice(unittest.TestCase):
    def edges(self,vectors):
        f=[PeriodicEdge(0,0,tuple(v)) for v in vectors]
        return tuple(set(f+[e.reverse() for e in f]))

    def test_rank_three_can_have_two_or_four_interleaved_lifts(self):
        for vectors,factors,components in [([(2,0,0),(0,1,0),(0,0,1)],[1,1,2],2),
            ([(2,0,0),(0,2,0),(0,0,1)],[1,2,2],4)]:
            out=winding_lattice_invariants(vectors)
            self.assertEqual(out['integer_rank'],3);self.assertEqual(out['Smith_nonzero_factors'],factors)
            result=audit_periodic_lift(1,self.edges(vectors))
            self.assertEqual(result['infinite_lift_components'],components)
            self.assertFalse(result['infinite_lift_connected'])

    def test_full_rank_diagonal_generators_can_be_primitive_without_axis_hops(self):
        vectors=[(1,1,0),(0,1,1),(1,1,1)]
        self.assertEqual(winding_lattice_invariants(vectors)['Smith_nonzero_factors'],[1,1,1])
        self.assertTrue(audit_periodic_lift(1,self.edges(vectors))['infinite_lift_connected'])

    def test_low_rank_has_infinite_components_even_when_torsion_is_finite(self):
        out=winding_lattice_invariants([(2,2,0),(0,4,0)])
        self.assertEqual(out['integer_rank'],2);self.assertEqual(out['Smith_nonzero_factors'],[2,4])
        self.assertEqual(out['torsion_order'],8);self.assertTrue(out['infinitely_many_lift_components'])
        self.assertIsNone(out['infinite_lift_component_count_per_connected_quotient'])
        self.assertEqual(winding_lattice_invariants([])['free_integer_directions'],3)

    def test_integer_divisor_prediction_matches_explicit_periodic_tori_and_exposes_aliasing(self):
        fixtures=[[(2,0,0),(0,1,0),(0,0,1)],[(2,0,0),(0,2,0),(0,0,1)],
                  [(2,2,0),(0,4,0)],[(1,1,0)],[(1,1,0),(0,1,1),(1,1,1)]]
        for vectors in fixtures:
            edges=self.edges(vectors)
            for L in [2,3,4,5]:
                self.assertEqual(finite_torus_component_prediction(vectors,L),explicit_torus_components(1,edges,L))
        self.assertEqual(finite_torus_component_prediction(fixtures[0],2),2)
        self.assertEqual(finite_torus_component_prediction(fixtures[0],3),1)

    def test_multiple_quotient_components_are_never_combined_into_a_connected_lift(self):
        base=self.edges([(1,0,0),(0,1,0),(0,0,1)])
        edges=tuple(base)+tuple(PeriodicEdge(1,1,e.image) for e in base)
        out=audit_periodic_lift(2,edges)
        self.assertEqual(out['infinite_lift_components'],2);self.assertFalse(out['infinite_lift_connected'])

    def test_exact_huge_integers_no_float_rounding_and_explicit_work_limit(self):
        m=10**20+3
        out=winding_lattice_invariants([(m,0,0),(0,m,0),(0,0,m)])
        self.assertEqual(out['torsion_order'],m**3);self.assertEqual(out['Smith_nonzero_factors'],[m,m,m])
        with self.assertRaises(ValueError):winding_lattice_invariants([[1.,0.,0.]])
        with self.assertRaises(ValueError):winding_lattice_invariants([(2,0,0),(0,2,0),(0,0,2)],max_minor_evaluations=1)

    def test_generators_and_integer_basis_changes_preserve_translation_index(self):
        rows=np.array([(2,0,0),(1,3,0),(0,1,2)],dtype=object)
        base=winding_lattice_invariants(rows)
        B=np.array([[1,2,0],[0,1,1],[0,0,1]],dtype=object)
        alternatives=[rows[::-1],-rows,rows@B,np.vstack([rows,rows[0]+2*rows[1],3*rows[2]-rows[1]])]
        for vectors in alternatives:
            current=winding_lattice_invariants(vectors)
            self.assertEqual(current['Smith_nonzero_factors'],base['Smith_nonzero_factors'])
            self.assertEqual(current['torsion_order'],12)


if __name__=='__main__':unittest.main()
