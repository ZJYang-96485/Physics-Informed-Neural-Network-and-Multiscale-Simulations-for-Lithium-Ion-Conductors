# Does the omitted tangential flux explain D48's rapid recovery error?

**The correction increases the discrepancy at 48³.** Restoring the missing tangential term on the curved exterior increases the simulated recovery in every arm. The frozen v1 estimate is already lower than the original 48³ solution after an abrupt interruption. The four-arm mean absolute gap grows from 14.79 to 17.34 mol/m³ when the reference face law changes. This sensitivity does not resolve the short-time problem.

## Abrupt stop at 120 s

The comparison uses the original Pulse25 drive. During rest, the bulk mean stays fixed. Recovery is the drop in bulk-minus-wet-surface concentration from 122 to 240 s. All entries are in mol/m³. Texture F or R and blocked (B) or open (O) slot define four variants of one D48 solid. The correction combines mean normal, centroid and tensor terms. The last column isolates the increment from adding the tensor term to the first two.

| Arm | Frozen v1 | Original 32³ | Original 48³ | Corrected 48³ | Total change at 48³ | Tensor increment at 48³ |
|---|---:|---:|---:|---:|---:|---:|
| FB | 684.36 | 677.91 | 697.21 | 700.48 | +3.27 | +3.15 |
| FO | 528.05 | 514.03 | 548.13 | 550.16 | +2.03 | +2.20 |
| RB | 856.44 | 838.93 | 872.33 | 875.26 | +2.93 | +3.05 |
| RO | 587.10 | 570.75 | 597.45 | 599.43 | +1.98 | +2.18 |

**The choice of reference grid reverses the sign of the discrepancy.** The original recovery increases by 19.30–34.10 mol/m³ when moving from 32³ to 48³. The corrected results increase by 18.26–33.20. On 32³ the correction brings the reference closer to v1 in all arms, while on 48³ all four gaps widen. A coarse-grid match could therefore be misleading. The two grids alone cannot establish a convergence rate or separate the effects of grid resolution and grain assignment.

## Gradual stop and wetting effect

From 722 to 840 s, the total 48³ correction increases recovery by 0.31–1.05 mol/m³. The four-arm mean absolute gap to v1 changes from 0.47 to 0.63. This effect can be comparable to the mesh change for this gentler rest. At 900 s the wetting interaction in lag, (FO − RO) − (FB − RB), is +55.83 originally and +55.99 after correction. Its sign is stable here.

All eight corrected 48³ recoveries fall inside the **old** 64³ numerical ranges. At most the shift uses 17.5% of the old half-width for the first stop and 35.6% for the second. These ranges describe the original face law. A revised uncertainty bound would require rerunning the corrected law across placements and refinement levels. Preserve the primary scores and prioritize matching reference resolution and short-time dynamics before changing the closure in a reduced model.

## Why the location of the approximation matters

The 24M-I oblique test exposed a real omission. For its rotated tensor and unit normal, the old approximation gives a dimensionless outward flux density of −0.320506 against the exact −0.263744. The D48 generator instead assigns one **Cartesian** slow direction to each grain. The tensor cross term vanishes on every axis-aligned face. It can still enter on the curved exterior because the local normal rotates between y and z.

At nominal 48³ the tensor term can contribute on 69.94% of the curved area for F and 57.79% for R. At that grid, 9,017 of 9,072 curved facets have an admissible same-grain gradient stencil, covering 99.36% of the curved area. The other 55 retain the arc-average normal correction only. In a manufactured unit z gradient on the R solid, area-weighted RMS normal flux error over **all** curved faces declines from 0.002962 to 0.000112 in dimensionless units. The residual comes from the unsupported faces. The per-face manufactured bath verifies this local identity only. The transient runs use one common bath.

The model still uses a two-point internal law. Of the 257,154 same-grain links at 48³, 17,082 have nonorthogonal centroid separation. On grain boundaries 1,027 of 25,084 cell-to-sheet incidences have tangential offsets. These are distinct geometric approximations even for an exactly diagonal tensor. Their effect on aggregate recovery remains open.

## Verification

All 24 single-threaded trajectories completed, with 10,800 accepted steps. The original 48³ lag agreed with all 1,800 archived values within 7.28 × 10⁻¹² mol/m³. Across 32 local affine checks the largest dimensionless error on supported stencils was 4.45 × 10⁻¹⁶ or less. The largest normalized cumulative mass defect was 8.84 × 10⁻¹⁴. The occupancy range was 0.64806–0.79496. No GMRES fallback was needed. The batch used 1,251.35 s summed job wall time and 1,229.19 s measured process CPU. Replaying the saved traces without the external kit reproduced all seven CSV digests.

## Scope and reproduction

The [plan](SENSITIVITY_PLAN.md) fixes the comparisons. The [mathematical methods and replay instructions](METHODS.md) define the face law, conditioning check and fallbacks. The comparison uses saved trajectories, the [prior recovery audit](../checks/audit/recoveries.csv) and, for the full 48³ baseline check, the 24N kit's `reference/compact/pulse.csv`.

| Evidence | Contents |
|---|---|
| [Summary](results/summary.json) and [audit](results/audit.csv) | Input hashes, bounds, conservation and solver diagnostics |
| [Geometry](results/geometry.csv) and [affine tests](results/affine.csv) | Curved area, stencil coverage and local closure accuracy |
| [Recovery](results/recovery.csv) and [mesh](results/mesh.csv) | All four arms, two rests, two grids and three face laws |
| [Lag](results/lag900.csv) and [contrasts](results/contrasts.csv) | Endpoints, trajectory differences and paired effects |

These comparisons share one simulated grain network, one grid placement and one previously exposed drive. The two stops differ in inventory and prior exposure. No new waveform, refitting, experimental correspondence or native field validation enters the analysis.
