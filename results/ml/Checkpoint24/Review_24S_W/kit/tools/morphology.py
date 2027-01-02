"""Read-only virtual 50 nm sections, uniform and size-broadened controls.

The power diagram minimizes ||diag(a,1,1)(x-site)||^2 - w (um^2).
A binary weight mixture changes the size distribution without moving sites,
the outer surface or the slot. The weight scale is not a grain radius.
Defaults were explored on development seed 240700. Never use its results
as independent validation. This is geometry, not crystal orientation or flux.
"""
import argparse
import csv
from pathlib import Path
import sys

import sections as sec
import numpy as np
from scipy.spatial import cKDTree

COLUMNS = ("seed", "model", "sites", "boosted", "scale_um", "x_weight",
           "phase_px", "neighbors", "used_sites", "contact_pairs", "gb_grid_um2",
           "normal", "profiles", "q10_um", "q50_um", "q90_um",
           "delta_q10_pct", "delta_q50_pct", "delta_q90_pct")


def weights(n, seed, fraction=.10, scale=.35):
    """Two groups with power weights 0 and scale squared, independent of order in space."""
    if not (1 <= n <= 20000 and 0 <= fraction <= 1 and 0 <= scale <= 2):
        raise ValueError("Check site count and weights")
    perm = np.random.default_rng([seed, 240501]).permutation(n)
    w = np.zeros(n)
    w[perm[:round(fraction*n)]] = scale**2
    return w


def owner(points, sites, w, x_weight=.45):
    """Exact power assignment by adding a fourth coordinate to Euclidean sites."""
    if not 0 < x_weight <= 10:
        raise ValueError("Invalid anisotropy")
    metric = np.array([x_weight, 1., 1.])
    tree = cKDTree(np.column_stack((sites*metric, np.sqrt(w.max()-w))))
    return tree.query(np.column_stack((points*metric, np.zeros(len(points)))),
                      workers=1)[1]


def labels(sites, w, phase, x_weight=.45):
    t = -2 + sec.PITCH*(np.arange(80)+.5+phase)
    active = sec.solid(*np.ix_(t, t, t))
    a = np.full(active.shape, -1, dtype=np.int32)
    a[active] = owner(t[np.argwhere(active)], sites, w, x_weight)
    return a


def contacts(a, n):
    """Distinct label pairs and staircased area, counting each internal grid face once."""
    pairs = []
    for k in range(3):
        t = np.moveaxis(a, k, 0)
        u, v = t[:-1], t[1:]
        both = (u >= 0) & (v >= 0) & (u != v)
        i, j = u[both], v[both]
        pairs.append(np.minimum(i, j)*n + np.maximum(i, j))
    ids = np.concatenate(pairs)
    return int(len(np.unique(ids))), len(ids)*sec.PITCH**2


def study(root, seed, n, fraction, scale, x_weight, neighbors):
    # Pin all source bytes before using the 24Q Site 5 summary.
    ref = sec.inputs(root)[2][[0,2,4]]
    power = weights(n, seed, fraction, scale)
    sites = sec.seeds(n, seed)
    for phase in (-.25, .25):
        for name, w in [('uniform', np.zeros(n)), ('power', power)]:
            a = labels(sites, w, phase, x_weight)
            if name == "uniform":
                mask = a >= 0
            else:
                assert np.array_equal(a >= 0, mask)
            used = len(np.unique(a[mask]))
            edges, area = contacts(a, n)
            # Counts are visible site IDs, not necessarily connected three-dimensional grains.
            meta = [seed, name, n, int(np.count_nonzero(w)), scale if name == 'power' else 0,
                    x_weight, phase, neighbors, used, edges, round(area,6)]
            counts = [sec.counts(a, axis, neighbors) for axis in range(3)]
            for axis, c in zip(('x','y','z','pooled'),counts+[np.concatenate(counts)]):
                m, q = sec.quant(c)
                v = q[[0,2,4]]
                yield [*meta, axis, m, *np.round(v,7), *np.round(100*(v/ref-1),5)]


def test():
    pts = np.array([[0.,0.,0.], [.29,.12,.34], [1.,-.5,1.]])
    sites = np.array([[0.,.3,0.], [.7,-.2,.2], [-.2,.2,.3]])
    w = np.array([0., .16, .01])
    for wi in [w, w*0, w+2.]:
        d = np.sum(((pts[:,None,:]-sites)*[.45,1.,1.])**2,axis=2)-wi
        assert np.array_equal(owner(pts, sites, wi),d.argmin(axis=1))
    arr = np.array([[[0,1],[0,1]],[[-1,-1],[0,2]]])
    count, area = contacts(arr,3)
    assert count == 3 and np.isclose(area,4*sec.PITCH**2)
    assert np.count_nonzero(weights(800, 240700)) == 80


def main():
    if not __debug__:
        raise ValueError("Use ordinary Python, without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--q", type=Path, help="Local 24Q review folder")
    g.add_argument("--self-test", action="store_true")
    parser.add_argument("--seed", type=int, default=240700)
    parser.add_argument("--sites", type=int, default=800)
    parser.add_argument("--fraction", type=float, default=.10)
    parser.add_argument("--scale", type=float, default=.35, help="Weight scale in um")
    parser.add_argument("--x-weight", type=float, default=.45)
    parser.add_argument("--neighbors", type=int, choices=(4,8), default=4)
    a = parser.parse_args()
    test()
    if a.self_test:
        print("PASS power assignment and contact counting")
        return
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(COLUMNS)
    out.writerows(study(a.q.resolve(), a.seed, a.sites, a.fraction, a.scale, a.x_weight, a.neighbors))


if __name__ == "__main__":
    main()
