"""24S signed-field diagnostics, NumPy only. All checks are read-only.

J[x,y,z,3] is in a common physical frame. Volume[x,y,z] is actual solid
volume per cell, zero off support. Use the same units in both grids. Check
coordinate origins, rotations, material IDs, masks and event times separately.
A vector restriction is a volume mean, never a replacement for face integrals.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def volume_array(v):
    v = np.asarray(v, dtype=float)
    require(v.ndim == 3 and np.isfinite(v).all() and (v >= 0).all()
            and 0 < v.sum() < np.inf, 'invalid volume')
    return v


def field_array(j, v):
    j = np.asarray(j, dtype=float)
    require(j.shape == v.shape + (3,), 'expected J[nx,ny,nz,3]')
    require(np.isfinite(j[v > 0]).all(), 'non-finite J in solid')
    return j


def restrict(fine_J, fine_volume, coarse_volume):
    """Co-located nested grids only. Reject support/volume mismatches per block."""
    f, c = volume_array(fine_volume), volume_array(coarse_volume)
    j = field_array(fine_J, f)
    require(all(s % n == 0 for s, n in zip(f.shape, c.shape)), 'non-nested sizes')
    shape = tuple(d for n, s in zip(c.shape, f.shape) for d in (n, s // n))

    def total(x):
        return x.reshape(shape).sum(axis=(1, 3, 5))

    v = total(f)
    require(np.array_equal(v > 0, c > 0) and np.allclose(v, c, rtol=1e-8, atol=0),
            'different support or volume, quantify discrepancy before remapping')
    out = np.zeros(c.shape + (3,))
    for k in range(3):
        weighted = np.where(f > 0, j[..., k], 0.0) * f
        np.divide(total(weighted), v, out=out[..., k], where=v > 0)
    return out


def compare(coarse_J, reference_J, volume, cutoff=0.01):
    """Compare signed components on coincident support. Relative errors use RMS
    of the corresponding reference. None denotes an undefined ratio or angle.
    Directions require both norms > cutoff times reference vector RMS.
    """
    v = volume_array(volume)
    keep = v > 0
    w = v[keep] / v.sum()
    a = field_array(coarse_J, v)[keep]
    b = field_array(reference_J, v)[keep]
    require(np.isfinite(cutoff) and cutoff >= 0, 'invalid angular cutoff')
    mse = w @ ((a - b)**2)
    power = w @ (b**2)
    rms = float(np.sqrt(power.sum()))
    err = float(np.sqrt(mse.sum()))
    la = np.linalg.norm(a, axis=1)
    lb = np.linalg.norm(b, axis=1)
    valid = (la > cutoff*rms) & (lb > cutoff*rms)
    coverage = float(w[valid].sum())
    angle = None
    if coverage:
        ua = a[valid] / la[valid, None]
        ub = b[valid] / lb[valid, None]
        degrees = np.degrees(np.arctan2(np.linalg.norm(np.cross(ua, ub), axis=1),
                                        np.sum(ua*ub, axis=1)))
        angle = float(w[valid] @ degrees / coverage)
    return dict(vector_rms_error=err, reference_rms=rms,
                vector_error_pct=100*err/rms if rms else None,
                xyz_rms_error=np.sqrt(mse).tolist(), xyz_reference_rms=np.sqrt(power).tolist(),
                xyz_error_pct=[float(100*np.sqrt(m/p)) if p else None
                               for m, p in zip(mse, power)],
                xyz_squared_error_share_pct=(100*mse/mse.sum()).tolist()
                if err else [None]*3,
                mean_angle_deg=angle, angle_cutoff=float(cutoff*rms),
                angular_volume_pct=100*coverage)


def surface(j_A_m2, active_area_m2):
    """Face-normal current density, positive outwards, per active area.
    Apply partial activity once via area. For molar flux, first use
    mol/(m² s), then multiply by Faraday's constant to obtain A/m². The upper
    tail sorts signed j and includes fractional area of the last face.
    """
    j = np.asarray(j_A_m2, dtype=float)
    a = np.asarray(active_area_m2, dtype=float)
    require(a.shape == j.shape and np.isfinite(a).all() and (a >= 0).all()
            and 0 < a.sum() < np.inf, 'invalid active face areas')
    j, a = j[a > 0], a[a > 0]
    require(np.isfinite(j).all(), 'invalid current on active face')
    order = np.argsort(-j, kind='stable')
    w = a[order] / a.sum()
    before = np.r_[0., np.cumsum(w)[:-1]]
    part = np.clip(.05-before, 0., w)
    require(abs(part.sum()-.05) < 1e-10, 'incomplete tail')
    return dict(area_m2=float(a.sum()), current_A=float(a @ j),
                outward_A=float(a @ np.maximum(j, 0.)),
                inward_signed_A=float(a @ np.minimum(j, 0.)),
                mean_A_m2=float(a @ j / a.sum()),
                top5_A_m2=float(part @ j[order] / .05))


def self_test():
    v = np.arange(1., 17.).reshape(4, 2, 2)
    c = np.array([36., 100.]).reshape(2, 1, 1)
    j = v[..., None] * np.array([-1., 0., 1.])
    ref = restrict(j, v, c)
    np.testing.assert_allclose(ref[0, 0, 0], [-204/36, 0, 204/36])
    np.testing.assert_allclose((ref*c[..., None]).sum((0, 1, 2)),
                               (j*v[..., None]).sum((0, 1, 2)))
    e = compare(-ref, ref, c)
    np.testing.assert_allclose([e['vector_error_pct'], e['mean_angle_deg']], [200, 180])
    require(e['xyz_error_pct'][1] is None, 'undefined component denominator')
    zero = compare(ref, ref*0, c)
    require(zero['vector_error_pct'] is None and zero['mean_angle_deg'] is None,
            'zero-reference test')
    bad = c.copy()
    bad[0] = 0.
    try:
        restrict(j, v, bad)
    except ValueError:
        pass
    else:
        raise ValueError('failed to reject support mismatch')
    u = surface([5, 1, -1, 999], [2, 48, 58, 0])
    np.testing.assert_allclose([u['current_A'], u['top5_A_m2']], [0, (10+3.4)/5.4])
    return 'PASS nested volumes, signed errors, angular cutoff, area tail and cancellation'


def historical(q):
    p = q / 'ebsd' / 'section.npz'
    require(hashlib.sha256(p.read_bytes()).hexdigest() ==
            '64763ccc2f10ca88018597633b5e5f57fa58edb7e915ce12c143429fd592abdc',
            'expected pinned 24Q ebsd/section.npz')
    with np.load(p, allow_pickle=False) as z:
        def faces(name):
            j = z[name+'_j']
            require(j.shape == (16, 2), 'expected 32 wet faces')
            return surface(j, np.full_like(j, (50e-9)**2, dtype=float))

        # The archive retains one 16 x 16 plane of vector data and ALL wet faces.
        f = z['full_240'][:, :, None, 1:]
        n = z['nearest_240'][:, :, None, 1:]
        d = compare(n, f, np.ones((16, 16, 1)))
        full, nearest, rest = [faces(s) for s in ('full_240','nearest_240','full_zero')]
        np.testing.assert_allclose([full['current_A'], nearest['current_A']],
                                   2.398859512e-15, rtol=1e-8, atol=0.)
        require(abs(rest['current_A']) < 1e-26 and rest['inward_signed_A'] < 0
                and rest['outward_A'] > 0, 'expected opposing local exchange during rest')
        require(abs(d['vector_error_pct']-20.7772071) < 1e-5, 'slice mismatch')
        return dict(scope='24Q Site 5 history A, 240 s. Tensor approximation on one z slice. '
                          'Flux units umol/(m2 s). This test does not measure mesh convergence.',
                    nearest_vs_full=d, full_load=full, nearest_load=nearest, full_rest=rest)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--self-test', action='store_true')
    p.add_argument('--q', type=Path, help='Path to Review_24Q_W')
    args = p.parse_args()
    if not (args.self_test or args.q):
        p.error('use --self-test or --q <review directory>')
    out = {}
    if args.self_test:
        out['self_test'] = self_test()
    if args.q:
        out['historical'] = historical(args.q)
    print(json.dumps(out, allow_nan=False, indent=2))
