# Checkpoint 22I — parent-held-out prospective screening

Start with the [executed review notebook](Checkpoint22I_Review.ipynb) and [executive report](Checkpoint22I_Executive_Report.md). Ten reports, five UIUC figures, all per-seed outputs, endpoint requests, source/model identities and training-only domain diagnostics are retained here.

**CONDITIONAL.** All four source-only unrelaxed vacancy paths satisfy the original input contract and can be screened numerically. The original three fold-2 XGBoost/AIGINN fits exclude the complete mp-559240 migration-target group. This does not exclude prior bulk-pretraining exposure. No model is trained or selected from the new predictions.

The user explicitly resolved 0→18: parent image (1,0,0) is already embedded in supercell site 18, so the verified supercell image is (0,0,0), 4.463 Å. Both conventions and the excluded 13.147 Å double translation remain in the crosswalk and clarification record. The endpoints express vacancy 0→target and the opposite single-Li displacement.

Reproduce from the repository root using the existing environment and cached files:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22I_Li2MnSiO4_Prospective_Screening/prepare_screening.py
.venv/bin/python results/ml/Checkpoint22/22I_Li2MnSiO4_Prospective_Screening/screening_inference.py --stage features
.venv/bin/python results/ml/Checkpoint22/22I_Li2MnSiO4_Prospective_Screening/audit_domain.py
.venv/bin/python results/ml/Checkpoint22/22I_Li2MnSiO4_Prospective_Screening/screening_inference.py --stage predict
.venv/bin/python results/ml/Checkpoint22/22I_Li2MnSiO4_Prospective_Screening/analyze_screening.py
.venv/bin/python results/ml/Checkpoint22/22I_Li2MnSiO4_Prospective_Screening/build_review.py
.venv/bin/python results/ml/Checkpoint22/22I_Li2MnSiO4_Prospective_Screening/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22I_Li2MnSiO4_Prospective_Screening/finalize.py
.venv/bin/python results/ml/Checkpoint22/22I_Li2MnSiO4_Prospective_Screening/verify_screening.py
.venv/bin/python results/ml/Checkpoint22/22I_Li2MnSiO4_Prospective_Screening/finalize.py
```

These commands repeat diagnostics and inference, not training or physical simulation. The feature stage records repeated encoder attempts; a review-only notebook execution does not rerun the encoder or models. The byte-identical CP22D encoder helper is relocated inside CP22I so that its own runtime caches remain here; CP22D `encode_request`, `physical_frame` and `predict_features` are reused with explicit held-out model folders. No previous checkpoint or all-data deployment model is changed.

Domain thresholds use only the 1,325 fold-training records and group-resampling diagnostics. Unrelaxed candidate endpoints remain conditional even with all values inside numerical envelopes. Seed spread/model disagreement are heuristic, not confidence intervals. Targets are DFT sampled-profile ranges, not directional barriers, rates, diffusion or mobility. No estimated BVSE, target NEB images, unmatched microstructure or synthetic labels are used.

Prediction order and DFT acquisition order are distinct. The exact-reference queue places 0→16/0→18 in a shared highest topology tier, while ideal archived-orbit expansion makes 0→25 the critical third-axis closure. Tiny tie-breaks do not resolve that scientific choice. Both assumptions are retained.

The [execution record](execution_summary.json) reports actual time, inference counts, process memory, corrected preparation/monitor issues and incomplete evidence. Source payloads, model weights and all earlier validated artifacts are read-only; source/artifact manifests use full SHA-256. Runtime/kernel/font caches are ignored, while supplemental CSV/JSON/NPZ and figures remain reviewable. No downloads, installs, model fits, physical jobs, commits or pushes are performed. Stop for review; CP22H environment qualification and separate authorization still precede physical calculations.
