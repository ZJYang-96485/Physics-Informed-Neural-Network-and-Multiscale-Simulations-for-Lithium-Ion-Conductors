# 24M-W | What the archived particles can establish

**Decision.** Test each particle at matched inventory and wall access. Keep its wetted surface lag separate from the exterior image contrast and the local signed-flux test. On D115 a pooled historical response predicts the wrong open-wall orientation effect even though the same sign is common on the other five networks. These are exposed simulations. The reanalysis supplies no new holdout.

[Surface comparison and caption](Historical_surface.md) · [All contrasts](surface_pairs.csv) · [Surface states](surface_states.csv) · [Historical controls](historical_controls.csv) · Numerical checks

![Archived surface effects at 900 s](Historical_surface.png)

## 1. Correct the physical comparison

The wall and texture assignments confound the old FB − RO comparison. Here F and R use two slow-axis assignments for one grain network. O and B use the same removed material with a fully accessible or blocked slot, respectively. The exterior faces remain wet. Define the active lag using solid-side traces before the wall drop,

$$L=\bar c-\frac{\sum_{\eta_i>0} A_i c_{s,i}}{\sum_{\eta_i>0} A_i}.$$

The original 24J observer used arithmetic means over wet faces on a uniform Cartesian mesh. All faces on one mesh have equal area. Reconstructing the mean from the exterior mean and the wetted slot mean reproduced 4,040 archived event lags to within $2.28\times 10^{-11}$ mol m⁻³. The same total concentration trace cannot be recovered by subtracting a uniform film drop from the bath with mixed transfer coefficients.

### D48 under M at 900 s

The values below use the 96³ and 128³ pair. The 128³ result supplies the central value. For each contributing arm, the numerical allowance is the absolute difference between the 128³ and 96³ arms at nominal 5 s plus the absolute change on 96³ at nominal 2.5 s. The sum of these allowances gives the half-width. This deliberately retains both sources of sensitivity and gives no bound on unknown physical geometry error. All 320 original D48 exterior contrasts, sensitivities and decisions reproduced.

| Lag difference in mol m⁻³ | Original redrawn geometry | Repeated 32³ labels |
|---|---:|---:|
| FB − RO, exterior | +26.02 [2.83, 49.21] | −22.41 [−40.51, −4.31] |
| FB − RO, all wet faces | +327.44 [296.82, 358.07] | +290.02 [272.31, 307.72] |
| F − R, blocked | −987.73 [−1003.32, −972.14] | −1033.61 [−1054.35, −1012.88] |
| F − R, open, all wet faces | −439.07 [−476.53, −401.62] | −475.53 [−491.96, −459.10] |
| Open − blocked, F, all wet faces | −766.52 [−794.20, −738.84] | −765.55 [−784.10, −747.00] |
| Open − blocked, R, all wet faces | −1315.18 [−1340.54, −1289.81] | −1323.63 [−1342.25, −1305.01] |

Opening the slot adds a wet surface that also changes how current redistributes. In D48, those changes act differently in F and R. On the redrawn geometry the access change under R reduces lag by 548.66 mol m⁻³ more than under F. A positive FB − RO value can coexist with a negative F − R value under both fixed wall states. The redrawn exterior sign also loses resolution on the 128³ and 160³ sensitivity, +9.20 [−27.59, 46.00].

### Six previously exposed networks

At 900 s on the original redrawn geometry under M, median active F − R lag was −654.90 mol m⁻³ with B and −301.34 mol m⁻³ with O. The effects were negative on six blocked and five open networks. The sixth open case, D115, was positive by +42.91 [2.25, 83.56] mol m⁻³. The same comparison under Rb, +38.83 [−0.71, 78.37], remains unresolved. The larger mesh pair and both fixed-geometry results remain in [the table](surface_pairs.csv). D115 was identified after examining these historical outcomes.

In the D115 M open case, the direct 64³ calculation estimates +39.03 mol m⁻³. A fixed kernel averaged by texture and wall from four earlier networks estimates −597.56 mol m⁻³. For M over all six networks with both texture assignments, the mean absolute 900 s lag errors were 41.53 and 30.77 mol m⁻³ for direct 64³ under B and O, compared with 244.04 and 190.61 mol m⁻³ for the inherited kernel. These are single-clock descriptive differences. They do not qualify a model on a held waveform. The paired mean in `historical_controls.csv` is a diagnostic lower limit on squared error for any method assigning one value to the two textures at identical volume and area. It uses the outcomes and cannot be a forecast.

## 2. What the field test actually checked

The 24L-W benchmark describes the signed wall-by-history interaction on common 32³ registration bins. The crossed comparison has 96 selected regional rows. Each cell below uses 24 rows from six networks, two textures and two regions. The error allowance includes mesh and time movement plus 0.0063104 µmol m⁻² s⁻¹. The bound is $(e+u)/(R-u)$ with $R\le11u$ unresolved.

| Predictor and fine geometry | Raw median | Conservative median | Both regions | Both textures |
|---|---:|---:|---:|---:|
| Redrawn, redrawn | 4.56% | 13.28% | 0/12 | 0/6 |
| Redrawn, fixed | 11.39% | 17.06% | 0/12 | 0/6 |
| Fixed, redrawn | 11.48% | 20.91% | 0/12 | 0/6 |
| Fixed, fixed | 1.73% | 7.36% | 12/12 | 6/6 |

All 24 original raw errors were below 6.26%. Once uncertainty was included, only D114R in the full region passed. Nineteen regional tests missed and four were unresolved. Fixing all geometry labels reduced median mesh movement from 0.004995 to 0.000998 µmol m⁻² s⁻¹. It also changed the particle. The two mismatches quantify the risk of comparing solutions for different shapes. Passing the fixed test supports convergence conditional on that voxelized shape. It cannot establish the physical outline, an accurate native field or measured ion motion.

All four D113F vector decisions replayed from the signed bins. **Zero of 144** eligible child reconstructions met the physical conditions. Their local balance diagnostics peaked below $6.53\times10^{-14}$ while mismatch at outer contacts reached 0.0482 in normalized units. Conditional mean H error fell from 5.40% to 4.32% with the earlier transfer model. The linear alternative reached 4.38%. Missing face and interface consistency invalidates either as a certified field. The apparent gain applies only to eligible blocks. See conservation, scores and the physical model.

## 3. Recover forcing, coefficients and exposure

The original 24E D17R blocked trajectory used the central cathode node at zero-based index 15 of 32. The archived simulation's concentration and molar flux arrays independently reproduced the two historical cumulative drives. First compute $r=N_{15}a^*/(L c_{max})$ using $a^*=7.153061951949825$ and $L=4$ µm. Integrate by trapezoids on native solver times. Interpolate the cumulative inventory onto the 5 and 2.5 s schedules shortened at the named events. For $x=q_{Rb}(t)/q_{Rb}(800)$ before 800 s, $q_M=q_{Rb}+0.8q_{Rb}(800)x^2(1-x)^2$. For later times use $q_{Rb}$. Both begin at 0.7949617296261753 fractional occupancy.

- The recorded loss at 800 s is 0.2512555477668181 and at 900 s it is 0.2830484609181938. Incoming M minus Rb increments at 800 s differ by −7.87661 × 10⁻⁶ and −1.98197 × 10⁻⁶. Subsequent increments match exactly. [Drive checks](drive_check.csv) cover 181 and 361 intervals. [Native cumulative curve](D17R_native.csv) includes 1,144 times. The source trace is a modeled cell history. Its original temperature at 900 s was 47.44 °C. The imposed drive alone carries no temperature-dependent particle law.
- [Geometry checks](geometry_check.csv) reconstructed both D48 and D116 textures at all five meshes from 32³ to 160³ using the archived centers, weighted nearest-neighbor construction, axes, rotation and slot definition. Every one of the 20 cases matched. Native audit gives exact file locations and hashes.
- 24C and 24D define the seven fixed poles. Re-fitting all 32 included 24D calibration records with $h=q(\bar c^*-c_s^*)/r$ and nonnegative weights on $1-\exp(-t^*/\tau)$ recovers [the coefficients](inherited.csv) within $1.96\times10^{-15}$. The [pooled values](inherited_mean.csv) weight D13–D16 equally within wall and texture. Limited historical arms only exist for random texture in this subset. The nominal 20 s time step underresolves the 1.6 s mode. Replacing the solid trace by the uniform-wall bath shortcut incurs up to 0.02010 dimensionless response error for quarter exchange, versus below $2\times10^{-13}$ for blocked, open, intact and partial-mouth controls.
- In 24D, the maximum charge integral discrepancy among 30 records was $1.95\times10^{-15}$ in relative terms. Transferring the layer drive across the particle discretization still changed the integral by up to $2.30\times10^{-4}$ relatively. Six of 30 primary mesh comparisons failed the old local test. All twelve refined checks passed. The difference between common and active surface contrasts in Common_surface was already present there. These tests used earlier definitions and cannot replace the current uncertainty screen.

### Parent independence

Geometry lineage reproduces the prior center, cut, pre-cut and R identifiers for D1–D118 and preserves both natural and archived F assignments. All six D119–D124 candidate geometries have nine grains and unique center, cut, pre-cut and 32³ reflection/label-canonical digests relative to the historical set and each other. **D124F shares the nine-element natural slow-axis sequence 112212012 with regenerated D88F.** D88's archived mechanism assignment is 001000012. D124 remains flagged as a new geometry with axis-pattern overlap. No outcomes were examined for the candidate networks in this audit.

The exposure scan considered 188,326 path records and searched 11,143 relevant readable text files under the inherited 24L criteria, extended to 24L-W titles and exact geometry fingerprints. It retained the first hit per text file. All 28 filename hits were 23D CT paths. Five matching 23D tables refer to unrelated CT specimens T2_1, T2_2 and T3_0 through T3_2. Two other content hits were digit substrings in scientific values. Ninety unavailable staging paths were covered using 80 files from the isolated pinned publication and ten original figure captions. Substitute audit found no matches. This is a targeted historical screen. It does not search all numeric arrays, external unpublished work or the other machine's new work. Only complete evaluated parents may enter a result count.

## 4. Experimental and imaging limits

- 24E contains four historical Kim test cells, each at three rates and represented under three model labels. The curve check confirms 12 unique measured traces. At 3C the 240–900 s absolute charge errors were 25.22 mAh for the empirical rate model, 84.88 mAh for the particle model and 98.42 mAh for RC. On the four particle traces the observed taper occurred 85.75 s earlier on average. A post-hoc time shift changed signed error from +84.88 to −42.76 mAh. It uses the known endpoint transition and cannot count as a prospective gain. Electrical fits in MJfit stay outside the particle response coefficients.
- In 24L-M two slow-history calibration labels reduced D1Slow charge MAE by 35.28% in the historical rise model but raised D1Fast error by 33.17%. The 46 D1Slow records spanned 31 channel labels and the 43 D1Fast records spanned 32. Channel IDs do not certify distinct cells. Neither study paired those cells to simulated particle networks.
- At 900 s with independent ±10 nm tested offsets, all six historical D113–D118 networks cleared three times the aligned synthetic noise SD (6.722 mol m⁻³). With 0.05% independent thickness error the SD rose to 20.163 mol m⁻³ and only three networks cleared the threshold. At ±25 nm the counts fall to four and two. D116R had a negative allowance-adjusted margin of −24.84 mol m⁻³. The same synthetic screen is easier at 800 s, but 900 s remains primary. These are hypothetical instrument scenarios. A projected concentration cannot identify all components of a local vector. Screen table
- The separate 5.1532 Ah ideal reference needs 3.60724 Ah. A 10 A ceiling permits 2.50 Ah in 900 s and 58.51% SOC from 10%. No setting in the particle response can remove that ceiling.

**Measurement to prioritize.** Acquire a matched open and blocked pair on a specimen of known orientation with independently verified wetted area, an independently calibrated thickness map, fixed fiducials, and synchronized current and temperature. Measure the solid-side near and far concentration after equal cumulative inventory. The repeated pair should quantify the combined contrast uncertainty before interpreting the 900 s sign.

## 5. Verification boundary and reproduction

The working copy in `review/` preserves the supplied tests. Source log records exact commits, Git blobs, SHA-256 values, commands, process CPU and elapsed times. The 24L-M files were retrieved at their earlier pin only. All 25 requested short-name inputs passed the supplied size and digest check, both historical tests passed and the isolated 24L-W replay checked all 135 members of its index. All five pinned source groups were available. The comparison of past trajectories reuses existing event tables and saved bins. No production trajectory was regenerated here.

From this directory with the existing project Python and assertions enabled, run the following in a separate copy. Native checks require local prior archives. The verified historical copy is enough for the supplied tests, the isolated W replay and the figure.

~~~powershell
Push-Location review
python -B restore.py --cache ..
python -B test_24M.py
python -B check_curves.py
Pop-Location
python -B W/src/check.py
python -B history_plot.py
python -B inherited.py
python -B native_recheck.py
python -B surface_pairs.py
~~~

The original exposure records are preserved. A subsequent filesystem scan can see newer work or fewer staging copies. Its counts should be dated separately. The two exposure scripts reconstruct geometric identifiers and screen historical text without changing the source records.

Historical data attribution follows the supplied source ledger. [Dain Kim et al.](https://doi.org/10.17632/75dyz5mt6d.1) and [Yong Jin Jeong](https://doi.org/10.17632/npjy7vdgky.1) are credited under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Recomputed timing, noise and lag sensitivities are derivative analyses. No experimental files belong in the cross-device particle packet.
