# From a voxel to a contact current

Files in fields/ use the key S{block}_4_A050 with the access label and mean filling. Each one represents a 4 µm axial network with 0.50 µm slot on the 32³ transport grid. In block 1 the two conditions have identical solid cells at 20%, 50% and 80% filling. Blocks 2 and 3 contribute the paired midpoint contacts. Match faces by index only within an identical parent and grid. A face from another network has no pointwise correspondence.

| Variable | Meaning |
|---|---|
| labels, slot, R | Grain nucleus IDs on (x,y,z), −1 void, opening mask and local-to-box frames. Disconnected fragments may share an ID. |
| ix, x, x_um | Integer active-cell indices and cell centres normalized by box length and in µm. |
| fc, fc_um, F, adj | Shared face centres and incidence map in −x,+x,−y,+y,−z,+z order. adj gives lower and higher neighbouring cell indices, −1 outside. |
| c, Jx, Jy, Jz, Jmag | Dimensionless concentration, cell-centred vector components and norm. Flux scale is $D_0\Delta C/L$. |
| face_flow, trace, wall, half_jump | Integrated outward current per incidence, shared trace, wall value and wall minus trace. Integrated flows use $D_0\Delta C L$. |
| gb, gb_faces, gb_jump, gb_through_current | Contact flag, indices, lower minus upper wall value and half the difference of outward currents. Divide the latter by $h^2$ to get normalized normal flux density. |
| sheet, sheet_current, tau | Face links, signed flow from first to second and edge weight including $2/m$ sharing. Sum of outward cell currents supplies tangential divergence. |
| access, rate, external | Prescribed bath access, dimensionless integrated Robin coefficient, outward flow from each exterior trace. |
| beta, Bi, time_star, time_star_L2_um2 | Per-face resistance parameter, bath number, normalized clock and $D_0t$ in µm². |

The event solver linearly interpolates bracketing states. A second sparse solve recovers the storage-free contact traces from the event concentrations. [Face checks](../data/faces.csv) compare the derived vector and interface balances. Flux arrows indicate instantaneous transport. A path through a static vector field would not track an individual Li ion.

In runs/ the compact active-cell arrays have columns $c^*,J_x^*,J_y^*,J_z^*$. A JSON receipt identifies the input hash, solver, steps, pass/fail, time and output hashes. Histories carry integrated exchange, inventory error, actual extrema and residuals. Auxiliary states in solver folders can fail admission. Consult [the primary checks](../data/all_quality.csv) and [the full grid comparisons](../data/all_changes.csv) before reusing a field. Numerical time zero is excluded from vector comparisons.
