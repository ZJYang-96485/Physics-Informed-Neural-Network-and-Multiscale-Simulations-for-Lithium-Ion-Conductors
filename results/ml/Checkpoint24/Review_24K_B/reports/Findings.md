# Does a more resolved particle recover where lithium flows?

**The 64³ solver improves the forecast, but neither of the two new networks clears the conservative 10% criterion.** Switching from 32³ to 64³ reduced the median whole-particle error bound from 20.21% to 11.54% across four assignments. The remaining error is large enough to matter for microstructure selection. Texture and access have reproducible effects under the simulation assumptions. Their near cancellation in the D48 cross comparison makes its sign unusually sensitive to discretization.

The experiment used three nine-grain networks, two textures, two wall states and two extraction histories. D48 was a known difficult development case used in the historical training of B0. Only D111 and D112 entered the prospective check. The models, inputs and exclusions were [locked](../predictions/lock.json) together. [Both forecast sets](../predictions/both_issued.json) were recorded before the first new fine solve. The four prospective texture assignments share two parent geometries. The results are descriptive. Thousands of grain voxels cannot provide a population confidence interval.

## 1. What the particle remembers

![D48F signed flux and error at 900 s](../figures/01_Flux.png)

**Figure 1.** Signed flux normal to the plane of the slot, at x = 0.015625 µm in D48F. The top row shows how opening a slot changes the difference between two extraction histories, H. The lower row shows absolute open-wall flux for the modified history. Columns show the 128³ reference, direct 64³ prediction and signed prediction minus reference. Blue and warm colors indicate opposite directions. Gray includes voids and missing support. The two rows need different scales because H is much smaller than the absolute flow. The slot is present in both wall states. Spatial averaging suppresses sharp errors following the surface and grain contacts.

Occupancy was identical within numerical precision at the 800 s join. The step into the join still differed, and every subsequent loss increment agreed. At 900 s the loss fraction was 0.28304846. Actual removal varied from 8.6293 to 8.6994 × 10⁻¹³ mol across rasterizations because active volumes differ. Every comparison used the mesh's physical volume. [Forcing](../results/forcing.csv) · [Inventory](../results/Inventory.csv)

| Parent | 800 s | 850 s | 900 s | 900/800 whole | 900/800 near |
|---|---:|---:|---:|---:|---:|
| D48, development | 0.3644 | 0.2273 | 0.1549 | 42.5% | 37.7% |
| D111 | 0.3468 | 0.2311 | 0.1628 | 46.9% | 37.6% |
| D112 | 0.3570 | 0.2400 | 0.1723 | 48.3% | 37.5% |

Entries through 900 s are mean whole-particle RMS of H over textures, in µmol m⁻² s⁻¹. Ratios use those means before division. A sizeable signed response persists after 100 s of identical forcing. The earlier 12-parent comparison gave 45.4% with its own registration. Neither statistic is a fraction of lithium inventory. Three times cannot identify a unique relaxation law. [Trajectory data](../results/Trajectory.csv) · [Ratios](../results/Persistence.csv)

## 2. Which experiments actually conserved lithium?

![Bulk inventory and contact diagnostics](../figures/02_Conservation.png)

**Figure 2.** Panel a compares storage loss with net outward current for every 499th solid node of D48F, modified history and open wall, over 895–900 s. One zmol is 10⁻²¹ mol. Panel b shows the cumulative distributions of local residuals scaled by the peak edge rate, with the bulk and artificial tile seam curves closely overlapping. Panel c injects faults in the independent 8³ graph. An artificial cycle satisfies mass balance but violates the current law by 10% of the peak edge rate. This is why inventory agreement alone is insufficient.

All **168 production trajectories** (24 physical arms × seven grid/time schedules) passed every native step check over 39,048 steps. Worst normalized local residual was 3.34 × 10⁻¹⁰, worst sheet residual 1.77 × 10⁻¹⁰ or less, and the largest relative discrepancy between imposed and integrated outward loss was 3.00 × 10⁻¹² or less. The occupancy range was 0.3528–0.7950. The 24 independently replayed 64³ deadline ledgers preserved the two distinct grain-to-sheet contact rates. Blocked slot exchange was exactly zero.

**An independent diagnostic initially looked worse.** In 12 runs at 160³, the sum of residuals over one grain, normalized by one peak face rate, exceeded 10⁻⁶ at 5 s only. The original local threshold applies to individual nodes. We retained the grain sums and reran each flagged first step with a tighter linear solver. The largest original sum was 1.27 × 10⁻⁶ of peak face rate but only 1.65 × 10⁻¹¹ of total extraction. Tenfold tightening reduced the peak ratio below 1.86 × 10⁻⁷. Maximum occupancy and flux changes were 1.26 × 10⁻¹² and 1.57 × 10⁻⁹ µmol m⁻² s⁻¹. A separate 100-fold attempt failed the true-residual stopping test during setup. Neither diagnostic altered any trajectory or acceptance rule. [First-step checks](../results/Grain_probe.csv) · [Production ledger](../results/Solves.csv)

The small controls also support keeping globally coupled interfaces. All 48 converged disjoint, overlapping and shifted partitions agreed with the independent whole graph. All 48 controls with stale exchange or rates alone failed. Zero extraction with uniform state yields exactly zero in relative coordinates. The stock zero-drive computation had a relative roundoff failure, preserved in [pilot data](../results/pilot.csv). [Slabs](../results/slab_tests.csv) · [Coupled controls](../results/cpu_controls.csv) · [Seam failures](../results/seams.csv)

## 3. Matched comparison and remaining uncertainty

![Grain labels and matched solid coverage](../figures/03_Support.png)

**Figure 3.** The 64³ center slice at x = 0.03125 µm shows grain identity, active-mask disagreement and the smaller region where child equations can be evaluated. In the full particle, 3,584 active 64³ parents lack eight active children and 3,328 inactive parents contain solid children. The mismatches are 0.281250 and 0.296875 µm³, respectively. D48 exterior areas at 64³ and 128³ differ by only 0.008 µm², yet only 57.266 µm² of approximately 86.41 µm² is on coincident oriented faces. The full 14.969 µm² of slot area aligns. Geometric contact area overlap is 33.459 µm² out of 83.111 µm² at 128³. Equal surface area alone cannot ensure equivalent local transport. [Masks](../results/partials.csv) · [Areas](../results/D48F_shifted.csv)

Adding 64³ to the exact simultaneous support changed 47.519097 to 47.442708 µm³ for the 96/128 comparison and 47.511875 to 47.441875 µm³ for 128/160. At 900 s, 1.60–2.43% of the actual inventory was outside the compared support over retained endpoints. [Excluded moles](../results/Excluded_moles.csv)

![Whole and near-slot budget](../figures/04_Error_budget.png)

**Figure 4.** The first row compares both direct errors to the maximum permissible error after all three numerical terms. The lower row decomposes the uncertainty allowance. The vertical divider separates development from the prospective networks. A negative red mark means even zero forecast error cannot meet the conservative criterion. Absolute RMS and allowances share the same units.

| Assignment | Selected reference | 32³ whole | 64³ whole | 32³ near | 64³ near | 64³ decision |
|---|---:|---:|---:|---:|---:|---|
| D48F | 128³ | 21.70% | 13.04% | 27.30% | 15.90% | Whole miss, near unresolved |
| D48R | 128³ | 21.01% | 12.99% | 22.06% | 14.14% | Both miss |
| D111F | 160³ | 19.29% | 11.57% | 17.74% | 10.70% | Both miss |
| D111R | 160³ | 18.73% | 11.17% | 17.26% | 10.09% | Both miss |
| D112F | 128³ | 22.65% | 12.46% | 26.44% | 14.64% | Whole miss, near unresolved |
| D112R | 128³ | 21.14% | 11.52% | 23.63% | 13.15% | Both miss |

Values are conservative error bounds. Use the [unrounded decision table](../results/Decisions.csv) for exact comparisons. D111's 128³ comparisons were marginal, triggering 160³ at every late clock. D111R near the slot missed by 0.000216 µmol m⁻² s⁻¹. D112F's room was −0.000715 on the selected mesh. Fixing the comparison at 160³ still gave 13.00% there. None passes both regions under that sensitivity either. There were 26 failed early reference comparisons for the y component. These remain in the denominator of attempted comparisons and were escalated under the registered rule. [Triggers](../results/Triggers.csv) · [Failed comparisons](../results/Failed_references.csv) · [Both reference grids](../results/Benchmark.csv)

The prospective median raw whole-particle RMS error was 12.25% for direct 32³, 12.34% for the reduced operator, 4.15% for direct 64³ and 100% for zero. With the conservative allowance the direct 64³ median rose to 11.54%. Scalar recalibration cannot address the missing spatial pattern of the old coarse model. Across 24 historical assignments the best per-target scaling reduced median error only from 11.749% to 11.719%, with a best case of 10.606%. This diagnostic used reference truth, never prospective labels. D48F, D51F and D56R had no positive near-slot error room in that historical selection. [Scalar control](../results/scalar_bound.csv)

## 4. What changes on native support?

![Registered means, native error and hotspot overlap](../figures/05_Native.png)

**Figure 5.** Panel a shows the uncertainty-adjusted registered decision. Panel b uses raw native vector errors on the fixed 128³ support. Panel c ranks the upper 10% of absolute open-wall flux at face-adjacent grain-boundary voxels. The 10% decision line applies only to panel a.

At fixed 128³, the prospective median native H error was 20.45% for 32³, 13.08% for 64³, 11.51% for centered slopes and 12.01% for same-grain slopes. For absolute J, direct 64³ gave 12.19% and centered slopes 11.07%. Correcting within-cell variation helped without changing the registered means. At fixed 160³ the direct 64³ native H errors were 12.00%, 12.42%, 16.75% and 16.15% in assignment order. The reference support differs between comparisons, which limits conclusions about convergence. [Component errors, bias, cosines and opposition](../results/Native.csv) · [160³ example](../results/D111F_supplement.csv)

On the broad matched 128³ boundary cohort, median decile overlap increased from 49.68% at 32³ to 66.16% at 64³ and 68.44% with centered gradients. The gradients recovered only 83.85% of reference amplitude at the true hotspots. D111 contributes 86,180 boundary voxels per texture and D112 contributes 100,867. Spatial dependence and shared geometry preclude treating those voxels as independent samples. [All three fractions](../results/Matched_hotspots.csv)

![Linear and frozen child reconstruction](../figures/06_Transfer.png)

**Figure 6.** Panels a–c compare flat, linear and frozen profiles on the identical compatible blocks. Panel d reports worst inventory and implied interface-potential defects per texture. All four prospective assignments gave slightly lower conditional H error with the frozen transfer. The remaining interface defects disqualify it as a physical replacement.

Conditional blocks covered 84.2–86.2% of fine voxels. For D111 and D112 only 8,492 and 5,562 eligible boundary voxels remained per texture. The local H median decreased from 4.28% to 4.22%, and the absolute J median from 5.77% to 5.75%. Frozen overlap was higher than linear in three of four assignments, but flat splitting beat the frozen profile in three of four. A restricted subset cannot establish broad localization. The earlier B0 cut and interior results used different denominators.

The maximum local balance defect after child evolution was below 6.55 × 10⁻¹⁴. Substituting uniform storage produced normalized residuals of 0.00354–0.01148. Current totals and opposing signs agreed, yet dimensionless through-face discrepancies reached 0.00412, implied sheet discrepancies 0.00510 and outer exchange defects 0.05121. None of the 72 profile-by-arm tests passed all physical checks. On homogeneous subfaces the transfer only rescales the tangent. In the separate D48F experiment with 553,037 complete through-faces, just 1,847 had varying mobility. There, the H face error fell from 56.64% to 48.27% with frozen transfer. This is retrospective development evidence on a small, difficult subset. [Physical checks](../results/Child_checks.csv) · [Paired errors](../results/Paired.csv) · [Profile test](../results/Profile_summary.csv) · [Local rankings](../results/Local_hotspots.csv)

## 5. What can the team decide?

![D48 sign, mechanism, response and computation time](../figures/07_Mechanism.png)

**Figure 7.** Panel a gives the D48 cross comparison under M and Rb with absolute mesh-plus-time envelopes. Panel b separates the texture and access contrasts under M. Panel c follows interaction RMS after equal inventory. Panel d compares median timing at equal nominal steps, with CUDA event durations nested in wall time.

| History | D48F blocked minus D48R open at 32³ | 64³ | 128³ | 160³ |
|---|---:|---:|---:|---:|
| M | −8.89 | +36.41 | +26.02 ± 23.19 | +9.20 ± 36.80 |
| Rb | −10.19 | +35.62 | +25.00 ± 22.90 | +7.62 ± 36.65 |

The difference is in mol m⁻³. The 64³ prediction recovers the 128³ sign, but the 160³ envelopes include zero. In D48 at 128³ under M, the F-minus-R contrast was −987.73 with the slot blocked and −713.21 with it open. Opening reduced the exterior gap by 739.23 in F and 1,013.75 in R. The resulting signed interaction was +274.52 ± 35.24. In this case the absolute difference also contracted by 274.52. The near cancellation of two larger effects explains why comparing across both texture and wall is fragile. [All contrasts](../results/Contrasts.csv)

The median 5 s trajectory cost was 4.30 s at 32³, 6.73 s at 64³, 25.01 s at 128³ and 58.65 s at 160³. Direct 64³ offers a useful screening estimate. No timing result demonstrates acceleration at a certified 10% accuracy. [Cost](../results/Cost.csv)

**Next experiment.** Preserve the signed donor totals and solve one coupled patch crossing a grain sheet and the slot, with shared face potentials and lateral sheet currents iterated to convergence. Compare to the existing whole-graph control under shifts and overlap. Separately reduce reference motion using matched interface geometry. D111R near the slot needs just over 3.3% less mesh movement if every other term stays fixed, but the whole particle needs about 57% less. For D48R the fixed floor, time motion and prediction error together already exceed the target even if mesh motion vanished. These sensitivity calculations hold all other terms fixed. [Error budget sensitivity](../results/Mesh_leverage.csv)

Require a larger locked panel of new parents, coverage of shifted boundaries, a validated wall law and paired spatial experiments before selecting a microstructure. No experimental charge trace here identifies a grain network. The separate [A.2 summary](../results/A2_key_results.csv) reports D1Slow mean charge error falling from 13.75 to 8.26 mAh with a 240 s forecast, a paired channel improvement of 5.49 mAh with 95% interval 4.49–6.51. It still overpredicted 46 of 46 records, with late taper in 43. For D1Fast the improvement interval spans zero. These are retrospective cell results. Under the separate 5.1532 Ah reference-cell limit, 10 A × 900 s supplies at most 2.50 Ah, below 3.60724 Ah required to go from 10% to 80% SOC. No particle result overrides that limit.
