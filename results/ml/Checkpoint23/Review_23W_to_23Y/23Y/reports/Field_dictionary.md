# Using the four three-dimensional field records

The four NPZ files under [fields](../fields/) describe the S01 axial family at half uptake. Compare sealed and accessible slots within each 4 or 8 µm box. The two lengths have different networks. All four are solutions of the same dimensionless equations. A 50% mean is a common event. The elapsed times differ.

| Array | Interpretation |
|---|---|
| labels, slot, R | Cubic grid of grain IDs with void coded −1, slot mask and grain rotation matrices. Columns of R are crystal axes in box coordinates. |
| ix, x, x_um | Active-cell integer indices in x, y, z order, dimensionless center coordinates and micrometre coordinates. |
| fc, fc_um, F | Shared face centers and the six face indices of each active cell in −x,+x,−y,+y,−z,+z order. |
| adj | Face-to-cell indices. The first column is on the lower-coordinate side, the second on the higher side. Missing neighbors have index −1. |
| c, Jx, Jy, Jz, Jmag | Dimensionless concentration, Cartesian current density and magnitude. Dimensional flux is $(D_0\Delta C/L)\mathbf J^*$. |
| face_flow | Six integrated outward currents per cell, in units of $D_0\Delta C L$. These are the conservative quantities. |
| trace, wall, half_jump | Shared face concentration, incidence-specific solid-wall concentrations and their differences relative to the shared trace. |
| gb, gb_faces, gb_jump, gb_through_current | Grain-contact mask, list of contact faces, lower-minus-upper wall concentration and half the difference of the two outward integrated currents. Contact current density is through-current divided by $h^2$. |
| sheet, sheet_current, tau | Links between grain-contact faces, signed integrated current from first to second, and the dimensionless link weight $2\tau/m$ including multiplicity. |
| access, rate, external | Exchanging exterior faces, integrated Robin coefficient $\mathrm{Bi}\,h^2$ on each exchanging face, signed outward bath flow. Sealed walls have zero exchange. |
| L_um, time_star, time_star_L2_um2 | Box length, $D_0t/L^2$ and $D_0t$. Absolute seconds require a defensible diffusivity in µm²/s. |

For the half-fill event, the two bracketing cell and vector states are interpolated linearly. The [recovery code](../scripts/fieldpack.py) computes common face and sheet traces anew from the interpolated cell values and the linear, storage-free interface equations. Compare to the solver vectors in [field_recovery.csv](../data/field_recovery.csv). The integrated outward currents are not generally equal and opposite on a sheet because tangential currents carry the difference.

A minimal read-only example, starting from the run directory, follows.

~~~python
from pathlib import Path
import numpy as np

for path in sorted(Path("fields").glob("*_half.npz")):
    with np.load(path, allow_pickle=False) as f:
        J = np.column_stack([f[k] for k in ("Jx", "Jy", "Jz")])
        assert np.allclose(np.linalg.norm(J, axis=1), f["Jmag"])
        assert abs(f["c"].mean() - 0.5) < 1e-10
        assert np.allclose(f["wall"] - f["trace"][f["F"]], f["half_jump"])
        print(path.name, f["time_star"].item(), J.shape)
~~~

Within the working run, compact NPY states use active-cell order and columns $c^*,J_x^*,J_y^*,J_z^*$. A time history and hashed JSON receipt accompany every solve. The fixed-time full snapshots in the solver folders are auxiliary diagnostics. Use the audited half-fill package for local interpretation.

