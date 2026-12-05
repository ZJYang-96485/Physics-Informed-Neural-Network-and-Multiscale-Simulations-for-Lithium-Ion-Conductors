# Checkpoint 22M

Start with [the executed review](Checkpoint22M_Review.ipynb) and [executive report](Checkpoint22M_Executive_Report.md). The new models predict a separately named **DFT sampled-profile range**. Strict directional Dataset A and numerical external verification remain NO-GO.

From the repository root, using existing environments:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22M_Multi_Material_Model_Development/run_study.py
.venv/bin/python results/ml/Checkpoint22/22M_Multi_Material_Model_Development/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22M_Multi_Material_Model_Development/finalize.py
.venv/bin/python results/ml/Checkpoint22/22M_Multi_Material_Model_Development/verify_study.py
.venv/bin/python results/ml/Checkpoint22/22M_Multi_Material_Model_Development/finalize.py
```

The offline orchestrator resumes only when input/output hashes agree. Changed scientific code invalidates its stages. Network reading-copy acquisition is optional and explicit in `fetch_reading_copies.py`; it is not run by the offline orchestrator. The literature curation remains usable if private reading copies are unavailable; the original inspected source hashes and public URLs remain recorded. No package installation is needed.

New models live under `jobs/`; each model state has exact training IDs, transforms and target metadata. GP has a portable packed-Cholesky posterior; neural heads have tensor weights and frozen-feature transforms; XGBoost has native booster JSON. `models.predict_saved` does not fit. Deployment models are all-data refits selected by their own inner grouping, not outer-score winner selection. `all_fit_lineage.json` records successful fits; stage attempt history and execution issues preserve failures and actual timing.

The seven-figure [presentation storyboard](figures/08_Presentation_Selection/README.md) links original 300-DPI PNG, vector PDF/SVG and captions. Full article copies and intermediate render caches stay ignored; final tables, model states, posterior arrays, figures and review evidence remain visible for supplementary review.

Main reports: [compatibility](Data_Interchangeability.md), [validation](Validation_and_Generalization.md), [models](Model_Comparison.md), [fidelity experiments](Multi_Fidelity_Ablation.md), [external/LiNa limits](External_Verification_and_LiNa.md), [candidates](Candidate_Predictive_Screening.md), [literature figure research](Literature_Figure_Research.md), [mechanisms/microstructure](Physical_Mechanisms_and_Microstructure.md), [roadmap](Future_Research_Roadmap.md), [model cards](model_cards/).

Source/artifact manifests, [hardware](hardware_resources.json), [actual time](execution_summary.json), [tests](verification_tests.json), [raster/vector QA](figure_review.json) and [preservation](preservation_verification.json) accompany the result. New ML fitting is authorized and executed. No DFT/NEB/MD/phonon/KMC/PFM or other physical simulation, installation, historical change, Git commit or push occurs. Stop for review.
