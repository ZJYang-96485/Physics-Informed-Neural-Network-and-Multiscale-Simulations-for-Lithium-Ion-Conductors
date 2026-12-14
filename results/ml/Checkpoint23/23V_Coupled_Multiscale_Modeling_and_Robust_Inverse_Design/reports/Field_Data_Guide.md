# Reusing the fields

These files remain in the local research archive. Names below are relative to the full checkpoint. Coordinates are Cartesian x, y, z. Crystal axes are stored as columns of the orientation matrix. All arrays in a single geometry share the same cell enumeration. Use NumPy with allow_pickle=False. A code path from the archive root is src/cathode_transport/fields/storage.py. The reproduction bundle includes the relevant modules.

| File | Interpretation |
|---|---|
| fields/U34_n32.npz and U12_n32.npz | Coarse member of the 32³ to 64³ check. Stores labels, rotations, tensors, coordinates, potential, concentration, current, face traces, sheet links, residuals and conservative fluxes |
| fields/U34_pulse.npz and U12_pulse.npz | 16³ transient snapshots, stored every 0.04 scaled units plus initial step. Time, release flag, C, Mu, J, mag, Q, surface_Q, Z, external_Q, cell_res and face_res are time-indexed. Lowercase long-form keys describe the final frame |
| fields/V9430_base.npz and V9430_pulse.npz | 16³ reference views for the candidate. Other winners use the same scheme |
| fields/spread_*.npz | Joint-scenario ensemble on a 16³ reporting grid. sd_c and sd_norm are scenario spreads. sd_J retains each component |
| fields/*_steady*.vtk | Legacy structured grids with unit box spacing. Fields include grain, active, concentration, reduced potential, speed, J and D. Inactive zeros must be masked by active |
| fields/baseline_3D_48_50.npz | Nine conserved phase states and variational potentials. The suffix 50 means Δs = 50 × 10⁻⁶ |
| fields/probe_baseline_*_1_vacancy.npz | Fixed-state y-directed probe at 24³. composition is transferred input. probe and J are response fields. F maps each cell to six shared faces. The continuous coefficient is mobility |
| fields/vacancy.npz and vacancy_charge.npz | Cartesian Å coordinates, row lattice vectors and QE valence density grids in electrons Å⁻³. Fractional node indices begin at the origin |
| fields/rep_*.npz | Wrapped Å positions, cell rows, atomic numbers, temperature, energy, seed and timestep for production trajectories. Analyze with scripts/trajectory.py |

Bulk cell q is positive outward with columns −x, +x, −y, +y, −z, +z. The factor h² converts integrated currents into normal flux density. Signed sheet currents follow the stored link ordering. Instantaneous streamline plots integrate a local affine extension of bulk face currents. They can terminate at interfaces and do not trace atoms or electrolyte flow. Pixelwise uncertainty is available only where scenario ensembles share a fixed support.

```python
from pathlib import Path
import numpy as np
p = Path("fields/U34_pulse.npz")
with np.load(p, allow_pickle=False) as z:
    cube = np.full(z["labels"].shape, np.nan)
    cube[z["labels"] >= 0] = z["C"][3]
    print(z["time"][3], np.nanmean(cube))
```
