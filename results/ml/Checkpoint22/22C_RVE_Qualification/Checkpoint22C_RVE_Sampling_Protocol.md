# Checkpoint 22C — Frozen sampling and acceptance protocol

## Registration and preservation

The actual repository HEAD is recorded in the fresh CP22C baseline. Historical CP22A/22B manifests and protected-file hashes were checked before new calculations; their obsolete HEAD assertions were not invoked. No previous script, data or notebook was changed.

The physical plan was frozen at`2026-12-03T03:16:03.003366+00:00`before any new transport output. `RVE_protocol_v1.json` records hashes for `roi_sampling_manifest.csv`,`case_manifest.csv`,`ROI_resource_estimates.csv` and `source_registry.csv`. This report renders that frozen design; the 5% threshold is the project's pre-registered decision rule, not a universal RVE size criterion.

## Sources and spatial layout

Only the two existing NLR NMC532 1-UNCAL three-phase252³ images are used. Array order is z, y, x; spacing 0.398 µm isotropic. Label0 is model-assigned pore, label1AM, label2numerically reconstructed CBD. AM masks and voxel registration are verified between omega = 0.01/0.99; CBD is not experimental ground truth. The unrelated binary pore-plus-CBD crop is excluded from this population. [Original NLR source](https://www.nlr.gov/transportation/battery-microstructure-library-data).

The midpoint 126 splits each axis into low/high halves. Ozyx identifies the eight fixed octants; 0 means low, 1high. Each nested cube is centered within its126³ octant using start=126*half+floor((126−size)/2)on each axis. The selected common sizes are[96, 112, 126]; the largest is 126³. Its source coverage is 100.0%; the eight126³ cubes tile all 252³ voxels without overlap.

ROI size was selected before transport using both reconstructions'phase masks, accessible-voxel upper bounds and available memory. Candidates126,120,112 were considered in that order. The whole252³ domain was estimated at 7,518,137accessible unknowns and 5.10 GiB solver peak, above the declared limits; no full sparse solve was attempted.

## Calculations

The primary plan has 72 cases: eight blocks×three sizes×three directions. Largest-size paired omega = 0.99 and transverse-periodic cases add 24 each. Up to 12segmentation cases use fixed opposing octantsO000/O111, two CP22B morphology scenarios and all three directions. If a resource fallback reduces the unique size list, the exact counts in the frozen manifest govern rather than duplicated size entries.

Normal faces impose a unit **normalized** concentration difference. Transverse faces are insulating in primary/CBD cases and periodic only in the BC sensitivity. AM/CBD are impermeable; only the assigned pore mask has coefficient1. No absolute D0 is supplied. D_eff/D0 is normalized by the full sample cross-section, tau=epsilon_accessible/(D_eff/D0). The solver, half-cell reservoir treatment, CG/Jacobi and acceptance logic are reused unchanged from 22B.

## Numerical and resource gates

- At most1,500,000 unknowns, 3,000CG iterations and 90 s per isolated worker.
- Primary CG rtol1e-8; flux balance and energy-flux relative error each<=2e-5; concentration bounds and coefficient bounds must pass even if CG terminates successfully.
- Total charged worker wall budget1,800 s, including startup and input reads. At least 92 s must remain to launch another case. Charges persist across resume.
- Before and during each solve, estimated/observed worker memory must not exceed50% of current available RAM. Polling interval 0.05 s; OS peak RSS is also recorded. Unsafe cases stop the study rather than trigger location-specific ROI changes.
- Segmentation runs only after the required study is attempted, all primary cases pass, and a conservative projection fits remaining budget. Dilation is limited to non-AM voxels. No automatic model or condition expansion occurs.

The memory estimate is 192 MiB+600bytes per accessible voxel+48bytes per ROI voxel, covering the inspected CSR/COO/edge/CG allocation pattern and runtime overhead. It is a planning estimate, not a proven allocation bound; live and peak measurements are independent checks.

## Pre-registered scientific gates

For every block/direction, compare the two largest sizes with delta_size=abs(f_large−f_small)/max(abs(f_large), abs(f_small))<=0.05. The smaller-size trend is also retained. For largest-size primary blocks, require delta_location=(f_max−f_min)/f_max<=0.05 in **every** direction. All eight numerically accepted blocks must be present. Standard deviation uses ddof = 1 as a descriptive spatial statistic; no independent-specimen confidence interval is computed.

BC and paired-CBD robustness use the same symmetric relative-difference definition and 5% limit for each of 24 pairs. Signed changes relative to omega = 0.01/insulating are additionally reported. Failing CBD robustness requires separate reconstruction-conditioned results, not averaging reconstructions.

Numerical, size and spatial failure givesNO-GO. Promising numerical/size/spatial convergence with unresolvedBC/CBD physical sensitivity givesCONDITIONAL. Passing these geometric gates may qualify a normalized imaged-volume response only under the stated model; it never automatically qualifies the 160 µm coating, experimental conductivity or solid Li mobility.
