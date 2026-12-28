# Why the local vector test failed

**Keep the local signed fields for diagnosis. Do not use them to validate grain-scale transport or rank structures.** D48 fails both the physical reference gate and the guarded prediction test. This does not negate the separately defined surface-lag test on the held drives.

[Mesh comparisons](../figures/Admission.pdf) · [Signed map](../figures/Signed.pdf) · [Interaction error](../figures/Interaction.pdf) · [Offline viewer](../viewer/D48_fields.html)

## The same physical solid

D48F and D48R use the same nine grains, slot and initial lithium inventory. Both meshes conserve a slotted volume of 48.66523 µm³, exterior area of 74.84316 µm² and a potential slot area of 14.97811 µm². Each graph is connected with 21 grain contacts. The 160³ nominal meshes retain 3,165,440 and 3,291,501 solid cells on the two placements. The smallest retained volume across the fine grids was about 0.0027% of a nominal cell. No uniform full-cell storage was assigned to a cut cell. Active faces and sheet currents are distinct.

The historical raster can converge in volume while overcounting area. The [geometry audit](../geometry_audit/Report.md) computes the limiting excess of the original raster, approximately 15.54% for the exterior and 41.5% for grain contacts. Our clipped exterior removes the former issue. Internal boundaries still follow coordinate faces. Their 160³ represented area spans 83.56 to 83.66 µm². The area-weighted sensitivity changed the same-wall contrast by less than its numerical allowance. This is insufficient evidence for a physically calibrated sheet law.

Relative to intact I, a slotted particle at the same count and density loses 3.2644% of active mass. Equal active capacity requires 1.033746 times the count and, for fixed envelope packing, that same factor in thickness. At fixed thickness and an assumed initial connected porosity of 30%, the corresponding slotted dry and liquid-connected values would be 27.638% and 30.000%. This example assumes no binder. A blocked reaction can coexist with a liquid-filled void. [Capacity table](../geometry_audit/capacity.csv)

## Numerical qualification

We compared full implicit trajectories at nominal 96, 128 and 160 cells per axis. At each placement, F and R, B and O, and M and Rb give eight distinct trajectories per level. Half-step controls use the lower mesh of each comparison. All five clocks, including the early ones, remain in the [native](../results/native_checks.csv) and [restricted](../results/restricted_checks.csv) tables. Each table contains 320 unique comparisons. Step controls are common to both definitions. The [audit](../results/admission.csv) separates selection of the late mesh pair from the admission of each event.

| Comparison across the five clocks | Native intersection | Fine values averaged onto lower cells |
|---|---:|---:|
| Mesh change from 96³ to 128³ | 0 / 80 | 80 / 80 |
| Mesh change from 128³ to 160³ | 20 / 80 | 80 / 80 |
| Half-step check on 96³ | 80 / 80 | 80 / 80 |
| Half-step check on 128³ | 80 / 80 | 80 / 80 |

Every numerator is a numerical pass count within the same simulation network. The 24L averaging convention by itself would select 128³ as the reference. The registered native convention triggered 160³ for the entire late network. We kept both. Their different results can be traced to within-cell variation. The squared-error decomposition closed to a worst relative residual of 4.55 × 10⁻¹⁴ or less.

At 900 s the 128³-to-160³ native comparison passed only for FB, four of 16 mesh checks. Twelve failed the x-component test. Two of those also failed the vector norm. The median relative x difference was 11.29% and the largest was 12.63%. In contrast, volume-weighted concentration motion remained at or below 0.33%. The native top- and bottom-decile overlaps were at least 0.869 and 0.907. The 90th percentile directional deviation ranged from 2.34° to 3.63°. Agreement on these diagnostics cannot excuse failure on a Cartesian component.

Averaging first removes a median 63.41% of the squared vector discrepancy at that clock. It also changes the reference norm and decile masks. The comparison is useful for a spatial average. It cannot support the same statement about structure inside each cell.

## Predicting the signed interaction

The 64³ field was evaluated against the two fine pairs in common 125 nm bins on the actual solid. The near region uses bin centers within 0.25 µm of the slot. Subtract the two signed histories within each wall condition, then subtract the blocked result from the open one. All norms below use the resulting vector. The parent requires both textures, both regions and both placements. The [decisions](../results/H_decisions.csv) separate pure arithmetic from reference admission.

| Time | Native selected pair | Raw median | Adjusted median | Arithmetic below 10% | Complete local pass |
|---|---|---:|---:|---:|---|
| 800 s | 128³–160³ | 4.06% | 9.38% | 4 / 8 | No |
| 850 s | 128³–160³ | 4.17% | 9.27% | 6 / 8 | No |
| 900 s | 128³–160³ | 4.37% | 10.96% | 1 / 8 | No |

Under the earlier averaging convention, the admitted 96³–128³ pair still permits just one of eight adjusted comparisons at 900 s. Its median was 11.21%. The local no-go therefore survives the change of definition. All eight 900 s signals on both fine pairs exceed the eleven-allowance floor. Insufficient accuracy and the native reference failure explain the decision.

In µmol m⁻² s⁻¹ the joint 900 s median reference RMS was 0.17194, median error 0.00726 and median allowance 0.00989. The fixed 0.0063104 term contributes materially to the allowance and remains unchanged. The largest permitted allowance before failing is $(0.10R-e)/1.10$. The near region occupies 9.21% of the active volume and contributes 11.70–21.08% of the squared discrepancy. A local remedy confined to the slot would leave most of the squared error elsewhere. See the [error budget](../results/spatial_error_budget.csv).

For the interaction, changing placement at 160³ shifted the field by 0.87–1.00% of its centered RMS. The 90th-percentile directional discrepancy of the registered prediction spanned 2.29° to 4.21°. No component flips occurred where both values cleared 0.063104 µmol m⁻² s⁻¹, but coverage for an individual component was only 24.6–65.6%. Angles near zero flux are uninformative. For the four absolute trajectories, 64³ versus 160³ registered RMS error ranged from 0.266 to 0.521 µmol m⁻² s⁻¹ across the two regions and placements. Peak normal grain half-contact fluxes at 160³ ranged from 22.13 to 32.44 µmol m⁻² s⁻¹. Treat peaks as grid-dependent. [Interaction and open-M components](../results/registered_components.csv) · [All absolute components](../results/absolute_components.csv) · [Contacts](../results/fine_contacts.csv)

## Surface contrast at matched inventory

For the modified history M at 900 s, the following intervals enclose the two mesh placements and their pointwise mesh and step movements. These are **diagnostic intervals**. They exclude zero numerically, but the joint field reference did not qualify. The [event table](../results/surface_decisions.csv) retains this distinction and also provides Rb.

| First minus second | Exterior-only lag, mol/m³ | All-wetted lag, mol/m³ |
|---|---:|---:|
| FB − RO, mixed exposure | −137.17 to −112.89 | +174.69 to +198.17 |
| FB − RB, fixed blocked | −1287.48 to −1257.55 | −1287.48 to −1257.55 |
| FO − RO, fixed open | −879.91 to −858.72 | −499.56 to −478.04 |
| FB − FO, fixed F | +733.32 to +755.12 | +663.84 to +686.78 |
| RB − RO, fixed R | +1132.76 to +1162.21 | +1444.62 to +1473.27 |

The old F-blocked minus R-open exterior contrast switched from +26.02 to −22.41 mol/m³ across two raster conventions. With the clipped outline the centered and shifted 160³ exterior estimates are −125.03 and −124.98 mol/m³. Replacing the exterior-only average with the wetted surface average on these same simulations instead gives +186.43 mol/m³ on both placements. The open slot contributes a substantial wet area at a different concentration. A single mixed-wall number conflates this change with the assigned texture.

**Recommended numerical next step.** Compare a conforming internal grain mesh with the present cut exterior using the same centers, slow axes and boundary laws. Preserve the Cartesian x test, compare independent integration of the two sheet half-contacts and retain both pre- and post-averaging measurements. The most informative immediate experiment is the [same-state registration control](../imaging/README.md).
