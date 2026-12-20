# 24H figure guide

The illustrated report gives the longer interpretation next to each figure. Standalone vector PDFs, editable SVGs and 360 dpi PNGs share stems under [figures](../figures). Each has data with the same stem under [figures/data](../figures/data). Numerical surfaces in vector files are embedded at rendering resolution. Labels and conventional plots remain vector. No color operation changes the values used for scoring.

## 01 · Texture dependence of exterior lag

**Presentation.** Opening the same slot weakens the texture effect in all six new networks.

Panels a and b link F minus R for blocked and open walls in each parent at 900 s under Rb and synthetic N2. Panels c and d compare these changes for fixed-exterior lag and solid concentration SD. Bars sum the participating numerical sensitivities. Four networks corroborate attenuation in SD. D29 and D32 remain unresolved. See Interactions.csv and fig_main.py.

## 02 · Concentration averaging over different surfaces

**Presentation.** Counting the slot in the surface average nearly doubles the apparent interaction.

The left and right panels compare Rb and N2. Exterior uses every external voxel face equally, projected changes the exterior quadrature and active includes the slot when open. All three estimates use the same solved states. Here the projection changes the observation only. The kinetic perturbation is a separate supplemental solve. See Interactions.csv and fig_main.py.

## 03 · Forecast error depends on the target

**Presentation.** Coarse physics predicts the sign but overstates the magnitude.

Panel a compares predicted and referenced lag interactions, with horizontal numerical allowances and a dashed line of equality. Panel b separates absolute RMS, wall, texture and interaction MAEs. Bars are Rb and diamonds N2. The paired correction cancels for wall and interaction contrasts. Calibration is scalar only. See Interactions.csv, MAE.csv and fig_main.py.

## 04 · Localizing the transverse discrepancy

**Presentation.** Mesh error is concentrated near the outer surface, and a weak transverse field amplifies relative error.

Panel a orders all 25 rejected events by original movement. The red and blue series retain the graph. Green changes the exchange law. Panel b compares numerator and denominator for three networks at 100 s under Rb. B and O denote blocked and open. Panels c and d show median volume and squared error by category on the lower grid. The priority order is slot, exterior, triple junction, isolated grain interface and interior. The fixed-distance partition extends the category by 0.125 µm from its one-cell seeds. Medians need not add to 100%. These repeated cases share one failed parent. See D21.csv, Residuals.csv and fig_lab.py.

## 05 · Fixed-patch directional conductance

**Presentation.** On the finer sequence all 48 transverse tests pass the conductance gate.

Both panels show the same transverse cases ordered within axis by 64→96 movement. Panel a compares the first two transitions. Panel b retains the second and adds 128→160. The dashed line is 5%. A gate applies to both transitions. The patch differs from the historical extremal-face law. See Patch.csv, Patch_160.csv and fig_lab.py.

## 06 · Three-grain junction verification

**Presentation.** Analytical accuracy improves with time refinement, but the weak transverse flux still needs a resolution check.

Panel a shows the maximum absolute interface discrepancy for extruded and tilted three-grain cases with finite resistance. Curves nearly coincide. The threshold is 10⁻⁶. Panel b shows relative transverse flux movement for a separate conducting sheet on an aligned T. Hollow symbols mark below-floor values. The finest grids use the thickness-invariant reduction checked against 3D at 4³, 8³ and 16³. See Junction_refined.csv, Extrusion.csv, Extrusion1024.csv and fig_lab.py.

## 07 · Flux redistribution around the slot

**Presentation.** The near-slot band accounts for a smaller fraction of the wall-induced change at later times.

Panel a gives the imposed local extraction rates at three observation times. The displayed samples are equally spaced for comparison. Connecting lines do not show the complete loading trace. Panels b and c compare RMS of the signed vector differences inside and outside 0.25 µm. Panel d gives squared share. Light lines are individual parents averaged over texture. The heavy curves use all six paired networks at each time. Selected grid can change across clocks. See Matched_fields.csv, Waveforms.csv and fig_main.py.

## 08 · Signed field in D27F

**Presentation.** The volume spread and fixed-exterior response are both resolved in D27.

Panels a–c show blocked x, y and z flux. Panels d–f show open and panels g–i show open minus blocked in the same component order. The section keeps x ≤ 0 at 900 s under Rb. The bar represents 1 µm. Both cutaway figures use ±24 µmol m⁻² s⁻¹. Full surface samples, pre-display extrema and saturation fractions accompany each cut. See Reference.csv, the signed NPZ and CSV, and views.py.

## 09 · Signed field in D29F

**Presentation.** A clear change near the slot does not resolve a change in concentration spread.

Rows a–c, d–f and g–i follow the blocked, open and difference layout of Figure 08. Coordinates, scale and view are held fixed. These are signed simulation components in one orientation arm. The SD interaction requires all four arms. See Reference.csv, the signed NPZ and CSV, and views.py.

## 10 · MJ1 forced-current replay

**Presentation.** The archive supports a conditional voltage change over 10–300 s.

Panels a–d show measured current, integrated charge, measured voltage against time and measured voltage against charge. The blue sequence and red dynamic lines give means and the envelopes give observed file ranges. Panel e overlays the nominal model changes. Panel f gives mean signed errors, with solid particle and dashed empirical predictions. Charge starts with the first right-held active interval. The unknown initial SOC and unobserved preparation preclude absolute scoring. See Partial_traces.csv.gz, Voltage_summary.csv, fig_lab.py and [data attribution](Measurements.md).

## 11 · Experimental limitations

**Presentation.** Starting inventory, scoring interval and optical sign each limit the claim.

Panel a changes only the assumed charge offset on the model curve. Solid particle and dashed empirical lines are descriptive. Panel b compares two common windows for the four previously seen 3C records. Panel c shows the earlier Xu line and the signed optical projection. The 35 min disagreement survives the stated baseline. These are distinct datasets. See Voltage_summary.csv, Current_summary.csv, Optical_scores.csv, fig_lab.py and [sources](Measurements.md).

## 12 · Microstructure and concentration

**Presentation.** Identical particles can carry different concentration fields when orientation or wall exchange changes.

Panels a and d map the assigned slow axis in R and F with grain outlines. Panels b and e show the blocked state and c and f the open state. D27 uses the last voxel center below x = 0 at 900 s under Rb. All concentration plots use the same color limits. The white opening is a void in the synthetic particle. See Reference.csv, the section NPZ and fig_main.py.
