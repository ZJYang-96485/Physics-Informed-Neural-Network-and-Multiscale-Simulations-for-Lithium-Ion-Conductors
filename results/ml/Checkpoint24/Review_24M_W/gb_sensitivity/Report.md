# D48 grain-boundary area and surface lag

**The same-wall texture signal is robust in this numerical diagnostic.** Texture F has a smaller exterior concentration lag than R at both wall access levels, with and without contact-area weighting. The change in that texture difference caused by the weighting falls within mesh and time-step uncertainty. A more consequential change comes from the choice of averaging surface when comparing dissimilar wall conditions.

One previously exposed D48 network contributes both textures. These simulations cannot rank materials or establish transfer across networks. They supplement the main 24M calculations and carry no production or experimental qualification.

[Contact-area sensitivity](D48_contact.pdf) · [Averaging test](D48_average.pdf) · [Decisions](decisions.csv) · [All endpoints](endpoints.csv) · [Trajectory checks](validation.csv)

## Primary result at matched inventory

At 900 s on history M, the bulk concentration was 32,303.77 mol/m³. Define exterior lag as $\bar c-c_{\rm exterior}$ using the area-mean solid-side surface trace before the Robin film. Entries are F minus R in mol/m³, with interval limits spanning both placements and their deterministic allowances. The reported point uses the centered 48-grid.

| Contact-area assumption | Blocked slot | Open slot |
|---|---:|---:|
| Nominal voxel faces | −1290.78 [−1356.88, −1224.68] | −879.19 [−932.36, −826.03] |
| Weight by physical normal | −1298.22 [−1368.71, −1227.73] | −884.10 [−938.85, −829.34] |
| Uniform reduction, same total area | −1296.80 [−1366.23, −1227.38] | −884.14 [−938.39, −829.90] |
| Normal weighting minus nominal | −7.44 [−144.03, +129.15] | −4.90 [−112.82, +103.02] |
| Normal weighting minus uniform | −1.42 [−141.33, +138.49] | +0.05 [−108.96, +109.06] |

The first three rows retain negative intervals on both histories, at 800, 850 and 900 s, for both the exterior and total wetted means. The last two rows remain unresolved. A small point difference cannot distinguish area redistribution among grain pairs from the common reduction in area. On Rb at 900 s the normal-weighted exterior contrasts are −1338.99 [−1408.55, −1269.43] for blocked and −913.12 [−966.96, −859.27] for open access.

## What changes when the wall contributes to the mean

For F blocked minus R open under M, the centered normal-weighted exterior contrast is **−120.02 [−178.45, −61.59]** mol/m³. For the identical runs the **all-wetted contrast is +190.30 [+131.97, +248.63]** mol/m³. This comparison changes both texture and access. Its sign cannot be attributed to texture. The sign reversal appears on both histories, at all three clocks and for all three area assumptions. This interpretation followed inspection of the precomputed secondary endpoints.

For a blocked slot, F's exterior lag of 2840.64 mol/m³ is also its wetted lag. For an open slot the wall supplies 16.675% of the total area. R's exterior and slot lags are 2960.66 and 1099.74 mol/m³. Their area-weighted value is 2650.34 mol/m³. The combination obeys

$$\bar c-c_{\rm wet}=\frac{E(\bar c-c_{\rm ext})+W(\bar c-c_{\rm slot})}{E+W}.$$

Here $E=74.84316$ µm² and $W=14.97811$ µm² for O or zero for B. Preserve the specified all-wetted solid-side trace for voltage coupling. Report the exterior and slot means separately to diagnose heterogeneity. Nonlinear reaction averaging and film losses require separate accounting.

## Physical diagnostic

The weighted Voronoi plane between centers $\mathbf c_i$ and $\mathbf c_j$ has normal proportional to $\operatorname{diag}(0.45^2,1,1)(\mathbf c_j-\mathbf c_i)$. Normalize it to unit length and set $p_{ij}=|n_x|+|n_y|+|n_z|$. Axis-aligned face counting on a planar interface approaches its true area multiplied by this factor. For the 21 contacts of centered D48 at 48³ the unweighted area is 82.6781 µm². The projected-area estimate is 58.4607 µm², 1.57% below the independently clipped plane total of 59.3954 µm². [Areas](geometry.csv) and [grain pairs](pairs.csv) also cover the shifted grid.

For each solid-to-sheet link the original voxel face area is $A$ and its solid half-cell resistance length is $r_i$. Keep $\beta=0.06$ and adjust only the contact term in series. With $A_{\rm eff}=A/p_{ij}$,

$$g_{is}^{-1}=\frac{r_i}{A}+\frac{\beta}{2A_{\rm eff}},\qquad
q_{is}=g_{is}(u_i-u_s),\qquad
u_i^*=u_i-q_{is}r_i/A,\qquad
u_i^*-u_s=\frac{\beta q_{is}}{2A_{\rm eff}}.$$

The uniform comparator uses a single divisor $P=\sum A/\sum(A/p_{ij})$. Both adjustments have exactly the same total effective contact area on a given graph. The unchanged solver interface receives $r_i/p_{ij}$ and $A/p_{ij}$ together. Their ratio retains the original bulk term. An additional check reconstructs both solid-side drops independently from the unmodified lengths and raw face areas on every step. The same identity holds for $P$. Rotation axes, grain labels, cell volumes, solid links, bath, exterior traces and lateral sheet network retain identical arrays, verified by checksums.

Both normal half-rates are positive toward the zero-storage sheet. [Endpoint rates](contact_rates.csv) contain a signed half-difference directed from the lower to higher grain index, its absolute sum, and the lateral redistribution diagnostic $q_{is}+q_{js}$. The grain index is an arbitrary sign convention. The whole-network signed sum of sheet inputs remained within $3.1\times10^{-12}$ amol/s of zero at saved endpoints. Individual sheet sums need not vanish because of lateral transport.

This adjustment tests the normal resistance term alone. It does not move the grain planes, reorient the bulk gradients, restore the true distances between centroids, redistribute tangential links or recover lost junctions. In this discretization the same normal link change could be produced by multiplying the effective contact resistance by $p_{ij}$. The exercise cannot identify a physical grain-boundary resistance from concentration data. A conforming grain map and independent interfacial measurements remain necessary.

## Checks, limitations and reuse

The [primary protocol](Protocol.md), [time-step supplement](Supplement.md) and [uniform control](Uniform_control.md) were recorded before opening the new lag comparisons. The uniform control was added during the primary run after solver checks. The 64 original traces were verified against their individual hash manifests and geometry digests. Two sets of 64 new trajectories comprise 34,688 accepted steps across 32 and 48 grids, both placements, F/R, B/O, M/Rb and nominal 5/2.5 s spacing with shortened event intervals. The direct equivalence and injected-fault routines are additional checks, excluded from these counts.

For each arm define $c_{n,h}$ as the requested lag. The point is $c_{48,5}$. The allowance is $|c_{48,5}-c_{32,5}|+|c_{32,5}-c_{32,2.5}|$. Sum the absolute allowances of every contributing arm before contrasting them. Take the lower and upper envelope over the centered and half-cell placements. The supplementary check takes the larger temporal movement across both meshes. It preserves the conclusions above. These are numerical sensitivity ranges with no statistical coverage claim. [Single arms](arms.csv) and [contrast components](contrasts.csv) record the calculations.

The largest new scaled linear residual was below $3.36\times10^{-14}$. All adjusted steps passed without restarts. The largest normalized local and sheet residuals were below $3.09\times10^{-13}$ and $1.17\times10^{-13}$, respectively. Both independent solid-side drop errors were below $1.25\times10^{-15}$. The relative balance and rate residuals remained below $8.7\times10^{-14}$, inventory drift below $1.6\times10^{-14}$ and occupancy within [0.236, 0.796]. The 32³ F/B/M direct check matched the projected worker's endpoint concentrations within $1.03\times10^{-8}$ mol/m³. Deliberately omitting the area factor or reversing the sign produced normalized defects of 0.267 and 0.971.

**Figure 1.** [PDF](D48_contact.pdf) · PNG · SVG. Panel a compares individual projected areas with clipped Voronoi planes at the centered 48-grid. Panel b shows the same-wall F−R exterior contrast. Panel c shows how much weighting changes it. The placement symbols are offset vertically for legibility. **Slide caption.** Contact-area weighting preserves the D48 texture ordering. Its incremental effect is smaller than the resolution of this test.

**Figure 2.** [PDF](D48_average.pdf) · PNG · SVG. Panel a isolates the exterior and slot contributions on the centered 48-grid. Panel b compares F blocked minus R open across treatments. Filled and hollow markers give centered and displaced estimates. Horizontal bars span both deterministic mesh and time allowances. **Slide caption.** Including the open wall reverses the mixed-access comparison through area averaging alone.

Use `python -B verify.py` for the offline table checks. Worker, uniform control, summary, contact figure and averaging figure record the methods. Full solver execution depends on the locked parent inputs, exact fresh directory structure and original resource guards. The local read-only summaries do not require the solver.
