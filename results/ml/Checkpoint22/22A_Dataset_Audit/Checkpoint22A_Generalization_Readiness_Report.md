# Checkpoint 22A — Quality and generalization readiness

## Effective sample size and physical coverage

The larger DFT cohort contains1,681 Li-only paths on867 IDs/826 coordinate blocking groups. It can assess source-domain path energy-range generalization, but cannot establish Na transfer, cathode specificity, grain-boundary transport or electrode rate performance. Paired BVSE/DFT views and known-parent BVSE source frames must share the same outer validation group. They do not add independent parents.

The current61 literature cathode paths contain28Li and33Na,23 verified framework groups and12 papers. Conservatively connecting shared framework and source dependencies leaves only4 components; historical10group validation alone is weaker evidence. The largest historical component has32/61 paths (52.5%). More paths in that same framework/paper improve mechanism coverage but do not supply new chemistry-level replication. Prioritize new independently verified families and sources rather than counting repeated paths as new materials.

The seven NLR conditions are one chemistry/four loading-designation families. Multiple crops, omega variants and calendered/uncalendered counterparts are correlated. BIL's128 scans are multimodal catalogue records across74 sample IDs, not128 independent cathode specimens with transport labels. UCL pristine/charged scans and repeated EBSD cycling states must remain grouped by specimen/campaign. Synthetic cases share generator/calibration/template assumptions;1,200 simulations do not imply1,200 independent experimental systems.

## Proposed future validation

| Question | Required holdout/blocking | Present limit |
|---|---|---|
| Unseen composition | composition families plus all equivalent structures and fidelities | LiTraj is Li-only and shares source protocol |
| Unseen framework | exact/equivalent parent groups; conservative framework-paper union for cathodes | Cathode strict effective count4 |
| Unseen particle architecture | entire particle and parent specimen/volume/time series; synthetic root families | No acquired indexed particle D labels |
| Unseen electrode | original electrode/loading family, all crops and reconstructions | NLR only one chemistry; exact pair-specimen continuity not verified |
| Unseen processing | leave condition/regime out with independent specimen replicates | Calendering pressure/speed/thermal history missing |
| Unseen source | original paper/facility/processing pipeline held out, including overlapping structures | Target methods and image resolution differ |

Never split patches or neighboring slices randomly. Never use material/source/sample IDs, review flags or evidence classifications as predictors. Fit normalization, imputation, PCA and feature selection inside training groups; do not transfer embeddings/pretraining observations from held-out equivalent parents. Keep existing official/source split replication separate from the stronger grouped analysis. Reused test domains cannot select a promoted model.

## Feature reuse and missingness

`feature_availability_registry.csv` preserves221 CP21 registry entries (220 physical quantities plus the independent lower-fidelity scalar), their units/input stages/leakage classes and availability. This does not mean every quantity was selected or is valid for every candidate; existing frozen model blocks have their own membership. CP18's85-entry mobility registry and target contract remain the authority for prospective mobility features. Existing atomistic endpoint/Voronoi/clearance features cannot capture CBD distribution, particle cracks or crystallographic texture by themselves.

`microstructure_feature_registry.csv` classifies22 proposed quantities into existing/reusable, interpretation correction, source-available, image processing, simulation-required and unsupported. No large feature matrix was fabricated. The important correction is to classify NLR CBD as reconstructed. Crucial missingness includes numeric orientations/confidence, true pore/CBD resolution, grain-boundary parameters, particle solid diffusion tensors, matched T/SOC/saturation and experimental uncertainties.

Source-qualified phases are retained even where formulas repeat. Formula/spacegroup repetitions or variation greater than1dex flag original-paper review, not automatic deletion. Resolution harmonization must retain native scale and segmentation uncertainty; downsampling does not recover missing subvoxel pores. Experimental imaging, image-processed segmentation, reconstructed CBD and fully synthetic geometries have separate evidence classes. The source registry records permissions and unavailable files rather than assuming all published populations were acquired.

## Practical development choice

Retain current models as bounded atomic baselines. Improve identity, independent framework coverage, physical target contracts and one small matched microstructure pipeline before adding model complexity. Compare geometry/preprocessing and physical sensitivity against independent measurements before making a new prediction head. A voxel CNN/GNN/transformer cannot supply missing orientation, prefactors, thermodynamics or electrode labels.

**Readiness:** source-domain atomic range prediction ready within existing protocol; structural/electrode geometry preprocessing feasible; integrated multiscale transport prediction not ready. No new scores or generalized design rankings are reported.
