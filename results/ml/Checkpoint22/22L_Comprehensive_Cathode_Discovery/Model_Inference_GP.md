# Gaussian Process audit and inference limitation

Checkpoint22D's archived equal-group MAEs remain 0.243eV for B and 0.226eV for C on their own evaluated profile-range populations. They are not directly comparable with CP21 neural 0.256 eV or the selected-path replay subset, because populations, inputs and validation differ.

No retained serialized posterior/GP estimator was found in the audited D/C21/20B roots. The worker stores prediction and interval tables but permanently exports XGBoost and neural readouts. Prediction tables alone do not provide (X_{train}), posterior coefficients and the covariance factor required for new GP queries. Rebuilding these from training data would be a prohibited fit even with a fixed kernel.

Consequently **new GP candidate inference is unsupported**. [Archived GP/median references](archived_GP_and_median_candidate_references.csv) and [nominal coverage checks](archived_GP_nominal_coverage.csv) remain explicitly archived original-record diagnostics, not executed new GP inference or candidate calibration. See [the search audit](GP_artifact_search.json). Persist a complete GP state in a later approved training/export checkpoint; no surrogate algorithm is silently substituted here.
