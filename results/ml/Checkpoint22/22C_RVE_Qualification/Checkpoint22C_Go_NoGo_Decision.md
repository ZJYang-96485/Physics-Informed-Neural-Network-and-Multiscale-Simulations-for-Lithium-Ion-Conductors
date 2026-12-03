# Checkpoint 22C — Decision and 22D handoff

**NO-GO — Representative-volume qualification not achieved**

| gate | checks | failed | passed | criterion |
|---|---|---|---|---|
| A_numerical_required_cases | 120 | 0 | True | all 120 required cases accepted; failures/missing remain visible |
| B_size_each_block_direction | 24 | 9 | False | largest two nested native sizes; each of 24 pairs<=5% |
| C_spatial_each_direction | 3 | 3 | False | (max-min)/max<=5% across 8 largest blocks in every direction |
| D_boundary_robustness | 24 | 0 | True | symmetric paired BC difference<=5% for all 24 pairs |
| E_CBD_robustness | 24 | 24 | False | symmetric paired reconstruction difference<=5% for all 24 pairs |
| F_whole_coating_physical_coverage | 1 | 1 | False | 100.296 µm imaged thickness<160 µm nominal coating; no automatic full-coating qualification |

## Answers to the ten scientific questions

1. **Does larger sampling reduce 22B variation?** The matched 22C 96→largest comparisons in historical_and_matched_size_context.csv quantify this. 22B used three different 72³ locations; its ranges are context, not a matched control. Any reduction is insufficient unless each location criterion passes.

2. **Does transport converge with ROI size?** 15/24 largest-pair block-direction checks pass 5%. Both size trends remain visible; an average alone is not used.

3. **Are all eight blocks consistent?** 0/3 directional spatial gates pass. Range, CV, min/max and accepted counts are reported for each direction.

4. **Do artificial boundary conditions matter?** 24/24 insulating/periodic pairs meet the 5% symmetric-difference rule. The normal reservoirs remain unchanged; this is not full-periodic homogenization.

5. **Does reconstruction remain significant?** 24/24 paired reconstruction checks fail 5%. Keep separate omega-conditioned results; phase-fraction differences preclude attributing all changes to placement alone.

6. **Does one-voxel sensitivity remain significant?** Segmentation gate: permitted_primary_passed_and_budget_remaining. Attempted 12/12 cases. Occlusion changes range from -38.7% to -33.7%; dilation changes range from 39.9% to 48.0%. These are deterministic stress changes, not calibrated uncertainty intervals.

7. **Does the image represent coating thickness?** No. 100.296 µm through-thickness extent is below 160 µm nominal coating thickness and lacks demonstrated full-coating spatial/physical coverage.

8. **Can a pore-transport value be promoted?** NO-GO — Representative-volume qualification not achieved The decision concerns the normalized imaged-domain model only, not a whole-electrode coefficient or measured conductivity.

9. **What is needed for whole-electrode transport?** Broader verified through-thickness and independent-specimen coverage, controlled CBD/segmentation/saturation, matching electrolyte D0/kappa0 and a validated boundary/electrochemical transport comparison.

10. **What role in future ML?** Retain spatial/reconstruction evidence without adding eight independent labels or joining unrelated materials. Proceed with independent atomic XGBoost/AIGINN generalization improvements in 22D after review.

## Next experiment or calculation

Use the identified spatial and reconstruction variation to design a source-verified **through-thickness/independent-specimen** tomography and transport validation, rather than promote an octant average. If another calculation is warranted, compare a resource-qualified coupled larger-domain response with the octant distributions, using separately validated memory-efficient methods only when necessary. Do not claim that eight independently reservoir-driven cubes already supply that coupled solution.

Independent constraints on CBD distribution/permeability and wetting/saturation would reduce physical ambiguity. A matched electrolyte-property and impedance/diffusion measurement is required before absolute electrode transport claims. These proposed acquisitions/calculations were not executed in 22C.

## 22D should proceed independently

Next reviewed modeling work should focus on controlled improvements to the existing atomic XGBoost and AIGINN/IonPath pipelines and held-out chemistry/source generalization. Keep migration-range prediction separate from charge mobility, and keep this single-specimen pore study separate from unmatched atomic rows. The RVE outcome does not veto atomic-model progress.

## Execution and stop boundary

Attempted 132/132 registered cases; accepted 132; rejected 0; not attempted 0. Charged worker wall time 1022.3/1,800 s. Largest ROI 126³. Solver, source hashes, resource observations, all acceptance statuses, descriptive summaries, six attributed UIUC figures and an executed review notebook are preserved. Exact elapsed project time, test results and preservation counts are in `execution_summary.json`.

No model training, new neural architecture, BVSE pretraining, DFT/NEB, real-material KMC, MD, PFM solver, full EBSD download, seven-condition expansion, new artificial microstructure population, absolute diffusivity/conductivity assignment, commit or push occurred. All previous CP17–22B files remain unchanged. **Stop for review before 22D.**
