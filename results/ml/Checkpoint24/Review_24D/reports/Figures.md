# Figure captions and source data

[Contact sheet](../figures/Contact_sheets.pdf) · [Discussion slide](../figures/12_Group_meeting.pdf) · [Local viewer](../Flux_viewer.html)

Figures 1–6 separate measured evidence and data quality from the simulations in Figures 7–14. Numerical intervals are deterministic resolution bounds. Repeated textures, clocks, windows and directions share their parent identity. The [source guide](Sources.md) gives DOI records and attribution.

Each plot lists its production script in the local archive. Source hashes identify the original calculation inputs. The linked plot data are derived exports.

## 01 · Forecasting a new rate

At 3C the particle response delays the predicted switch on all four held cells. Panels a–e compare voltage, taper, capacity, midpoint surface temperature and voltage versus capacity. The dashed vertical mark is 900 s. Panel f shows the cell mean and range of errors during the CC interval shared across four cells for each method. The measured 1 h cap censors cutoff. One study, four test cells. No measured SOC is inferred. Display table sampled every 10 s. Scores use original timing.

[PDF](../figures/01_Measured_transfer.pdf) · [SVG](../figures/01_Measured_transfer.svg) · [PNG](../figures/01_Measured_transfer.png) · Archive script `plates.py` · [Data](../figures/sources/01_Measured_transfer.csv) · [Source hashes](../figures/sources/01_Measured_transfer.json)

## 02 · Whole-cell forecast errors

Each circle averages 2, 2.5 and 3C trials of one held cell. Diamonds give equally weighted means. Above the line training ends at 1.5C. Below it, all rates for development cells are available. The extrapolated rate baseline has the lowest timing error but the largest taper-current error in the new-rate test. Each column has its own units. The range across four cells is descriptive.

[PDF](../figures/02_Forecast_errors.pdf) · [SVG](../figures/02_Forecast_errors.svg) · [PNG](../figures/02_Forecast_errors.png) · Archive script `plates.py` · [Data](../figures/sources/02_Forecast_errors.csv) · [Source hashes](../figures/sources/02_Forecast_errors.json)

## 03 · Texture and directional transport

Four independent synthetic grain networks each supply a random and a radial fast-plane texture. Numbers identify shared parents. Panel a shows the 95% screen and the mean absolute c-axis projection on the local radial direction. Panels b and c include both masks and three directions per texture. The low-G cluster includes transverse contacts with a narrower conducting end cap. The paired split excludes all orientations from a held network during fitting.

[PDF](../figures/03_Texture_and_prediction.pdf) · [SVG](../figures/03_Texture_and_prediction.svg) · [PNG](../figures/03_Texture_and_prediction.png) · Archive script `plates.py` · [Data](../figures/sources/03_Texture_and_prediction.csv) · [Source hashes](../figures/sources/03_Texture_and_prediction.json)

## 04 · The EIL-015 clock discrepancy

The supplied capacity-clock pairs imply apparent charge values that violate the 1.5 A integral in blocks B through E. The heat map tests all clock blocks and offsets from −5 to +5 rows using a fixed increment tolerance. Labels on the strongest matches are row shifts, with −2 assigning time two rows later. Only 85 cycles pass the original 1 mAh check. All 400 pass after this post hoc assignment. The diagnostic used the protocol as a constraint, so it cannot independently validate it.

[PDF](../figures/04_Clock_audit.pdf) · [SVG](../figures/04_Clock_audit.svg) · [PNG](../figures/04_Clock_audit.png) · Archive script `supp.py` · [Data](../figures/sources/04_Clock_audit.csv) · [Source hashes](../figures/sources/04_Clock_audit.json)

## 05 · Electrolyte fit reconstruction

Comparison with lines in Landesfeind and Gasteiger, Figure 8, panels b, e, h and k, DOI 10.1149/2.0571912jes. Markers are read from the published fitted lines and are not measurements. The entire 20 °C series and all 1 M anchors were withheld during reconstruction of the polynomial curves. Fit discrepancies for transport number and thermodynamic factor motivate a distinct rounded-coefficient sensitivity.

[PDF](../figures/05_Parameter_check.pdf) · [SVG](../figures/05_Parameter_check.svg) · [PNG](../figures/05_Parameter_check.png) · Archive script `supp.py` · [Data](../figures/sources/05_Parameter_check.csv) · [Source hashes](../figures/sources/05_Parameter_check.json)

## 06 · What the CT scan resolves

EIL-014, R06. a, Native grey levels at slice 766. b, Central 320 × 320 pixels sampled every four slices, with the tested contrast threshold range shaded. c, Six-connected dark paths in nested 96³ cubes after erosion, no change or dilation. Teal gives the five-region mean. d, Steady scalar diffusion in the same regions, each color denotes one center. A disconnected cube has zero conductance. e–f, Independent virtual contrast tests with Gaussian blur and voxel averaging. Error bars span four subvoxel positions. The dashed line gives true width. These images cannot establish real wetting or lattice orientation.

[PDF](../figures/06_CT_and_resolution.pdf) · [SVG](../figures/06_CT_and_resolution.svg) · [PNG](../figures/06_CT_and_resolution.png) · Archive script `visual.py` · [Data](../figures/sources/06_CT_and_resolution.csv) · [Source hashes](../figures/sources/06_CT_and_resolution.json)

## 07 · Where the liquid model leaves support

D13R open particle at 16 A. Circles mark first concentration violations, including the 0.35 M conservative threshold for the reconstructed activity and transport number. R01 also leaves the strictly isothermal condition immediately. Dotted horizontal lines in b indicate 25 and 50 °C. The 0.010 M regularization in c changes the property argument only. The rightmost panel weights all 96 electrolyte nodes equally and includes temperature. The traces after support loss illustrate extrapolation.

[PDF](../figures/07_Liquid_support.pdf) · [SVG](../figures/07_Liquid_support.svg) · [PNG](../figures/07_Liquid_support.png) · Archive script `visual.py` · [Data](../figures/sources/07_Liquid_support.csv) · [Source hashes](../figures/sources/07_Liquid_support.json)

## 08 · Wall access and voltage control

D13R matched trios with identical modeled active loading. The fourth trajectory imposes the full effective pore penalty. Circles locate 4.2 V. The target marker is 80% at 900 s, from a modeled 10% start. Separation in the current histories after the first switch produces the charge differences. Projection beyond the property envelope is a numerical sensitivity. Inspect paired numerical margins before interpreting d.

[PDF](../figures/08_Matched_curves.pdf) · [SVG](../figures/08_Matched_curves.svg) · [PNG](../figures/08_Matched_curves.png) · Archive script `visual.py` · [Data](../figures/sources/08_Matched_curves.csv) · [Source hashes](../figures/sources/08_Matched_curves.json)

## 09 · Packing reverses taper timing

Numerical responses at 16 A and fixed active loading. R and F denote random axes and radial fast-plane textures on the same four networks. Finite supply is a separate wall model on random axes. Penalty 0 to 1 reduces effective through-plane porosity from 33.5% to 31.24% at fixed storage. Values are from the common-clock study when available. Dots require both twins to pass all refinement checks and the sum of both numerical bounds to fall below the absolute effect. Each color scale is symmetric and specific to one endpoint. A longer CC period does not guarantee that both target conditions pass.

[PDF](../figures/09_Access_and_packing.pdf) · [SVG](../figures/09_Access_and_packing.svg) · [PNG](../figures/09_Access_and_packing.png) · Archive script `designplates.py` · [Data](../figures/sources/09_Access_and_packing.csv) · [Source hashes](../figures/sources/09_Access_and_packing.json)

## 10 · Lithium fields at three depths

Simultaneous sections at the separator-facing, central and collector-facing positive nodes. Depth is measured from the separator–cathode boundary. The lower row shows total vector magnitude with actual in-plane components. White voids are outside active material. One common scale per row, upper saturation at the largest within-plane 99.5th percentile. A withheld panel has no qualified field. The rendering is a simulated response conditional on the extrapolated cell current.

[PDF](../figures/10_Local_fields.pdf) · [SVG](../figures/10_Local_fields.svg) · [PNG](../figures/10_Local_fields.png) · Archive script `fieldview.py` · [Data](../figures/sources/10_Local_fields.csv) · [Source hashes](../figures/sources/10_Local_fields.json)

## 11 · Lag falls as layer variation rises

Opening the wall reduces the average particle lag while increasing through-electrode dispersion. Upper panels show D13R at 100 s from the separator toward the positive current collector. Lower panels pair contrasts sharing one open particle. Four networks each supply both textures. Equal charge occurs 10 s earlier on the same CC trajectory. Filled symbols use intact controls. Surface means include all active faces. The direct exterior-only test is separate. These numerical contrasts share extrapolated electrolyte properties.

[PDF](../figures/11_Two_scales.pdf) · [SVG](../figures/11_Two_scales.svg) · [PNG](../figures/11_Two_scales.png) · Archive script `designplates.py` · [Data](../figures/sources/11_Two_scales.csv) · [Source hashes](../figures/sources/11_Two_scales.json)

## 12 · Group meeting slide

One matched example for discussion. A real cross section of the synthetic D13R mask depicts the accessible cut in orange. Current histories share the same 16 A request. The 4.2 V switch moves later when the wall opens and earlier when access costs connected pore space. A deadline crossing would require 3.6072 Ah on this window. Neither primary trajectory reaches it.

[PDF](../figures/12_Group_meeting.pdf) · [SVG](../figures/12_Group_meeting.svg) · [PNG](../figures/12_Group_meeting.png) · Archive script `designplates.py` · [Data](../figures/sources/12_Group_meeting.csv) · [Source hashes](../figures/sources/12_Group_meeting.json)

## 13 · Why the coarse ratio works

The coarse axial errors partly cancel in open/intact ratios. a and b, Individual prediction errors in normalized conductance, prediction minus 96³ solution. The diagonal denotes equal additive error. c, Vertical ticks are the reference ratios. The dotted line marks the 95% gate. Independent ridge predictions promote D14R and D15F in error. There are four parent networks. The paired residual fit in the source table is an exploratory analysis after seeing the errors.

[PDF](../figures/13_Conductance_screen.pdf) · [SVG](../figures/13_Conductance_screen.svg) · [PNG](../figures/13_Conductance_screen.png) · Archive script `ratio.py` · [Data](../figures/sources/13_Conductance_screen.csv) · [Source hashes](../figures/sources/13_Conductance_screen.json)

## 14 · Current and material support

Eight matched texture cases on four networks. R02 reconstruction, reference heat loss. In a, the no-taper line crosses the 80% target at 14.43 A. At 10 A the full 900 s is inside the conservative property envelope but even ideal current cannot meet the target. In c the first unsupported state is capped at 900 s. Symbols are offset by ±0.085 A for visibility. A numerical pass on this screen is insufficient to establish calibrated cell physics or operating limits.

[PDF](../figures/14_Rate_limit.pdf) · [SVG](../figures/14_Rate_limit.svg) · [PNG](../figures/14_Rate_limit.png) · Archive script `domainplate.py` · [Data](../figures/sources/14_Rate_limit.csv) · [Source hashes](../figures/sources/14_Rate_limit.json)
