# Which rankings survive perturbation?

**CONDITIONAL for the design space.** V9430 is the strongest directional candidate. U12 and V9548 merit consideration where uniformity matters. No single candidate has a numerically resolved speed advantage over the runner-up across the uncertainty study.

## Perturb one feature at a time

The [historical shortlist screen](../data/Candidate_Robustness_Table.csv) contains 20 cases including the baseline for each of U34, U12, U13, U32 and U10. Of 100 checks, 97 passed both steady gates. The rejected 12° rotations were U34, U12 and U32. The separate exchange screen passed 97. Its three failures were U13 under fast exchange, increased size and full slit exposure. The [expanded table](../data/Expanded_Robustness.csv) contains the corresponding seven finalists, with repeated historical rows. Four of 140 steady tests fail at 12°, including V9618. All 140 pass the uptake screen. These tables overlap and must not be summed as independent trials.

Every variation is hypothetical. For U12, removing tangential conduction reduces the 32³ two-cap conductance from 0.5549 to 0.5443. A fourfold sheet coefficient raises it to 0.5828. U34 ranges from 0.5480 to 0.5994 under the same intervention. Normal resistance is a different mechanism. See [the matched pair study](U34_U12_Matched_Design_Study.md) for the independently bracketed reversal.

With fixed U12 geometry, increasing the surface Biot number from 0.25 to 4 reduces the screened 16³ uptake time from 1.007 to 0.128 but increases the peak spatial spread from 0.047 to 0.171. The steady two-cap G is unchanged. A 2 to 6 μm size change rescales β and τ inversely and Bi directly. The time product t*₈₀ L² increases from 2.19 to 8.36 μm² even though normalized uptake time decreases. Holding D₀ fixed would preserve that ordering. No absolute chemical D₀ is assigned.

A simulated slit removes solid, changing the active fraction from 0.797 to 0.727. At fixed slit geometry, making the new faces fully accessible instead of sealed reduces U12 uptake time from 0.2875 to 0.2173. Both versions have G = 0.3315. A void, slit or connected exposure is a geometry intervention. None is a crack-growth simulation.

## Matched combinations

A scrambled five-dimensional Sobol design, seed 3233, defines 64 joint combinations. The anisotropy ratio spans 2–24 logarithmically, β spans 0–0.24 linearly, τ spans 0.0003–0.012 logarithmically, Bi spans 0.4–2.5 logarithmically and the applied rotation magnitude spans 0–3° linearly. Grain rotation axes are seeded. The five 4 μm designs share each parameter combination. All 320 pass the scalar and regional field comparisons at 16³ to 32³. Use these as conditional sensitivities. The input distribution has no measured probability interpretation.

| Design | Median G | 5th–95th percentiles | Highest G | Shortest uptake | Lowest peak spread | Greatest inventory at t* = 0.25 |
|---|---:|---:|---:|---:|---:|---:|
| U12 | 0.5215 | 0.4525–0.6180 | 0 | 0 | 34 | 48 |
| U32 | 0.5166 | 0.4515–0.6114 | 0 | 34 | 0 | 8 |
| U34 | 0.5514 | 0.5039–0.6049 | 0 | 0 | 0 | 0 |
| V9430 | 0.5894 | 0.5511–0.6377 | 63 | 9 | 0 | 0 |
| V9548 | 0.5657 | 0.5144–0.6326 | 1 | 21 | 30 | 8 |

G uses the [32³ results](../data/Joint_Matched.csv). Uptake metrics use the [new 24³ results](../data/Joint_Time_Audit.csv), Δt* = 0.005. Inventory includes the active volume fraction. The original [design table](../data/Design_Decisions.csv) retains the 16³ ranking counts and the 24³ nominal checks for traceability. U34 exceeds U12 for through-flow in 52 of 64 paired combinations.

## How much of a lead is resolved?

For 39 combinations the V9430 lead exceeded its own 16³ to 32³ change plus the largest competing change. The [other 25 pairs](../data/Margin_Check.csv) all compare V9430 with V9548. All 50 extra 64³ solutions pass scalar and field tests, preserving each pair's order. Thirteen margins exceed the new summed changes. Twelve are still smaller. In sample 15 the V9548 advantage is 0.00312 versus a combined change of 0.00795. This sample has β = 0.00247 and a contrast of 2.66. These are numerical warning thresholds, without a formal discretization error bound.

All 320 transient repeats pass the 5% time and 10% spread checks against 16³ at Δt* = 0.01. Two peak-spread rankings switched. The leading uptake and inventory designs stayed the same in every combination. The median scaled time gap is just 0.00081. **Zero of 64 leading time gaps and only one of 64 leading spread gaps** exceed the summed absolute movements of the respective two leaders. Shared errors can cancel, making this conservative. The [paired margins](../data/Time_Margins.csv) disclose the values. At the nominal setting, mesh and time effects were further separated for all seven designs in [the 32³ audit](../data/Uptake_Audit.csv).

[Joint parameters](../data/Joint_Plan.csv) · [Close-call plan](../data/Margin_Plan.csv) · [All temporal refinements](../data/Uptake_Refinement.csv) · [Engineering thresholds](../data/Engineering_Requirements.csv)
