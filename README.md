# Physics-Informed ML and Multiscale Modeling for Battery Cathodes

We develop models to help study ion transport in Li/Na cathodes. The current validated task predicts **DFT sampled-profile energy ranges for specified Li migration paths**; it does not directly predict experimental conductivity or converged directional NEB barriers.

## Start here

- [Project notebook](battery_materials_project.ipynb) — concise overview, Materials Project initialization, inputs, equations and results.
- [Executive report](results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/Executive_Report.md) — findings and senior-design implications.
- [Presentation figures](results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/Checkpoint22N_Presentation_Figures.pdf) — seven selected figures.
- [Detailed executed analysis](results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/Checkpoint22N_Review.ipynb) — complete Checkpoint 22N review.
- [Reproduction instructions](results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/README.md) — scripts, saved models and validation manifests.

## Current evidence

The training population contains 1,681 Li profiles from one source, with 826 coordinate groups and 594 host-composition groups. On identical held-out host groups:

| Model | Group MAE (eV) |
|---|---:|
| Training median | 0.508 |
| XGBoost with BVSE | 0.263 |
| GP with BVSE | 0.249 |
| Frozen-MPT AIGINN with BVSE | 0.247 |
| Equal-weight ensemble | 0.242 |

The earlier 0.244 eV neural result reproduces. Small differences between revised models do not establish a robust new winner. BVSE assistance and additional training groups help within this source. Independent compatible validation, Li-to-Na transfer and synthesis-qualified material optimization remain unproven.

## Repository map

| Location | Purpose |
|---|---|
| [Project notebook](battery_materials_project.ipynb) | Main entry point |
| [data/](data/README.md) | Source data and processed intake tables |
| [src/](src/) | MP helpers, descriptors and transport/model utilities |
| [Current study](results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/) | Models, predictions, figures and reports |
| [results/](results/README.md) | Earlier checkpoint evidence |
| [references/](references/) | Source references and literature audits |
| [tests/](tests/) | Scientific software checks |
| [tools/](tools/) | Overview generation and maintenance |
| [docs/](docs/HISTORY.md) | Historical context and cleanup records |

## Run the overview

Use the existing project environment:

~~~bash
source .venv/bin/activate
jupyter notebook battery_materials_project.ipynb
~~~

The overview reads cached results without retraining or downloading data. Materials Project access remains optional: copy .env.example to .env, supply your own MP_API_KEY, and explicitly invoke the client when needed. The key is never displayed. MP electrode properties provide material-selection context; they are not transport labels.

The main neural model uses a frozen published bulk encoder and a trained readout. Backbone experiments use the separate existing encoder environment documented in Checkpoint 22N. No physical simulation is launched by the overview.

Older root notebooks and electrolyte-prototype figures have been retired. Necessary datasets, model states and checkpoint evidence remain at their original paths. See the [cleanup record](docs/REPOSITORY_CLEANUP.md). Nothing was committed or pushed during cleanup.
