# Historical evidence

The current entry point is [battery_materials_project.ipynb](../battery_materials_project.ipynb), backed by Checkpoint 22N.

Earlier work is retained when it supplies source data, geometry, pretrained representations, comparisons or provenance:

| Work | Location / role |
|---|---|
| Initial cathode-path baseline and EDA | results/eda/ and results/ml/Day*.md |
| Endpoint descriptors and transport qualification | src/transport/; results/ml/checkpoint18_* and checkpoint19_* |
| Encoder and dataset development | results/ml/Checkpoint20A/, Checkpoint20B/, Checkpoint21/ |
| Multiscale, structural and DFT-readiness investigations | results/ml/Checkpoint22/22A_* through 22L_* |
| Matched predecessor models | results/ml/Checkpoint22/22M_Multi_Material_Model_Development/ |
| Current refinement study | results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/ |

These are historical results with their original limitations, not additional independent validations of the current model. Earlier electrolyte-conductivity prototypes and voltage-based screening must not be presented as current cathode-transport predictions.

The cleanup removed six superseded root notebooks and fifteen old electrolyte-prototype figures. It did not delete source datasets, trained models or checkpoint outputs. The former root battery_features.py was moved without changing its contents to [src/data/materials_project_features.py](../src/data/materials_project_features.py).

Removed files and former README/main-notebook versions are available from the pre-cleanup Git commit in [cleanup_manifest.json](cleanup_manifest.json). To recover a file, create its parent directory and use:

~~~bash
git show <baseline_commit>:<original_path> > <original_path>
~~~

Historical preservation snapshots describe their execution-time state. The cleanup record separately documents intentional removal of retired entry points and disposable caches; historical dataset/model bytes remain unchanged.
