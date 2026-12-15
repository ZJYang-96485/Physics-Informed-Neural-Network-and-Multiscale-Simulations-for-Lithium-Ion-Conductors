# Reusing the calculated fields

Use data/cases.csv to resolve a key. Each row points to a lossless 8³ label grid and grain rotation bank in data/inputs. The seeds 30000–30011 reproduce the reserve allocations of 23W. Those assignments are disjoint across designs even at the same seed. Seeds 230810–230813 use four new sets of nine grain IDs from the same EBSD bank. Within one draw the nine rotations are shared. Largest grain gets the first rotation and so on. Extra U12 grains reuse the frame with the largest outstanding volume deficit relative to V9430. Tie breaks use grain label order. Read Mxx, Myy and Mzz as volume-weighted slow-axis second moments, not measured 3D textures. N is the nominal assignment. C00–C79 identify the 80 controls.

In runs/F00_9430_bath_32_12500, the final integer is ten million times the dimensionless time step. F00 identifies seed 230810. The matching V9548 and U12 folders use 9548 and 12. Keep the corresponding mesh with each field. All indices start at zero. Cell rows follow the sorted solid coordinates only. There are no simulated values in the gray parts of the figures. All dimensions are normalized except the 4 μm length scale.

| Array | Definition and scale |
|---|---|
| mesh.npz • labels, R | Cubic grain labels, –1 outside solid, and 3 × 3 crystal-to-sample rotations |
| ix, x, fc | Cell integer index triples, normalized cell centers, normalized face centers. Multiply positions by 4 μm |
| F, adj, gb, access | Six faces per cell in −x,+x,−y,+y,−z,+z order. Each face stores its incident cells, with −1 outside. Contact flag and reservoir exposure are distinct |
| sheet, tau, beta, rate | Sheet link endpoint IDs, joined link weights, face-specific normal resistance and integrated external exchange coefficients |
| time.npz, fill.npz • time | Resolved at $t^*=0.10$ and interpolated to $\bar c^*=0.80$. Multiply time by $L^2/D_0$ for seconds only with a justified $D_0$ |
| c, trace, wall | Dimensionless concentration in each cell, on each shared face and on each of the six solid walls |
| half_jump | Wall minus common trace. Subtract opposite half jumps to obtain the oriented wall difference |
| Jx, Jy, Jz, Jmag | Flux components and magnitude in units of $D_0\Delta C/L$. Reduced snapshots store the components in J |
| face_flow | Integrated outward flux per cell face in units of $D_0\Delta C L$ when concentration is molar per volume. Use these values for conservation |
| surface_exchange | Integrated outward surface transfer on the face array, zero on interior faces. Negative values supply the particle |
| sheet_current | Integrated tangential flow from the first link endpoint to the second, in the same integrated scale |
| cap.npz | Where saved, steady driven solution and topology. A time of −1 denotes a steady state and surface_exchange includes imposed-cap flows |
| movie.npz | First step and every 0.0125 in normalized time up to the last common frame, with t, mean, c and three-component J. See receipts/movie.json |
| history.csv | Every time step. Step error and cumulative error normalized by accessible capacity. Predictor and final extrema are distinct. The old flux-law defect is meaningful even for corrected steps |

The protected masks have zero disconnected solid. Enclosed voids differ by design and are insulated. A face identified as a sheet junction can export mass laterally. Do not force the bulk currents on that face to cancel alone. The mean at 80% filling is relative to accessible solid, not to the entire cubic domain.

## Minimal Python example

Run from the checkpoint directory with NumPy.

~~~python
import numpy as np
from pathlib import Path
p = Path('runs/F00_9430_bath_32_12500')
with np.load(p/'mesh.npz') as g, np.load(p/'time.npz') as f:
    volume = np.full(g['labels'].shape, np.nan)
    volume[tuple(g['ix'].T)] = f['Jmag']
    print(float(f['time']), np.nanmean(volume), f['c'].mean())
~~~

The portable subset includes the three F00 primary bath fields and their animation arrays. The authoritative local run contains every completed field comparison. Intermediate states use sampled simulation frames and provide qualitative context only.

