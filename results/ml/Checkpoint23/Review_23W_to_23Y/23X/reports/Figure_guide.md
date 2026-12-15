# Figure captions and source data

## [Can voltage predict a second cell?](../figures/01_Cell_transfer.pdf)

**The charge predictions are nearly tied. Ridge regression transfers better than the GP on discharge.**

The same four Cell 1 charge models predict Cell 2 charge (a) and discharge (b) in the first modified GITT cycle. Circles are reconstructed measurements. Diamonds mark test points beyond the training span. The band includes GP observation noise. The largest discharge miss is the high-voltage diamond. Even within the training span the GP trails ridge on discharge. One held-out cell cannot establish calibration.

Chien et al.  •  doi.org/10.1038/s41467-023-37989-6     /     Zenodo 5569522 v2, CC BY 4.0

scripts/experimental.py, scripts/score.py, scripts/figures.py, work/locked/raw_frozen.csv, data/observed_predictions.csv

## [Where does the uptake solve fail?](../figures/02_Bound_repair.pdf)

**The first backward Euler step can yield a negative trace even when the cell average remains positive.**

For reserve seed 30000, panel a plots the maximum negative excursion across cells, traces and reconstructed walls. All corrected curves coincide at zero undershoot. Panel b maps the worst of six original wall values per solid voxel at z = 0.9375 μm. The circle marks the offending trace in V9430. Gray denotes nonsolid voxels. This diagnostic shows a discretization error. Startup flux should not be interpreted as a measured hotspot.

23W reserve masks and frame assignments   /   23X original and locally corrected calculations

scripts/diagnosis.py, scripts/solver.py, scripts/figures.py, runs/R00_*_first_bad.npz and paired runs/R00_*/history.csv

## [How does the flux redistribute during uptake?](../figures/03_Matched_3D.pdf)

**At a common filling, the local flux remains heterogeneous even as its magnitude decreases.**

F1 uses nine shared rotations. The 32³ cutaways show normalized uptake (a). The slices at z = 2.0625 μm compare simulated flux at fixed time (b) and 80% filling (c). The flux scale is shared. Arrows indicate instantaneous projected directions, with weak projections omitted. Gray marks nonsolid regions. The 4 μm masks are synthetic and the vectors are dimensionless.

Site 5 rotations   /   matched seed 230810   /   contrast 8, β = 0.06, τ = 0.003, Bi = 1

scripts/volume.py and runs/F00_*_bath_32_12500/{time,fill,mesh,movie}.npz. The GIF samples the same trajectory. Only the two selected states have separate refinement checks.

## [Which preferences survive numerical uncertainty?](../figures/04_Design_margins.pdf)

**A directional advantage in one texture does not settle the best design for uniform filling.**

Positive favors V9430 under a directional drive (a) or U12 for peak spread (b). Horizontal bars sum the absolute changes of both designs. Open symbols mark abstentions. F1–F4 share nine frame IDs per draw. R01–R12 use different assignments across designs. For the nominal and fresh baseline points in b the finest result is shown, with sign agreement required across refinement paths. Other uptake points use the primary grid. The three resistance values are scenarios.

Numerical movement is a diagnostic, not a statistical confidence interval   /   one EBSD bank

scripts/analyse.py, scripts/margins.py, data/paired_design.csv, data/robust_decisions.csv and data/qualification.csv.

## [Does surface contrast relax after interruption?](../figures/05_Optical_relaxation.pdf)

**A second Ni-rich particle showed a strong rim response at interruption followed by decreasing contrast.**

Cell F was reserved as a whole. The maps (a) show optical intensity change with fixed rim and core contours. The current (b) turns off after 1,180 s. Core minus rim (c) changes from −6.01 to −1.95 and −0.38 percentage points. Alternate region widths preserve the ordering. Scale bars assume 34.7 nm per native pixel. The composition and observation differ from the NMC811 cell test. There is no calibrated conversion to 3D lithium concentration.

Xu et al.  •  doi.org/10.1016/j.joule.2022.09.008     /     Cambridge CAM.89944, CC BY 4.0

scripts/spatial_source.py, scripts/spatial.py, scripts/figures.py, data/Xu_maps.npz, data/Xu_protocol.csv and data/Xu_contrast.csv.

## [What would constrain normal resistance?](../figures/06_Resistance_information.pdf)

**The simulated boundary jump adds information that the inventory curve cannot supply.**

The heat map (a) shows synthetic derivatives with respect to log normal resistance, external exchange, sheet conduction and anisotropy. Columns add filling times, spatial bins, the wall jump and normal flux. Panel b removes the linear contributions of the other three parameters and shows the remaining sensitivity on a log scale. The assumed noise and forward law determine these values. No measured resistance was fit.

Nominal V9548   /   synthetic local perturbations   /   24 forward simulations

scripts/inference.py, scripts/margins.py, data/sensitivity_jacobian.csv, data/sensitivity_summary.csv and data/sensitivity_checks.csv.

## [Does digitizing the training data matter?](../figures/S1_Raster_transfer.pdf)

**Using only visible Cell 1 markers shifts the apparent model ordering on both branches.**

The supplied 501-point charge grid uses 27 retained charge markers. With that training set, the GP has charge MAE 0.1311 dex versus 0.1356 for interpolation. The median has the smallest discharge MAE, 0.1248 dex. Panels a and b retain the same Cell 2 pulses as Figure 1. The second arm measures sensitivity to training-data recovery and adds no independent cells.

Chien et al.   /   supplied 23X pilot and frozen charge grid   /   original Cell 2 scoring output

scripts/figures.py, kit/NMC811_Experimental_Pilot, work/cell2_pilot and work/locked/frozen_charge_predictions.csv.

## [Nominal refinement and design robustness](../figures/S2_Robustness.pdf)

**The nominal U12 advantage survives a 64³ check. Across orientations, V9548 limits the worst loss in uniformity.**

Panel a shows the U12 advantage for the nominal tensor assignment. H and P use the same 32³ endpoint but different refinement orders. Horizontal bars sum individual mesh and time movements. Panel b compares maximum shortfalls from the best simulated candidate across four shared draws and three resistances. Bars show the movement-adjusted limits. A lower value is preferable on both axes. No cross-objective weights were used.

Independent diagonal finite-volume assembly at 64³   /   12 simulated scenarios at common screening settings

scripts/independent.py, scripts/compare_fv.py, scripts/decision.py, scripts/reliability.py, data/FV_contrast.csv and data/regret_summary.csv.
