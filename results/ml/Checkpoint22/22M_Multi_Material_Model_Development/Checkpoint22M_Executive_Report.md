# Checkpoint 22M — model development and scientific figures

**New models successfully learn the existing same-source migration-profile target. Strict directional cathode-barrier training and independent external validation remain NO-GO.**

The completed, independently versioned study includes 576 recorded successful fit calls, 18 nested outer task jobs, three deployment task jobs, training-group learning curves, a reproduced historical fixed-GP recipe on new splits, persisted optimized GP posteriors, three neural seeds, and 136 successful candidate outputs. A 24-fit failed pilot is recorded separately and is not part of the final result population. Neural backbone weights remain frozen. No physical simulation or historical modification occurs.

| scheme         | task         | model               |   paths |   groups |   group_macro_MAE_eV |   MAE_eV |   RMSE_eV |      R2 |
|:---------------|:-------------|:--------------------|--------:|---------:|---------------------:|---------:|----------:|--------:|
| framework      | P_BVSE_aux   | AIGINN              |    1681 |      826 |               0.2276 |   0.2313 |    0.3649 |  0.7865 |
| framework      | P_BVSE_aux   | GP                  |    1681 |      826 |               0.2304 |   0.2223 |    0.3528 |  0.8004 |
| framework      | P_BVSE_aux   | Historical_fixed_GP |    1681 |      826 |               0.2321 |   0.2245 |    0.3546 |  0.7984 |
| framework      | P_BVSE_aux   | Median              |    1681 |      826 |               0.4861 |   0.4982 |    0.8353 | -0.1185 |
| framework      | P_BVSE_aux   | Ridge               |    1681 |      826 |               0.251  |   0.2502 |    0.3797 |  0.7689 |
| framework      | P_BVSE_aux   | XGBoost             |    1681 |      826 |               0.2414 |   0.244  |    0.3744 |  0.7753 |
| framework      | P_delta      | AIGINN              |    1681 |      826 |               0.2487 |   0.2464 |    0.3794 |  0.7692 |
| framework      | P_delta      | GP                  |    1681 |      826 |               0.2356 |   0.2272 |    0.362  |  0.79   |
| framework      | P_delta      | Median              |    1681 |      826 |               0.4861 |   0.4982 |    0.8353 | -0.1185 |
| framework      | P_delta      | Ridge               |    1681 |      826 |               0.2504 |   0.2495 |    0.3799 |  0.7686 |
| framework      | P_delta      | XGBoost             |    1681 |      826 |               0.2601 |   0.2538 |    0.4154 |  0.7233 |
| framework      | P_structural | AIGINN              |    1681 |      826 |               0.2505 |   0.2573 |    0.4099 |  0.7306 |
| framework      | P_structural | GP                  |    1681 |      826 |               0.2464 |   0.2404 |    0.3831 |  0.7647 |
| framework      | P_structural | Historical_fixed_GP |    1681 |      826 |               0.2476 |   0.2406 |    0.3829 |  0.765  |
| framework      | P_structural | Median              |    1681 |      826 |               0.4861 |   0.4982 |    0.8353 | -0.1185 |
| framework      | P_structural | Ridge               |    1681 |      826 |               0.2828 |   0.2858 |    0.4344 |  0.6975 |
| framework      | P_structural | XGBoost             |    1681 |      826 |               0.2637 |   0.2644 |    0.3986 |  0.7453 |
| host_chemistry | P_BVSE_aux   | AIGINN              |    1681 |      594 |               0.2441 |   0.2376 |    0.3794 |  0.7692 |
| host_chemistry | P_BVSE_aux   | GP                  |    1681 |      594 |               0.2507 |   0.2345 |    0.3802 |  0.7682 |
| host_chemistry | P_BVSE_aux   | Historical_fixed_GP |    1681 |      594 |               0.2539 |   0.2378 |    0.3838 |  0.7638 |
| host_chemistry | P_BVSE_aux   | Median              |    1681 |      594 |               0.5079 |   0.5001 |    0.8361 | -0.1207 |
| host_chemistry | P_BVSE_aux   | Ridge               |    1681 |      594 |               0.2635 |   0.2552 |    0.3894 |  0.7568 |
| host_chemistry | P_BVSE_aux   | XGBoost             |    1681 |      594 |               0.2645 |   0.2523 |    0.3976 |  0.7466 |
| host_chemistry | P_delta      | AIGINN              |    1681 |      594 |               0.2543 |   0.2486 |    0.4012 |  0.742  |
| host_chemistry | P_delta      | GP                  |    1681 |      594 |               0.2558 |   0.2415 |    0.3918 |  0.7539 |
| host_chemistry | P_delta      | Median              |    1681 |      594 |               0.5079 |   0.5001 |    0.8361 | -0.1207 |
| host_chemistry | P_delta      | Ridge               |    1681 |      594 |               0.2647 |   0.256  |    0.3909 |  0.7551 |
| host_chemistry | P_delta      | XGBoost             |    1681 |      594 |               0.2668 |   0.2557 |    0.4235 |  0.7125 |
| host_chemistry | P_structural | AIGINN              |    1681 |      594 |               0.2691 |   0.2633 |    0.4145 |  0.7246 |
| host_chemistry | P_structural | GP                  |    1681 |      594 |               0.2677 |   0.2484 |    0.3969 |  0.7475 |
| host_chemistry | P_structural | Historical_fixed_GP |    1681 |      594 |               0.2677 |   0.2488 |    0.399  |  0.7447 |
| host_chemistry | P_structural | Median              |    1681 |      594 |               0.5079 |   0.5001 |    0.8361 | -0.1207 |
| host_chemistry | P_structural | Ridge               |    1681 |      594 |               0.2972 |   0.2918 |    0.4454 |  0.6819 |
| host_chemistry | P_structural | XGBoost             |    1681 |      594 |               0.287  |   0.2733 |    0.4276 |  0.7069 |

These are new comparisons on identical 1,681-record populations, not a leaderboard combining CP19, CP21 and CP22D results. Auxiliary-BVSE AIGINN has the smallest point estimate among the three current main models; paired uncertainty does **not** establish it as better than GP. Adding original BVSE improves all three models within both split schemes. External-source and Na claims remain unsupported.

| Required question                    | Evidence-based answer                                                                                                                                                                                                                                                            |
|:-------------------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1. Interchangeable data              | Only exactly typed, source-consistent records support a shared supervised target. The 1,681 original PBE profile ranges form a separate benchmark; they do not qualify as strict directional barriers.                                                                           |
| 2. Separate sources                  | Reported Em, external unresolved DFT, BVSE, BVEL, MD, experimental diffusion/conductivity, electrochemical performance and previous ML outputs stay separate. No numerical bias offset or target imputation is applied.                                                          |
| 3. Qualified DFT population          | Strict directional Dataset A: zero qualified records, NO-GO. Separate Dataset P: 1,681 source-verified profile ranges, 826 coordinate groups, 594 conservative host components, one Li-only source; all retained without outlier removal.                                        |
| 4. BVSE usefulness                   | Observed original paired BVSE improves all three model classes under both split schemes; same-source paired bootstrap intervals exclude zero. Direct auxiliary inputs outperform the tested delta/two-stage alternatives. This is not proof of external multi-fidelity transfer. |
| 5. Literature compatibility          | Zero exact independent path matches are admitted to primary training or quantitative external testing. New LNMO mechanism-specific cNEB values are useful context but incompatible with the current target/protocol.                                                             |
| 6. XGBoost                           | New nested-group XGBoost improves over same-population fold-median and mean baselines. This does not overturn historical non-promotion findings on different cathode populations.                                                                                                |
| 7. GP                                | A new optimized exact GP is trained, with all fitted posterior matrices retained. Reloaded predictive means and SD reproduce in-memory inference. Nominal 95% coverage is imperfect and intervals remain broad.                                                                  |
| 8. AIGINN                            | A frozen-ALIGNN representation plus newly trained physical readout improves strongly over the fixed graph-only ablation. Auxiliary-BVSE three-seed mean gives group MAE 0.228 eV (framework) and 0.244 eV (host). Its difference from GP is unresolved by paired bootstrap.      |
| 9. Multi-fidelity                    | Adding observed paired BVSE is supported within this source. Paired delta correction is not consistently better, and the cross-fitted two-stage tree is worse than the direct structural tree. No favorable result is manufactured.                                              |
| 10. Framework transfer               | Three-fold nested validation covers all 826 coordinate groups. Related source paths/endpoints stay grouped. This is readout-level within-source framework testing.                                                                                                               |
| 11. Material/family transfer         | A stricter union of normalized non-Li composition and coordinate groups tests 594 held-out host components. Verified nominal-family holdout remains NO-GO because topology annotations and independent family/material coverage are incomplete.                                  |
| 12. Li/Na transfer                   | NO-GO. The qualified profile task has zero Na labels. Heterogeneous historical Li/Na Em cannot be silently pooled to manufacture cross-ion training.                                                                                                                             |
| 13. Independent literature           | No valid external energy-error calculation exists yet. The locked 28-row literature context is reserved before training but contains no exact path labels. Newly read mechanism/microstructure aggregates are explicitly post-lock context, never external test labels.          |
| 14. Candidate reliability            | 136 successful new-model outputs on 11 existing paths/proposals: LMSO, Li2FePO4F and the LiNiPO4 control. Seven source paths are all-data training-overlap inference; four LMSO proposals are limited known-parent geometry. None is a validated synthesis-ready optimum.        |
| 15. Applicability                    | Training-scalar envelope checks distinguish support from extrapolation. Known source queries are IN_DOMAIN with training overlap; unrelaxed LMSO proposals are LIMITED_DOMAIN. Missing qualified inputs remain UNSUPPORTED. Zero external calibration is claimed.                |
| 16. Required physical data           | Exact directional minima/TS/path, charge/spin/U and vacancy states; carrier/defect populations; independent Na/source families; directional rate networks; specimen-linked particle and interface parameters.                                                                    |
| 17. Literature figure basis          | Seven battery primary papers receive deeper full-text or indexed-Methods/caption review, including four downloaded private reading copies and four visually inspected pages. All 66 prior references are triaged; it is not claimed that all 66 full articles or SI were read.   |
| 18. Best scientific figures          | The paired-fidelity, nested model comparison, host-transfer, GP uncertainty, strategy comparison, LMSO geometry and multiscale requirements panels form a seven-figure storyboard.                                                                                               |
| 19. Presentation assets              | Fifteen original major figures are exported as 300-DPI PNG and vector PDF/SVG, with captions, interpretations, source hashes and model versions. Final raster/vector QA is separately recorded.                                                                                  |
| 20. Unsupported visuals              | No new MD/MSD trajectory, strain-response sweep, experimental conductivity parity, verified family/Na/publication leaderboard, real crack evolution, matched 3D specimen or external-accuracy plot can be generated from current evidence.                                       |
| 21. Atomic to microstructure         | Rates require directional free energies/prefactors and connectivity; particle models need oriented mobility, free energy, interfaces and reactions. Apparent diffusion can change when cracking changes exposed area; it is not an intrinsic barrier measurement.                |
| 22. Physical investigation priority  | Retain LMSO as the geometry pilot, and prioritize matched LFP/LMP directional references for chemistry controls. LNMO offers explicit gate/defect mechanisms; NMC811 remains the strongest imaging/microstructure anchor. Recover exact inputs before launching calculations.    |
| 23. Integrated optimization priority | Resolve the target/protocol and independent-source gap, then obtain a specimen-linked atomic/particle/electrode dataset. More paths from the same source or a more complex head alone will not validate effective cathode transport.                                             |

Start with [the executed review](Checkpoint22M_Review.ipynb), [compatibility](Data_Interchangeability.md), [model comparison](Model_Comparison.md), [model cards](model_cards/), [candidate table](candidate_predictions_per_seed.csv) and [presentation storyboard](figures/08_Presentation_Selection/README.md). The [README](README.md) gives resumption and verification commands. **Stop for review before further development or physical work.**
