# Checkpoint 22N — Executive progress report

UIUC senior design · December 5, 2026 (America/Chicago). Completed ML refinement; physical simulation and independent external validation remain unqualified.

We estimate the sampled energy variation along specified Li-ion pathways to help prioritize later transport studies. We do not yet predict experimental ionic conductivity, practical rate capability, synthesis success or a directional NEB barrier.

- **Reproducible result:** saved 22M AIGINN host-group MAE is 0.2441 eV versus 0.5079 eV for the median, on identical records and groups.
- **Refinement:** new BVSE-assisted AIGINN 0.2469, GP 0.2492, XGBoost 0.2627 and the fixed three-model average 0.2418 eV. The average's difference from 22M AIGINN is −0.0023 eV, with paired group-bootstrap interval [−0.0089, +0.0043]; a robust improvement is not established. AIGINN versus GP is also inconclusive.
- **Useful information:** BVSE assistance reduces held-out host errors for all three main models. More training groups improve average learning curves. The frozen pretrained representation has a modest BVSE-assisted advantage over a matched frozen random representation; evidence is weaker without BVSE.
- **External audit:** GitHub has the existing 619 records. Zenodo has 621; 619 share exact endpoint structures and targets with the old archive, while two additional Mg paths remain unqualified. IDs shift across releases; 12 space-group strings also change. Neither release provides independent compatible profile-range validation.
- **Design readiness:** 1,681 profiles span 826 coordinate groups and 594 host components, all Li and one source. Only LMSO and LFPOF among the 15 shortlisted materials have exact-path inputs for new predictions. No structural-family or Li-to-Na validation is supported.

**Recommendation:** retain the GP as a practical uncertainty-bearing reference and frozen-MPT AIGINN as the neural comparator; keep the average as an exploratory ensemble. Do not promote a new universal cathode design model. Acquire independent, phase- and path-matched Li/Na cathode evidence before claiming material optimization.
