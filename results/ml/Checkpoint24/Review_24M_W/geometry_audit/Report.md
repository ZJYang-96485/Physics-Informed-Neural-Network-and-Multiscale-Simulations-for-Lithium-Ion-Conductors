# Why the D48 surface area does not converge to the physical area

**Decision.** Treat the historical 32³ shape as a discrete control. Even a 160³ centered raster retains 99.685% of the continuous solid, yet overcounts its exterior area by 16.00% and the internal grain-contact area by 40.18%. The area enters the flux boundary condition and current conversion. Mesh convergence of the volume alone cannot establish accuracy of the resulting surface lag.

This is an independent CPU geometry calculation for **one exposed network**. It uses the same nine weighted Voronoi cells for both textures. It introduces no transport trajectories, kinetic parameters or experimental observations.

[Figure PDF](D48_geometry.pdf) · Editable SVG · 360 dpi PNG · [All mesh results](raster.csv) · [Analytic values](continuous.csv)

## Geometry and physical reference

All lengths below are in µm. The 4 µm long prism has a superelliptic cross section with radius $R=1.94$ and exponent $p=2.4$. Define $f(z)=(R^p-|z|^p)^{1/p}$ and $g(z)=[1+(df/dz)^2]^{1/2}$. The opening removes the portion with $|x|<\ell/2$, $y>-d$, $|z|<w$ for $\ell=3$, $d=0.25$ and $w=0.125$. Integrate the arc up to the diagonal and use symmetry to avoid the vertical tangent. Cross-sectional area, perimeter and removed cross-sectional area are

$$A=4R^2\frac{\Gamma(1+1/p)^2}{\Gamma(1+2/p)},\qquad P=8\int_0^{R2^{-1/p}}g(z)\,dz,\qquad S=2\int_0^w[f(z)+d]\,dz.$$

The intact volume is $4A$ and the slotted volume is $4A-\ell S$. Excluding the mouth, the slotted exterior area is $E=2A+4P-2\ell\int_0^w g(z)\,dz$. The two end walls, two broad walls and base give $W=2S+2\ell[f(w)+d]+2\ell w$.

| Geometry | Volume (µm³) | Exterior (µm²) | Slot wall (µm²) | Grain contacts (µm²) |
|---|---:|---:|---:|---:|
| Intact continuous | 50.30749 | 75.59320 | 0 | 61.85391 |
| Slotted continuous | 48.66523 | 74.84316 | 14.97811 | 59.39543 |
| Centered 32³ | 48.31250 | 87.50000 | 14.62500 | 79.46875 |
| Centered 160³ | 48.69000 | 86.82000 | 15.05000 | 83.26125 |
| Shifted 160, strict ties | 48.71484 | 86.42250 | 14.77250 | 83.36250 |
| Shifted 160, half-open ties | 48.68250 | 86.41625 | 15.05000 | 83.31250 |

Full access and quarter exchange wet the whole slot. Their exchange laws differ. The blocked-wall case wets only the exterior. The specified half-slot access wets $W/2$ by axial symmetry. At the same volumetric extraction $r$, the applied area-mean current density is $j=FrV/A_{\rm wet}$. In full access the continuous $V/A_{\rm wet}$ is 0.54180 µm. The original centered 160³ raster gives 0.47796 µm, reducing the nominal $j$ by 11.78%. Actual individual face rates require the local transport solution.

## Where the excess area comes from

On a smooth interface with unit normal $\mathbf n$, axis-aligned voxel-face counting approaches the projected-area sum $\int (|n_x|+|n_y|+|n_z|)\,dA$. Integrating a monotone superellipse quadrant gives two endpoint coordinate changes, hence a total projected perimeter of $8R$. Subtracting the projected slot opening leaves $E_1=2A+4(8R)-2\ell[w+R-f(w)]=86.47702$ µm². This exceeds $E$ by 15.54%. The slot walls are axis aligned, so their projected areas equal their true areas. Counting the entire wetted surface still overestimates area by 12.95% in the refinement limit.

For centers $\mathbf c_i$ and metric $M=\mathrm{diag}(0.45^2,1,1)$, the boundary of grains $i,j$ lies on the plane with normal proportional to $M(\mathbf c_j-\mathbf c_i)$ through their midpoint. Project the plane onto $y,z$, intersect with the bounding half-spaces, and subtract the clipped slot. Divide the projected area by $|n_x|$ to recover the true interface. All 36 pairs were checked, with 21 positive areas. Refining the [cross-section polygon](contact_refinement.csv) from 4,096 to 8,192 edges changed total area by 0.000014 µm². This is an observed sensitivity. The [per-contact calculation](contacts_continuous.csv) predicts a voxel limit of 84.05098 µm², a 41.51% excess. Dividing each counted face area by its known pair's normal projection factor yields 58.83715 µm² at 160³, within 0.94% of the continuous value. This diagnostic does not repair changed normals, contact resistance, within-sheet current paths, or the distance between neighboring unknowns.

## Placement, label changes and connectivity

I reconstructed all 32 matching archives from seed 24160048, verifying the two textures' axes, centers, slot masks, grain labels and file digests. Rows with `source_maps=0` in the [31 comparisons](raster.csv) are generated controls. A half-cell displacement along all three axes leaves clipped end cells. At exact center ties the archived aperture excludes both $x$ limits and the lower $y$ limit. The alternative includes the lower limits and excludes the upper ones. Their different slot areas expose a raster tie effect. Both describe the same continuous body.

The true common volume uses exact axial intervals and a signed primitive of the superellipse via the incomplete beta function. A separate quadrature [spot check](partial_area_checks.csv) tested 160 boundary and slot intersections. At 160³ the centered mask includes 0.17802 µm³ outside the analytical solid and excludes 0.15325 µm³ inside it. Their partial cancellation gives a net volume error of just 0.051%.

At 160³, repeating only the 32³ outline adds 0.68250 and removes 1.06000 µm³ relative to the centered raster. Holding only the grains changes 1.76667 µm³ of the same 48.69000 µm³. Holding both changes 1.73611 µm³ of 47.63000 µm³ shared solid. Repeating a label through a previously void cell uses its nearest-center rule. Reassignment is measured only where both masks are active. The fixed outline retains 97.806% of the true volume even after mesh refinement.

The solid, slot and [grain neighbor graph](contact_pairs.csv) each stay connected. All 21 grain pairs remain. The [per-grain check](grains.csv) identified a subtle exception in the 160³ fixed-grains-only hybrid. An exploratory [localization](fragment.csv) found five voxels of grain 7 detached even with 26-neighbor adjacency. They occupy 0.000078125 µm³ and belong to grain 1 in the original map. Pair counts alone would miss this. Its transport effect remains untested.

## Equal active capacity

Let $\rho=V_{\rm slot}/V_{\rm intact}=0.9673557$ for equally dense active solid and equal specific capacity and utilization. At unchanged count the cut loses **3.2644%** of active mass and capacity. Equal capacity requires $1/\rho=1.033746$ times as many particles. At fixed footprint and envelope packing the thickness must rise by **3.3746%**. At fixed thickness the envelope fraction must rise by that same relative amount, subject to packing feasibility.

For illustration assume no binder, initial interparticle porosity 0.30 and all exterior pores connected. For count ratio $N$ and thickness ratio $H$, the envelope fraction is $\phi=0.70N/H$. Connected porosity is $1-\phi$ for a liquid-inaccessible slot or $1-\rho\phi$ for a fully liquid-connected slot. Blocking exchange alone does not establish that the void is dry.

| Case | Count ratio | Thickness ratio | Mass ratio | Dry connected (%) | Wet connected (%) |
|---|---:|---:|---:|---:|---:|
| Intact | 1 | 1 | 1 | 30.000 | 30.000 |
| Fixed count and thickness | 1 | 1 | 0.96736 | 30.000 | 32.285 |
| Equal capacity, fixed thickness | 1.03375 | 1 | 1 | 27.638 | 30.000 |
| Equal capacity, fixed packing | 1.03375 | 1.03375 | 1 | 30.000 | 32.285 |

[Capacity table](capacity.csv). These are accounting scenarios. Electrolyte access, binder occupancy, particle packing limits and rate-dependent utilization require independent evidence.

## Figure guide and reproduction

**Figure. D48 geometry under mesh refinement.** Panel a overlays the exact profile on a 32³ grain section. Panel b compares active-volume error across two placements. Panels c and d separate the curved exterior and the planar slot walls. Panel e tests the projected-area prediction on grain contacts and shows a diagnostic correction with known plane normals. Horizontal dashed lines show the continuous reference. Dotted lines show the asymptotic projected area. Markers repeat the same network. No sampling interval is implied. **Slide caption.** At 160³, active volume is accurate within 0.06%, while exterior and contact areas are overcounted by 16% and 40%.

The [scope](Protocol.md) and source lock precede the calculation. Run records include script digests, per-stage wall and CPU seconds, and peak working set. Use `python -B verify.py` for an offline checksum check and independent recalculation of geometric integrals at any time. The calculation stages below require the same project layout and the sealed 24L-W input available in the home directory. Requires NumPy, SciPy, psutil and Matplotlib. The original deadline check blocks late production execution.

```sh
python -B reference.py
python -B audit.py
python -B checks.py
python -B figure.py
```
