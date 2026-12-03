# Checkpoint 22I — Four source-only paths screened with parent-held-out models

**CONDITIONAL — all four paths can be represented and numerically screened; none is qualified as a physical activation barrier or mobility prediction.** The original fold-2 XGBoost and AIGINN models were reused without training. All 27 required physical inputs are complete, and all registered nearest-neighbor domain comparisons fall inside their training-only q95 envelopes. The endpoints remain unrelaxed MP-derived vacancy proposals, which is a material provenance difference from the source DFT-workflow endpoints.

| candidate_id   | family   |   mean_prediction_eV |   seed_SD_eV |   minimum_eV |   maximum_eV |
|:---------------|:---------|---------------------:|-------------:|-------------:|-------------:|
| CP22I_P08      | AIGINN   |               0.5345 |       0.0164 |       0.5233 |       0.5533 |
| CP22I_P08      | XGBoost  |               0.5195 |       0.0141 |       0.5064 |       0.5344 |
| CP22I_P16      | AIGINN   |               0.9794 |       0.0364 |       0.9469 |       1.0188 |
| CP22I_P16      | XGBoost  |               1.2148 |       0.0631 |       1.1588 |       1.2831 |
| CP22I_P18      | AIGINN   |               0.9729 |       0.0367 |       0.9409 |       1.0130 |
| CP22I_P18      | XGBoost  |               1.2092 |       0.0561 |       1.1678 |       1.2731 |
| CP22I_P25      | AIGINN   |               0.9328 |       0.0347 |       0.9094 |       0.9727 |
| CP22I_P25      | XGBoost  |               1.1639 |       0.0798 |       1.0832 |       1.2428 |

The short 0→8 path has the lowest predicted range in both models. The three longer paths show about 0.23–0.24 eV cross-model disagreement. Three seeds do not provide calibrated uncertainty. On the two existing parent-held-out paths, XGBoost's mean predictions err by about 0.019 and 0.242 eV, and AIGINN's by 0.032 and 0.138 eV. That uneven candidate-specific record limits confidence in precise ordering; two paths from one parent cannot establish broad generalization.

The 0→18 mapping was explicitly clarified by the user: parent edge 0→4 with image (1,0,0) maps to supercell edge 0→18 with image (0,0,0), length 4.463038 Å. An additional supercell translation would give 13.147476 Å and is excluded. Both conventions and the clarification are preserved in the [crosswalk](periodic_edge_crosswalk.csv) and [resolution](path_image_resolution.json).

Prediction order is **0→8, 0→25, 0→18, 0→16**, with the two 4.463 Å paths effectively near-tied. DFT information value differs: the frozen exact-reference policy places 0→18/0→16 first as a shared topology tier, then 0→25, then 0→8. Under ideal archived-orbit expansion, 0→25 instead ranks first because it closes the third geometric winding direction. This assumption-sensitive queue is not an accepted kinetic network.

Read the [executed review notebook](Checkpoint22I_Review.ipynb), [domain audit](Checkpoint22I_Model_Domain_Applicability.md), [acquisition assessment](Checkpoint22I_DFT_Acquisition_Priorities.md), [verification](verification_tests.json) and [execution record](execution_summary.json). CP17–22H and HEAD are preserved; no fit, download, installation, physical simulation, commit or push occurs. QE/WSL qualification and separate authorization still precede any physical benchmark. Stop for review.
