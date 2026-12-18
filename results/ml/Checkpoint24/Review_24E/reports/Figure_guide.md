# Reading the figures

Each numbered plate has a PDF, text-editable SVG and 360 dpi PNG. See [the contact sheets](../figures/Contact_sheets.pdf). Each file in figures/sources lists the source tables, their SHA-256 and the script digest. The arrays in the same directory hold the displayed projections and cut planes. All error signs are forecast minus experiment or coarse minus projected fine unless the axis specifies a magnitude.

## 01 | Early voltage agreement hides a late switch

**Use for a slide** — The particle model tracks the first 900 s better but reaches the voltage limit too late.

Schmitt MJ1 cells at 0.5 and 1C appear in the two columns. The upper row compares measured and modeled voltage through the common CC interval. The lower row shows signed residuals. Insets show switch errors for particle, same-rate and ampere-interpolated controls. Lines are cell means and shaded ranges span cells. The large initial overprediction changes sign near the end. Ten cells occur in both columns. This disclosed external comparison tests low-rate transfer. Source tables are Schmitt_curves, Schmitt_context and transfer_per_cell. Plotter is art.py.

## 02 | What the taper changes at 3C

**Use for a slide** — The particle controller holds high current too long.

Kim held-cell means at 3C show terminal voltage, current and cumulative charge above temperature, voltage error and current error. Shading shows across-cell ranges at a given time. The 900 s guide indicates the deadline. Thermal differences implicate a coupled response without establishing which electrode is responsible. The four cell IDs repeat across rates in Figure 03. Source is Kim_curves. Plotter is art.py.

## 03 | Separate switch and shared-taper errors

**Use for a slide** — Most of the 3C particle charge error accumulates after both controllers enter CV.

Panels a and b show mean absolute switch-time and archived charge-state errors, with cell ranges. Panel c breaks the native signed current integral into common CC, differing control and common CV. Each point represents one of four held cells. Historical state and trapezoidal integration differ by less than 1 mAh for the 3C particle mean. At 2C the charge agreement mostly reflects imposed current. Sources are Kim_cells and Kim_rates. Plotter is art.py.

## 04 | The late optical contrast changes sign

**Use for a slide** — The edge-to-center pattern reverses in the measured optical signal at 35 min.

Panels a–d show center-referenced line scans at the four observed times. Panel e retains the signed edge contrast. Panel f shows nominal model depletion on the measured two-dimensional footprint, with the assumed sampling line. The optical data come from Xu et al., Figure 3E. One particle, one nominal chord, no independent crystallographic registration and no flux-direction observation. Sources are Optical_curves, Optical_scores and 04_Projection.npz. Plotter is art2.py.

## 05 | Exact solutions distinguish model support from resolution

**Use for a slide** — Refinement cannot recover a tensor term omitted from the equation.

Panels a and b compare vector and divergence errors on periodic Fourier modes. Diagonal production and a mixed-term test stencil approach second order. Suppressing mixed terms while scoring the full tensor leaves substantial error. The test extension is outside production. Sources are Production_truth and Slab. Plotter is art2.py.

## 06 | Spatial error concentrates at the particle boundary

**Use for a slide** — At the D13R middle depth, 6.6% of common volume contributes 69% of squared y-flux movement.

Panels a–c show successive coarse-minus-projected-fine signed differences on common support. White outside the solid is masked. Panels d and e compare relative movements at 100 s and just before the earliest matched voltage limit. Panel f partitions common volume and squared y change by disjoint boundary, junction, interface and bulk regions. This 16 A calculation diagnoses the solver outside electrolyte support. Sources are D13R_comparisons, D13R_localization and 06_Cuts.npz. Plotter is art2.py.

## 07 | Outward current has opposite Cartesian signs on opposite walls

**Use for a slide** — The two walls both lose lithium even though their z components have different signs.

Panels a and b show face-area means along the slot for the two wall normals. Panel c compares time-step reduction, physical rotation, half-voxel translation and refinement. The rotation is covariant to numerical precision. Translation changes raster occupancy, particularly at the slot. This is an unsupported 16 A numerical diagnostic. Sources are D13_Walls, D13_Area and D13R_comparisons. Plotter is art2.py.

## 08 | Three signed components through a particle cutaway

**Use for a slide** — Opposite wall signs and electrode-depth variation are visible on a common physical scale.

Rows are separator, middle and collector positions in the positive electrode. Columns are x, y and z components in the fixed particle frame. Rays stop at the first solid voxel after removing x > 0. The inset identifies the slow crystal axis in each exposed grain. The 10 A model uses D17R, 128³, an open slot and 100 s after current onset. The color range is shared and clips at ±18 µmol m⁻² s⁻¹. These are numerical fields. Use native faces for balances. Sources are 08_Projection.npz and Fine_1. Plotter is art3.py.

## 09 | At fixed current, access changes polarization first

**Use for a slide** — The open slot lowers voltage at the same charge, while the 900 s SOC remains 58.51%.

Panels a–c show terminal voltage, average electrode solid lag and modeled SOC for the D17R trio. Panel d compares 900 s voltage change and time saved to 80% for paired open and blocked cases. The four markers represent two textures on two independent parents. Chemical support of the electrolyte model is a necessary numerical condition. It does not establish cell safety. Sources are Cell_curves, Matched and Cell_checks. Plotter is art3.py.

## 10 | Directional conductance and the retention screen

**Use for a slide** — Only axial conductance passes the initial resolution screen.

Panel a shows conventional movement by loading axis. Panel b compares mean errors on qualified axial references. Panel c compares slotted-to-intact ratios with a propagated mesh sensitivity envelope. F and R denote radial fast-plane and random assignments. The original reference contains no negative axial cases. Sources are Resolved_G and Conductance_decisions. Plotter is art3.py.

## 11 | A pulse exposes missing relaxation amplitude

**Use for a slide** — The particle model accounts for about one fifth of the measured 20-minute voltage recovery.

The first two panels show the whole rest and its first minute. The reference is the 2 s point. The third panel compares origins on a logarithmic error axis. The raw time-zero sample includes the load transition and is inappropriate for the slow component alone. The presumed F series includes 81 IDs and 17 within-cell states after 0.1C preparation. No cycle or SOC point is an extra cell. This changes the test question from charging to recovery. Plotter is art4.py using Rest_profiles, Rest_cells, Relaxation_frozen and Rest_comparisons.

## 12 | Correcting spatial summaries on two new networks

**Use for a slide** — The coarse physics plus ridge correction improves mean flux magnitude and surface lag on both parents.

Panels a and b give mean absolute deviations for each parent and texture. Panel c shows signed first-moment errors aggregated by axis. Panel d connects matched errors before and after correction. A few cases worsen. The D18 y moment also worsens on average. The 128³ follow-up compares 12 middle-depth fields at 100 s. Prediction of these summaries does not reconstruct voxel flux. Sources are Fine_spatial, Spatial_frozen and Spatial_scores. Plotter is art4.py.

## 13 | Do the signed checks survive the charge event?

**Use for a slide** — Resolve each direction on each grid pair before using a local field.

Panel a compares full-vector movement. Panels b–d show component-specific denominators. Each cluster contains 36 matched fields for that clock, nested within two parent networks. Markers show relative L² movement on common support and bars indicate medians. The 10% line is shared. The later mesh pair is an additional check on the same cases. Source tables are Primary_fields and Extended_fields. Plotter is art4.py.

## 14 | Contact area explains much of the transverse instability

**Use for a slide** — A physically fixed contact patch separates shrinking contact area from transport error.

Panel a compares projected driving area on intact transverse faces, and b the corresponding 64³–96³ movement. The fixed band changes the boundary condition. Panel c retains the original axial definition and shows later mesh sensitivity. D18F remains unresolved by a narrow margin. Whiskers indicate deterministic numerical perturbations. Source tables are Fixed_contacts, Patch_sensitivity, Resolved_G, Fine_G and Axial_160. Plotter is art4.py.
