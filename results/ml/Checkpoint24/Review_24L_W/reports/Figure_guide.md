# Reading the local results

The first table has one row per independent simulated network. The detailed CSV retains both textures. Bounds are conservative relative errors. Margins are the smaller 900 s signed concentration margins across the two textures in mol/m³.

| Parent | Original full | Original slot | Fixed full | Fixed slot | ±10 nm | ±25 nm |
|---|---:|---:|---:|---:|---:|---:|
| D113 | 13.62% | 15.98% | 8.34% | 8.85% | 67.38 | 49.58 |
| D114 | 11.78% | 13.10% | 7.78% | 7.15% | 89.53 | 83.04 |
| D115 | 14.92% | 17.77% | 8.81% | 7.98% | 37.39 | 10.78 |
| D116 | 13.45% | 14.24% | 7.79% | 6.51% | 45.59 | -24.84 |
| D117 | 11.62% | 11.40% | 8.36% | 7.96% | 59.50 | 56.27 |
| D118 | 13.60% | 15.65% | 8.76% | 8.76% | 68.07 | 65.27 |

## Figure guide

### 01 laws
[PDF](../figures/01_laws.pdf) · [PNG](../figures/01_laws.png) · [SVG](../figures/01_laws.svg)

**Interface conservation and falsification.** a, Net normal input and lateral outflow on one slotted three-dimensional partial-cell junction. A single marker represents a sheet. b, Maximum relative residual under circulation, stale neighbor, normal reversal and missing boundary area. The loop and area faults escape incidence alone. c, Coarse-face rate discrepancy divided by the original peak and block-mean vector error relative to the finite 24³ control. Selective refinement at 10, 12 and 14 cells per axis gives way to uniform splitting at 16 and 24. The last blue point is self-comparison. The old totals remain incompatible. Synthetic simulation only. Sources are witness/junction.npz and results/faults.csv and mixed.csv.

### 02 geometry
[PDF](../figures/02_geometry.pdf) · [PNG](../figures/02_geometry.png) · [SVG](../figures/02_geometry.svg)

**Holding the same voxelized particle fixed changes the decision.** a, Larger of the two conservative relative vector bounds, evaluated on the selected pair for each reference. Dashed horizontal line marks 10%. Direct uses original 64³ geometry. Coupled re-equilibrates the 64³ geometry at 128³ and fails the frozen-current requirement. Matched uses fixed 32³ labels on 64³. It was added after D112F inspection. b, Volume-weighted near-slot RMS movement of H between nominal mesh levels. Each connector holds the network and texture constant. Six cases derive from three development networks. The fixed reference isolates numerical error on its chosen shape. Source is results/factorial.csv.

### 03 access
[PDF](../figures/03_access.pdf) · [PNG](../figures/03_access.png) · [SVG](../figures/03_access.svg)

**Imaging sensitivity to wall exchange.** a, Projected near-minus-far concentration difference between histories, relative to the blocked-wall difference. b, Smallest sign-preserving contrast after mesh, time and independent offset allowances. The nominal 160³ field is compared with both 128³ time steps. Offsets apply only to M, with Rb fixed. Quarter exchange is a sensitivity on previously seen geometries. Negative minima rule out a robust signal on this finite screen. This is a synthetic imaging calculation. Sources are results/known_quarter.csv and known_offsets.csv.

### 04 sections
[PDF](../figures/04_sections.pdf) · [PNG](../figures/04_sections.png) · [SVG](../figures/04_sections.svg)

**Physical sections through a simulated slotted particle.** Rows show x-, y- and z-normal planes. In a, white boundaries show grain contacts beside the slot. In b and c, color gives full 3D magnitude on one shared scale per column. Equal-length arrows give the signed in-plane direction where it exceeds 3.5% of the color maximum and 0.063104 µmol m⁻² s⁻¹. The color scales use rounded outer percentiles and saturate extremes. d, The local 32³ registered signal exceeds eleven times its local mesh, time and floor allowance in teal. This diagnostic shows where there could be room for prediction error. It cannot replace the volume-weighted regional decision. The displayed particle was selected by ID before scoring. Sources are witness/planes160.npz and fresh_bins.npz.

### 05 resolution
[PDF](../figures/05_resolution.pdf) · [PNG](../figures/05_resolution.png) · [SVG](../figures/05_resolution.svg)

**A regional decision and native error answer different questions.** a, Unadjusted relative H error of direct 64³ at fixed 96/128 support. Paired points use the same solid volume, with lines for each texture and bars for the median. b, On the selected mesh, every admissible point must lie strictly below the sloped line in green. One case clears the whole-particle test. No case clears both tests. c, Individual mesh and time checks by clock. The early 28 failures are in the y component. All 900 s reference checks pass. Counts include repeated responses within six simulated networks. Sources are results/benchmark.csv, fresh_native.csv and fresh_checks.csv.

### 06 hotspots
[PDF](../figures/06_hotspots.pdf) · [PNG](../figures/06_hotspots.png) · [SVG](../figures/06_hotspots.svg)

**Magnitude and position of intense transport.** a and b, Equal-voxel overlap between predicted and true top fractions of absolute flux magnitude on common 128³ support and on its grain-adjacent subset. c, Mean amplitude recovered on the true grain-adjacent hot set. A tie at the threshold receives fractional membership. These curves are descriptive. Parent-level paired intervals appear in results/paired_bootstrap.csv. The separate conditional solver sees fewer interfaces. Source is results/fresh_hotspot.csv.

### 07 alignment
[PDF](../figures/07_alignment.pdf) · [PNG](../figures/07_alignment.png) · [SVG](../figures/07_alignment.svg)

**Contrast remaining after numerical allowances.** a, Each trajectory gives the minimum sign-preserving margin within the indicated discrete independent offset set. The end point for D116R falls below zero. b, All 49 offset pairs for D116R at 900 s. The outlined point marks the minimum. The dotted diagonal is common motion. Axis positions are discrete samples. c, RMS interaction remaining relative to each case at 800 s. Lines show medians and shading gives the range of the 12 texture cases. Native 160³ flux and concentration use the full solid. Projected concentration uses the fixed valid path mask. The spread describes cases, without a sampling confidence interpretation. Sources are results/fresh_spatial.csv, fresh_offsets.csv, native_transient.csv and fresh_signals.csv.

### 08 replication
[PDF](../figures/08_replication.pdf) · [PNG](../figures/08_replication.png) · [SVG](../figures/08_replication.svg)

**Agreement is conditional on geometry.** a, Maximum of the two conservative error bounds for each prospective texture. Blue uses the historical raster at each resolution. Teal fixes the 32³ geometry for forecast and reference. The acceptance threshold is unchanged. b, Median over all 24 full and near-slot decisions per combination, with strict admission and each reference’s selected mesh. The fixed-geometry result applies to the discrete particle. Crossed comparisons miss the target. Source is results/nested.csv.

### 09 outline
[PDF](../figures/09_outline.pdf) · [PNG](../figures/09_outline.png) · [SVG](../figures/09_outline.svg)

**Changing surface discretization can change the sign.** F with a blocked wall and R with an open wall differ in two factors. The metric is mean solid concentration minus mean exterior trace concentration. Whiskers span the sum of the absolute mesh and time changes for both arms. When a whisker crosses zero the ordering is unresolved. Repeating only the solid and slot mask produces a much larger change than repeating only the grain assignment. Both fixed-grid comparisons are shown. Only 96/128 was selected at 900 s. This diagnostic is post hoc and specific to D48. Source is results/D48_hybrid.csv.

### 10 cost
[PDF](../figures/10_cost.pdf) · [PNG](../figures/10_cost.png) · [SVG](../figures/10_cost.svg)

**Compute cost of the two challenges.** a, Wall times inside individual arms include solver setup and registration. CUDA events measure the timed step regions and are contained within those times. Overhead outside the arms, integrity checks and packaging are excluded. b, Median and range across 48 trajectories at each grid and time combination for the original prospective geometry. Both histories and both textures repeat within network. No matched-accuracy speedup is claimed. Sources are results/costs.csv and trials.csv.
