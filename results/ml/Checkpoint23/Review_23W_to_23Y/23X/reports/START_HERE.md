# Cell transfer and the limits of cathode ranking

On a second NMC811 cell, the Gaussian process (GP) tied interpolation on charge and trailed ridge on discharge. In 3D, U12 filled more uniformly in the nominal simulation, while V9548 was more robust to orientation changes. V9430 led on directional transport in three of four matched draws.

## Does the model transfer between cells?

Models trained on 35 Cell 1 charge pulses predicted apparent diffusivity from voltage. The charge MAE difference between GP and interpolation was only 0.000010 dex. Removing one pulse can reverse their order. The nominal 90% band missed 10 charge and 12 discharge pulses. Test another independently prepared cell with both branches before adopting the GP.

| Cell 2 MAE (dex) | Median | Interpolation | Ridge | GP | 90% hits |
| --- | --- | --- | --- | --- | --- |
| Charge | 0.1463 | 0.1211 | 0.1545 | 0.1211 | 25/35 |
| Discharge | 0.1225 | 0.1591 | 0.1217 | 0.1518 | 19/31 |

## Did the uptake calculation become reliable?

All 36 original failures recurred. Five would pass a cell-only bound check. The local repair passed all 13,903 time steps and conserved inventory. Both selected states passed the primary field and hotspot checks on 36 reserve and 12 fresh cases. The correction altered startup flux, so only the later, tested states support spatial interpretation.

## Which geometry should advance?

At 32³ the nominal uptake pair was unresolved. The 64³ check confirmed U12’s lower peak spread by 0.001781 against a 0.000703 allowance. Across four fresh draws at the same resistance, V9548 was more uniform in three and one was unresolved. V9430 led in conductance in three. Historical counts were 8/12 for V9548 uniformity and 9/12 for V9430 conductance, with different orientations assigned to each design.

## What survives changes in boundary resistance?

Across 12 simulated combinations of four shared frame sets and three resistance values, V9430 had the smallest worst-case conductance shortfall. V9548 had the smallest worst-case spread shortfall. These are conditional screening choices.

## Which measurements would change the decision?

For uniformity, measure time-resolved concentration across a registered particle at common filling. For through-flow, measure both sides of an indexed boundary and the normal flux under a controlled drive. All simulated draws come from one EBSD bank. The separate optical particle supports relaxation of contrast only. Neither experiment validates the 3D flux field.

Use coarse physical screening, then verify close margins. See Decision_and_figures.pdf for the evidence and Methods_and_evidence.md for the equations. These particle calculations cannot establish a full-cell charge time.
