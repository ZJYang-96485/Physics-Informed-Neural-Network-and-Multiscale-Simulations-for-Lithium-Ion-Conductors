# Checkpoint 20A-XGB review package

Start with [recommendations](Checkpoint20A_XGB_Improvement_Recommendations.md), then [current-model audit](Checkpoint20A_XGB_Current_Model_Audit.md), [error diagnosis](Checkpoint20A_XGB_Error_Analysis.md), [task/data contracts](Checkpoint20A_XGB_Specialized_Task_Design.md) and [validation protocol](Checkpoint20A_XGB_Validation_Protocol.md). The new [investigation notebook](../../../../Checkpoint20A_XGBoost_Investigation.ipynb) documents all changes without editing CP19 notebooks. Feature/algorithm comparison CSVs contain clearly labeled future experiment rows; empty scores mean **not run**, never zero error.

The user authorized preparation and database expansion, not new model-comparison training. All current scripts/notebook execution fit zero estimators. Data source files and derived registries are under this directory; no source label was overwritten. The [773-record staging registry](Checkpoint20A_XGB_Curated_Database_v2.csv) is not an approved pooled773-sample training set. The154 new DFT references are still quarantined from model contracts.

Preparation commands (repository root):

```sh
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_preflight.py
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_acquire_reference.py
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_prepare.py
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_curate_database.py
```

The reference downloader is cache-aware, size-limited and checks published hashes. It also archives the already available619 JSON; no FP predictions are downloaded. An unavailable or changed raw version fails rather than being substituted. The protocol-writer runs **once** and refuses overwrite; version any scientific change. Version2 clarifies only the twelve inherited physical-interpretation descriptions; v1 copies are retained and every other registry field was checked equal. Recomputed input bytes must match protocol hashes before fitting; re-exports with different numerical serialization require a new version rather than bypassing the gate.

Next-checkpoint commands, shown for review and **not executed here**:

```sh
# Optional broad geometry generation, no training:
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_prepare_broad_features.py
# Dry run is the default:
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_training.py --task Cathode
# Explicit future training into a new run directory:
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_training.py --run --task Cathode --output results/ml/Checkpoint20A/XGBoost/runs/cathode_v1
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_training.py --run --task General --cathode-transfer --output results/ml/Checkpoint20A/XGBoost/runs/general_transfer_v1
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_training.py --run --task LiNa --output results/ml/Checkpoint20A/XGBoost/runs/lina_v1
```

New recipes are configuration/guard tested, with fitting convergence and predictive comparisons deferred. `checkpoint20a_tests.py` covers geometry, preservation, source energy labels, group purges and no-fit guards. `checkpoint20a_verify.py` produces the final artifact manifest. No raw data, CP19 output or trained interface is changed. No commit or push.
