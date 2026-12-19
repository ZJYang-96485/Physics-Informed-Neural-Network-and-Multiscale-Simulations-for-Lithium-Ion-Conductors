# 24F | What transfers to unseen cells and grains?

171 of 180 new fields passed initially. After targeted refinement, 180 of 180 passed.

## Fixed reference | 900 s

At 10 A from 10% SOC, the 5.1532 Ah model accepts 2.500 Ah in 900 s and reaches 58.51%. It needs 3.607 Ah to reach 80%. The deficit is 1.107 Ah (21.49 percentage points). Even at unity efficiency, the lower bound is 1,298.61 s.

## 01  Can we predict taper on new cells?

**External test open.** On four previously disclosed Kim cells at 3C, the empirical control gives 16.25 s switch MAE and 25.83 mAh charge MAE at 900 s. The particle model gives 85.75 s and 85.53 mAh. The combined revision gives 93.75 s and 87.22 mAh. Omitting one cell leaves 72.7–85.3 s extra error over the control. The ten external cells cover only 0.5C and 1C.

## 02  Do rotated flux components converge?

**Restricted to tested operators.** Three grids give 0.51% vector error at 64³, with order 1.99. Omitting mixed terms leaves 31.86% in the legacy test. Two contact laws pass the affine cut-cell test on three meshes. At 32³ the finite-resistance staircase still gives 16.9–19.9% error across placements. The extruded EBSD section cannot resolve transient z flux.

## 03  Does the slot effect survive refinement?

**Numerical evidence only.** On two historical networks, the 0.25 µm band carries 55.1% then 39.3% of squared open-minus-blocked flux change at 100 and 900 s. All 12 paths decline by at least 11.9 points versus at most 1.9 points of sensitivity. One optical line reverses sign at 35 min (-0.0355 observed, +0.0053 predicted). Vector validation remains open.

## 04  Does the correction transfer?

**Early response only.** With prescribed currents on two new networks at 100 s, 9/12 middle-depth fields pass initially. RMS flux MAE falls from 0.131 to 0.038 µmol/(m²·s) with ridge (parents 0.022–0.053). At 900 s all 12 qualify, but MAE rises from 0.155 to 5.029. With all three depths, ridge MAE reaches 5.159 at 900 s. Its offset grows with cumulative loss. Transverse conductance fails refinement.

## Next measurement

Hold out a new MJ1 cohort with synchronized voltage, current, temperature, initial capacity and controller markers through the full 2–3C taper. Score the frozen forecasts once.

91,917 historical hashes and Git state verified. Five isolated CPU replays passed.

[Evidence and decisions](reports/Assessment.md) · [Methods](reports/Methods.md) · [Transport equations](reports/Transport.md) · [Figures](reports/Figure_guide.md) · [Offline viewer](Flux_24F.html) · [Replay transcript](reports/Replay.txt)

[Executed review](notebooks/Review_24F.ipynb) · [Reproduction](reports/Reproduction.md) · [Runtime](reports/Runtime.md) · [Depth checks](reports/Coverage.md) · [Component errors](reports/Depth_interpretation.md) · [Reference sensitivity](reports/Reference_sensitivity.md)
