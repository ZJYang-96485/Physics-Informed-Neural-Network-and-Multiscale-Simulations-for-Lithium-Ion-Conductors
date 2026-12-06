# Checkpoint 22N — Executive progress report

UIUC senior design · December 5, 2026 (America/Chicago). Completed ML refinement; physical simulation and independent external validation remain unqualified.

We estimate the sampled energy variation along specified Li-ion pathways to help prioritize later transport studies. We do not yet predict experimental ionic conductivity, practical rate capability, synthesis success or a directional NEB barrier.

- **Reproducible result:** saved 22M AIGINN host-group MAE is 0.2441 eV versus 0.5079 eV for the median, on identical records and groups.
- **Refinement:** new BVSE-assisted AIGINN 0.2469, GP 0.2492, XGBoost 0.2627 and the fixed three-model average 0.2418 eV. The average's difference from 22M AIGINN is −0.0023 eV, with paired group-bootstrap interval [−0.0089, +0.0043]; a robust improvement is not established. AIGINN versus GP is also inconclusive.
- **Useful information:** BVSE assistance reduces held-out host errors for all three main models. More training groups improve average learning curves. The frozen pretrained representation has a modest BVSE-assisted advantage over a matched frozen random representation; evidence is weaker without BVSE.
- **External audit:** GitHub has the existing 619 records. Zenodo has 621; 619 share exact endpoint structures and targets with the old archive, while two additional Mg paths remain unqualified. IDs shift across releases; 12 space-group strings also change. Neither release provides independent compatible profile-range validation.
- **Design readiness:** 1,681 profiles span 826 coordinate groups and 594 host components, all Li and one source. Only LMSO and LFPOF among the 15 shortlisted materials have exact-path inputs for new predictions. No structural-family or Li-to-Na validation is supported.

**Recommendation:** retain the GP as a practical uncertainty-bearing reference and frozen-MPT AIGINN as the neural comparator; keep the average as an exploratory ensemble. Do not promote a new universal cathode design model. Acquire independent, phase- and path-matched Li/Na cathode evidence before claiming material optimization.

![Matched held-out comparison](figures/CP22N_03_matched_model_comparison.png)

![Learning curves](figures/CP22N_02_group_learning_curves.png)

![Physics feature blocks](figures/CP22N_05_physics_ablation.png)

The separate group-conformal GP reaches 92.1% entire-group coverage at nominal 90%, with a mean interval width of 1.75 eV. This is too broad to justify fine material rankings, and it is not independent-source calibration. Three neural seeds alone cover only 23.1% of paths under a nominal 95% Gaussian-spread diagnostic.

Deliverables: [executed notebook](Checkpoint22N_Review.ipynb), [technical progress report](Senior_Design_Technical_Progress_Report.md), [seven-figure vector packet](Checkpoint22N_Presentation_Figures.pdf), [captions](Figure_Captions.md), [tests](verification_tests.json), [execution record](execution_summary.json). All earlier artifacts are preserved; no commit or push.

## References

1. Devi, Butler & Sai Gautam (2026), [transfer learning for ionic migration barriers](https://doi.org/10.1038/s41524-026-01972-8). [Author-hosted article](https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2026.pdf), [SI](https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2026-si.pdf), [code/weights](https://github.com/sai-mat-group/predicting-migration-barriers).
2. Devi et al. (2025), [literature-derived barrier dataset](https://doi.org/10.1038/s41597-025-06196-x). [GitHub](https://github.com/sai-mat-group/migration-barrier-dataset), [Zenodo](https://doi.org/10.5281/zenodo.17240095). CC BY 4.0 data.
3. Devi, Butler & Sai Gautam (2024), [bulk multi-property pretraining](https://doi.org/10.1038/s41524-024-01486-1).
4. Li et al. (2023), [dataset redundancy and acquisition](https://doi.org/10.1038/s41467-023-42992-y). Motivates separate size, diversity and distribution-shift questions; its bulk-property results are not migration-task evidence.
5. [MatFold (2025)](https://doi.org/10.1039/D4DD00250D). Motivates progressively stricter chemical holdouts; our own manifests remain the authoritative split definitions.
6. Angelopoulos & Bates, [conformal prediction tutorial](https://arxiv.org/abs/2107.07511). Group-max scores here require exchangeable groups; chemical/source shift can violate this assumption.

Primary dataset provenance and exact source-member hashes are preserved in Checkpoints 21/22L/22M and referenced by the 22N dataset/embedding hashes. No newly collected external label was added to training. See [source inventory](external_source_inventory.json), [overlap audit](external_overlap_audit.csv), and [transfer investigation](Transfer_Learning_Investigation.md).
