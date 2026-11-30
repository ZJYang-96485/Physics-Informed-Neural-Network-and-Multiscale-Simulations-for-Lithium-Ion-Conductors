"""Independent MIC and periodic-graph verification, no ML or DFT execution."""
import numpy as np
import unittest
from pymatgen.core import Lattice, Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
from src.transport.checkpoint18_geometry import (
    PeriodicEdge as E, minimum_image, certified_image_search, enumerate_edges,
    graph_topology, symmetry_site_maps, symmetry_orbit, line_clearance)


def paired(*edges):
    return set(edges) | {e.reverse() for e in edges}


def test_skew_mic_rejects_fractional_rounding():
    A = np.array([[3, 0, 0], [2.9, .3, 0], [0, 0, 4.]])
    delta = np.array([.49, .49, 0])
    robust = minimum_image(A, [0, 0, 0], delta)[0, 0]
    independent, shift = certified_image_search(A, delta)
    np.testing.assert_allclose(np.linalg.norm(robust), np.linalg.norm(independent), atol=1e-12, rtol=0)
    assert np.linalg.norm(robust) < np.linalg.norm((delta-np.rint(delta))@A)/5


def test_random_skew_images_match_certified_search():
    for seed in range(20):
        rng = np.random.default_rng(seed)
        A = np.diag(rng.uniform(2, 8, 3))
        A[1, 0], A[2, :2] = rng.uniform(-4, 4), rng.uniform(-4, 4, 2)
        for delta in rng.uniform(-3, 3, (10, 3)):
            robust = minimum_image(A, np.zeros(3), delta)[0, 0]
            independent, shift = certified_image_search(A, delta)
            np.testing.assert_allclose(np.linalg.norm(robust), np.linalg.norm(independent), atol=1e-9, rtol=0)


def test_periodic_rank_and_reverse_requirements():
    assert graph_topology(1, paired(E(0, 0, (1, 0, 0))))['max_component_dimension'] == 1
    graph = paired(E(0, 0, (1, 0, 0)), E(0, 0, (0, 1, 0)), E(0, 0, (0, 0, 1)))
    assert graph_topology(1, graph)['max_component_dimension'] == 3
    # Finite pair with a periodic edge alone is a dimer, not a percolating chain.
    assert graph_topology(2, paired(E(0, 1, (1, 0, 0))))['max_component_dimension'] == 0
    chain = paired(E(0, 1, (1, 0, 0)), E(0, 1, (0, 0, 0)))
    assert graph_topology(2, chain)['max_component_dimension'] == 1
    with unittest.TestCase().assertRaisesRegex(ValueError, 'reverse'):
        graph_topology(2, {E(0, 1, (0, 0, 0))})


def test_disconnected_chains_are_not_a_sheet():
    graph = paired(E(0, 0, (1, 0, 0)), E(1, 1, (0, 1, 0)))
    result = graph_topology(2, graph)
    assert result['quotient_component_count'] == 2
    assert result['component_dimensions'] == [1, 1]
    assert result['max_component_dimension'] == 1


def test_non_axis_aligned_chain_is_one_dimensional():
    result = graph_topology(1, paired(E(0, 0, (1, 1, 0))))
    assert result['max_component_dimension'] == 1
    assert result['components'][0]['axis_projections'] == [True, True, False]


def test_cubic_symmetry_orbits_and_periodic_self_hops():
    s = Structure(Lattice.cubic(3), ['Li'], [[0, 0, 0]])
    indices, edges = enumerate_edges(s, cutoff_A=3.01)
    assert len(edges) == 6
    ops = SpacegroupAnalyzer(s).get_symmetry_operations(cartesian=False)
    maps = symmetry_site_maps(s, indices, ops)
    orbit = symmetry_orbit(E(0, 0, (1, 0, 0)), maps)
    assert len(orbit) == 3
    assert set(e.canonical_undirected() for e in edges) == orbit


def test_clearance_proxy_has_documented_host_only_definition():
    s = Structure(Lattice.cubic(10), ['Li', 'Li', 'O'], [[0, .2, 0], [.4, .2, 0], [.2, .3, 0]])
    np.testing.assert_allclose(line_clearance(s, [0, 1], E(0, 1, (0, 0, 0)), 101), 1., atol=1e-12, rtol=0)


def test_invalid_cell_is_rejected():
    for bad in [np.zeros((3, 3)), np.full((3, 3), np.nan)]:
        with unittest.TestCase().assertRaises(ValueError):
            minimum_image(bad, [0, 0, 0], [.1, 0, 0])


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(unittest.FunctionTestCase(value) for name, value in globals().copy().items()
                              if name.startswith('test_') and callable(value))


if __name__ == '__main__':
    unittest.main()
