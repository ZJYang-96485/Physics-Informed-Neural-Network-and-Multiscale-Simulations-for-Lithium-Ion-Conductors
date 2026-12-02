# Checkpoint 21 executive report

The strongest result is a verified and reusable multi-fidelity foundation: 1,681 unchanged PBE path targets, all 1,681 corresponding BVSE preconditioners, and 14,525 additional known-parent BVSE source inputs with coordinate-based cell verification. The source count remains 867 material IDs and 826 coordinate blocking groups; the paper's 876-structure count is unresolved.

Physical features improve fixed XGBoost on LiTraj from 0.331 to 0.279 eV MAE. Paired BVSE improves parameter-matched XGBoost to 0.256 eV and RF from 0.249 to 0.231 eV. Inner-selected family results are reported separately: the endpoint GP achieves 0.241 eV and BVSE-assisted RF 0.238 eV. These close comparator results prevent a claim that one family is decisively best.

The 61-path cathode population still lacks robust cross-paper generalization. Small BVSE-readout transfer and last-layer fine-tuning pilots have negative R² and do not justify full-scale backbone training. Both XGBoost and IonPath-ALIGNN remain independently executable exploratory families; no conductivity, synthesis-qualified cathode ranking or new simulation result is claimed.

The integrated notebook, UIUC PNG/SVG figures, versioned protocols, OOF predictions, interfaces, negative results and integrity corrections are reviewable in this directory. No earlier checkpoint was overwritten, and no commit/push was made. This is an early controlled execution with actual elapsed timing, not a claim that the requested 35–45 productive hours or December 3–10 research period have elapsed.

## Answers to the requested research questions


### 1. Does literature-derived Voronoi edge engineering improve endpoint prediction?

On LiTraj, fixed core 12 XGBoost gives 0.331 eV MAE (group-balanced 0.320 eV); adding Voronoi features gives 0.298 eV MAE (group-balanced 0.293 eV), and combined physics gives 0.278 eV MAE (group-balanced 0.273 eV). Cathode cross-paper results remain weak; this is not universal improvement.

### 2. Does XGBRF outperform ordinary XGBoost or RF?

Task B: XGBRF 0.286 eV MAE (group-balanced 0.281 eV); XGBoost 0.285 eV MAE (group-balanced 0.275 eV); RF 0.261 eV MAE (group-balanced 0.264 eV). Task C: XGBRF 0.268 eV MAE (group-balanced 0.262 eV); RF 0.238 eV MAE (group-balanced 0.241 eV). XGBRF is not consistently superior and is a parallel-tree model rather than ordinary boosting.

### 3. Which local descriptors are stable across structures?

The top-frequency table below records actual fold/seed stability; median ranking correlations are {'fold_and_seed': 0.8953846153846153, 'seed': 0.954172366621067}. Frequently important quantities include edge geometry and local point-volume/chemistry proxies, but correlated features can exchange rank. No descriptor is established as a causal mechanism.

### 4. Does BVSE correction outperform raw BVSE?

Yes on this cohort: raw paired BVSE 0.604 eV MAE (group-balanced 0.635 eV); inner-selected RF correction 0.238 eV MAE (group-balanced 0.241 eV). Original 122 k labels are not substituted for the verified preconditioners.

### 5. Does XGBoost learn useful DFT corrections on unseen structures?

The fixed, parameter-matched endpoint model is 0.278 eV MAE (group-balanced 0.273 eV) versus 0.256 eV MAE (group-balanced 0.253 eV) with BVSE. This supports useful corrections within the PBE source domain. The endpoint GP remains a strong comparator; extrapolation to experimental cathode performance is untested.

### 6. Can group weighting improve performance robustly?

The prespecified unweighted, equal-group and tempered sensitivities differ by task and by pooled versus group-balanced error; see the full weighting table. There is no universally best weighting policy. Actual weights are recomputed and verified for every training partition, including alternative cathode grouping rules.

### 7. Why are high-barrier predictions difficult?

High-energy environments are less densely represented and may differ structurally from held-out training neighbors. Endpoint proxies omit relaxed saddle chemistry and collective mechanisms; source-protocol variation also matters for A. High-barrier strata and group errors are retained rather than removed; these are plausible contributors rather than proven causes for every residual.

### 8. Does a trainable neural readout outperform frozen Ridge?

Task B: Regularized_MLP 0.488 eV MAE (group-balanced 0.474 eV) versus Frozen_Ridge 0.514 eV MAE (group-balanced 0.501 eV). Task C: Regularized_MLP 0.284 eV MAE (group-balanced 0.282 eV) versus Frozen_Ridge 0.305 eV MAE (group-balanced 0.300 eV). The complete head comparison is retained, including negative results; the exported architecture was fixed before these outer scores. A later diagnostic zeroing graph PCs changes gated B MAE 0.319→0.329 eV and C 0.256→0.262 eV; the reused outer tests make this exploratory rather than independent confirmation.

### 9. Does midpoint representation improve prediction?

Task B: Midpoint_Ridge 0.511 eV MAE (group-balanced 0.495 eV) versus Frozen_Ridge 0.514 eV MAE (group-balanced 0.501 eV). Task C: Midpoint_Ridge 0.304 eV MAE (group-balanced 0.299 eV) versus Frozen_Ridge 0.305 eV MAE (group-balanced 0.300 eV). This is geometric midpoint pooling, not a target transition-state feature.

### 10. Does mobile-ion-conditioned pooling add information?

Task B: Virtual_Attention 0.321 eV MAE (group-balanced 0.310 eV) versus Frozen_Ridge 0.514 eV MAE (group-balanced 0.501 eV). Task C: Virtual_Attention 0.256 eV MAE (group-balanced 0.257 eV) versus Frozen_Ridge 0.305 eV MAE (group-balanced 0.300 eV). The attention branch also adds explicit edge length and distance RBFs, so this ablation does not isolate attention as the sole causal change.

### 11. Does BVSE pretraining improve DFT fine-tuning?

The actual 1024-record frozen-readout transfer pilot gives nearly identical pooled MAE for bulk→DFT and bulk→BVSE-readout→DFT (about 0.614 eV) and negative R² on 56 paths in 24 test groups. It does not establish successful migration-specific backbone transfer. The smaller 95-record pilot and the reused-test coverage sensitivity remain separately documented; full 122 k backbone pretraining is not executed.

### 12. Does partial fine-tuning outperform a frozen representation?

The 24-step last-ALIGNN-layer sensitivity changes actual backbone tensors with frozen BN statistics. Its pooled MAE changes 0.761→0.745 eV, but group-balanced error is essentially unchanged and R² remains strongly negative. This is a feasibility result on a parent-edge view, not a validated gain or a reason to unfreeze the whole model.

### 13. Does the neural model generalize to unseen structures?

For the main endpoint cohort, frozen Ridge gives 0.514 eV MAE (group-balanced 0.501 eV) and gated fusion gives 0.319 eV MAE (group-balanced 0.305 eV) under 826-group blocking. This quantifies observed source-domain generalization; it must be compared to the 0.498 eV median and stronger GP/RF controls. Cathode and small-transfer generalization remain limited.

### 14. Do graph embeddings improve XGBoost?

Task B physical-only 0.278 eV MAE (group-balanced 0.273 eV); embedding-only 0.495 eV MAE (group-balanced 0.483 eV); physical+embedding 0.280 eV MAE (group-balanced 0.273 eV). Task C physical+BVSE 0.256 eV MAE (group-balanced 0.253 eV); full fusion 0.254 eV MAE (group-balanced 0.248 eV). These matched views use training-only PCA; outer minima are descriptive, not promotion selection.

### 15. Can XGBoost diagnostics guide neural modifications?

They motivate local coordination, edge and midpoint representations because these are information missing from bulk global pooling. Those hypotheses were frozen before the new neural outcomes. No network was trained to imitate uncrossfitted XGBoost errors; the present results test useful adaptations rather than prove a new mechanism.

### 16. Are their errors complementary?

Signed and absolute residual correlations, neural-smaller-error fractions, and inner ensemble weights are retained per task. Complementarity depends on population; the table below reports the observations. Disagreement is not itself calibrated uncertainty. On B, the GP mean±1.96 SD contains 92.15% of held-out paths, with mean full width 1.212 eV, so it is not a guaranteed 95% interval.

### 17. Does a cooperative ensemble improve held-out performance?

Task A physics 0.289 eV MAE (group-balanced 0.248 eV) versus ensemble 0.286 eV MAE (group-balanced 0.254 eV); B physics 0.278 eV MAE (group-balanced 0.273 eV) versus ensemble 0.278 eV MAE (group-balanced 0.273 eV); C physics+BVSE 0.256 eV MAE (group-balanced 0.253 eV) versus ensemble 0.255 eV MAE (group-balanced 0.254 eV). All weights come from inner grouped OOF predictions and may be zero.

### 18. Can disagreement and BVSE/DFT discrepancy prioritize simulations?

An executed ranking separates missing prospective geometric orbits from existing-DFT revalidation. It records phase evidence, explicit periodic edges, host geometry, diversity and missing input gates. Existing DFT discrepancies are used only for retrospective quality rechecks; no invented barrier or synthesis claim enters the prospective list.

### 19. Which task currently has the strongest evidence?

The 1681-path LiTraj PBE endpoint and verified BVSE-assisted range tasks have the largest controlled population and strict structure blocking. C clearly improves over raw BVSE and parameter-matched direct trees, but it is close to the strong B Gaussian Process comparator. Neither establishes cathode conductivity or experimental material optimization.

### 20. Which additional structures/calculations would help most?

Prioritize independent, phase-verified Li/Na cathode frameworks with consistent defect/SOC definitions and verified stable endpoints, followed by converged directional NEB paths and missing network orbits. The 14525 coordinate-verified known-parent BVSE inputs offer a next representation-training pool; they still require fold purges and do not replace missing DFT diversity. Synthesis/stability and magnetic/convergence evidence are separate acquisition needs.

### 21. Which parts are new contributions versus adaptations?

RF/XGBoost/kernel models, ALIGNN pretraining, Voronoi ideas, local persistence and low-fidelity correction are established methods. Project-specific implementation contributions are certified periodic geometry, explicit label/path correspondence, leakage-separated task contracts, source-preserving supercell audits, and a tested nonchemical midpoint query with cooperative grouped validation. Scientific novelty and superior design performance have not been established.

## Descriptor ranking stability

| feature_name | top5_frequency | available_fits | total_fits |
|---|---|---|---|
| voro_min3_A3 | 1.0000 | 15 | 15 |
| voro_mid_to_endpoint_mean | 1.0000 | 15 | 15 |
| robust_hop_length_A | 0.9333 | 15 | 15 |
| e21_midpoint_covalent_radius_A_solid_angle_std | 0.8000 | 15 | 15 |
| edge_length_A | 0.6000 | 15 | 15 |

## Observed error complementarity

| task | validation | n | signed_error_correlation | absolute_error_correlation | neural_smaller_error_fraction | disagreement_calibrated |
|---|---|---|---|---|---|---|
| A | A_historical_LOGO | 61 | 0.9331 | 0.8578 | 0.4590 | False |
| B | structure_equivalence_5fold | 1681 | 0.6155 | 0.5949 | 0.2879 | False |
| C | structure_equivalence_5fold | 1681 | 0.7779 | 0.6998 | 0.3980 | False |

See[model comparisons](Checkpoint21_Model_Comparison.md),[data readiness](Checkpoint21_Data_Readiness_Report.md),[limitations](Checkpoint21_Scientific_Limitations.md), and[go/no-go decisions](Checkpoint21_Go_NoGo_Decision.md)for the practical boundaries.
