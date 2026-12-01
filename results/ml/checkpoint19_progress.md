# Checkpoint 19 research progress

Requested scope: approximately three days of physics-informed XGBoost model
discovery, finalization and MSE 404 presentation. Start: 2026-12-01 00:40:10 UTC
(November 30 in America/Chicago). Hard submission deadline: December 10, 2026.
This is a migration-barrier task; the Checkpoint 18 mobility gate remains a
separate, preserved scientific conclusion. No submission-ready status is assigned
until the model, interface, notebooks, figures and report are verified.

## Physical-feature preparation

- Froze 1,173 existing project files plus the request, existing upstream JSON and
  reference report. This includes the uncommitted CP18 documentation revision.
- Reused the exact 71/61/59 populations, connected groups and frozen folds.
- Reviewed every variable in the 85-variable CP18 registry. The new crosswalk
  distinguishes 64 recomputed full-coverage fields, one subset field, eight
  diagnostic fields, one superseded shape and eleven unavailable variables.
  These audit calculations do not make all 85 fields model inputs.
- Added three initial-site predictors: normalized radial absolute distortion,
  complete-shell Q4 and certified periodic point-Voronoi volume. All are finite
  for all 71 paths. Six independent analytic tests and 852 feature comparisons
  across four equivalent representations passed without a failure.
- Found five shortest-image ambiguities and eleven differing endpoint-cell
  matrices (eight in the primary population); maximum endpoint volume change is
  about 23.5%. New endpoint-change/path-direction predictors are excluded.
  Original source values and historical experiments remain unchanged.
- The compact M9 design uses the existing certified robust hop length; original
  canonical-hop experiments remain historical references and sensitivity data.
- The beta-NaVP2O7 pair remains descriptor-identical with distinct 0.17/0.25 eV
  labels. No label is reassigned or averaged. Both records are retained in B;
  the original B-sensitivity population removes the pair together.
- Compiled 21 verified bibliographic records, including new controlled DOI
  batches. DOI metadata and scientific-evidence access are documented separately;
  Baur's inaccessible full text is not claimed to have been read.
- Completed group summaries, feature associations and a redundancy audit.
  Full-data correlations do not select model inputs. M9's constant/correlation
  filtering is fitted separately within each training split.

## Model construction and evaluation

The feature-readiness gate passed before model fitting. The engine compares
three feature designs (M2/M8/M9) under four prespecified parameter settings.
Every outer training set gets its own three-fold inner grouped selection.
Original grouped three-fold assessment and LOGO are preserved for A, B and
B-sensitivity. Old M0–M7 predictions are read as frozen references, not retrained.
Median/Ridge comparisons, group-balanced errors and all unfavorable residuals
are retained. Twelve analytic/structural/split/metric tests passed before the
new grouped evaluation began.

The grouped evaluation completed 39 outer splits, with 1,551 XGBoost fits and
39 Ridge fits; these are repeated resampling fits of twelve prescribed
configurations, not independent material samples or 1,551 hyperparameter choices.
No historical CP16 model was retrained. Primary fixed M9 gives 0.28197 eV
three-fold MAE versus the median's 0.28583 eV, but 0.29460 eV LOGO MAE versus
0.29286 eV. The nested selection procedure gives 0.28486/0.29489 eV MAE for
three-fold/LOGO. These differences do not establish reliable improvement.
Training-only full-B selection chooses M9 with P1 (80 trees, depth1,
learning rate0.05, min_child_weight5, lambda20).
The final estimator was subsequently fitted once using the full-B configuration
selected by that same inner-group rule, not the lowest outer pooled error. Prior project development has already used this
dataset; nested assessment does not create a genuinely untouched external test.

## Finalization and review bundle

- Fitted M9/P1 once on 61 primary records and serialized native XGBoost JSON.
  The strict twelve-feature interface returns compatibility status, nearest
  records, range/distance diagnostics and explicit generalization warnings.
  All 61 real-record interface predictions match native serialization exactly.
- All 22 current tests passed; all 852 invariant feature comparisons passed.
  Native outer-fold SHAP additivity and an independent final-stump algebraic
  proof passed. The paired group bootstrap is conditional on saved predictions,
  not a calibrated predictive interval.
- Created all sixteen UIUC navy/orange figure sets as PDF/SVG/300-dpi PNG, with
  captions and provenance. Rendered all PDFs and visually inspected them.
- Created and executed Highlights (16 sections) and Appendix (A–U) in separate
  fresh kernels with no fitting or errors. Added the Day17 report, MSE404 final
  report, full model-selection explanation and reference-reading addendum.
- Clarified historical endpoint-availability definitions without changing the
  original registry/gate. The final-manifest selection snapshot is explicitly
  labeled as pre-fit history; the completed final fit is recorded separately.
- Final verification checks every saved target, group, fold, median, aggregate
  metric, current tested source, fit lineage and historical input hash. A JMLR
  paper without a DOI is verified by its publisher record, not assigned a DOI.
- Final status and actual execution duration are in
  `checkpoint19_final_verification.json`. Scientific stages completed much
  faster than three calendar days; no three-day elapsed-time claim is made.
  No commit or push was performed.

No DFT, phonon, MD, phase-field or neural-network work is authorized here.
