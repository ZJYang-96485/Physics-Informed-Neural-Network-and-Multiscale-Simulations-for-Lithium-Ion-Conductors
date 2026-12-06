# GP optimization and hyperparameter stability

| config                                                        |   fits |   mean_seconds |
|:--------------------------------------------------------------|-------:|---------------:|
| {"kernel": "Additive_RBF_Matern", "ard": false, "noise": 0.2} |     46 |       1.98217  |
| {"kernel": "Matern32", "ard": false, "noise": 0.1}            |    445 |       0.532295 |
| {"kernel": "Matern32", "ard": true, "noise": 0.15}            |     34 |       2.7348   |
| {"kernel": "RBF", "ard": false, "noise": 0.1}                 |    126 |       0.182601 |

All 651 posteriors are persisted, including inner searches. Kernel bounds, fitted theta and warnings are stored in each model.json. The 18-iteration L-BFGS budget is deliberately bounded; optimizer convergence is not asserted. ARD uses many trainable lengths and is not a guaranteed small-data improvement. Main models mostly choose isotropic Matérn or additive covariances by inner error; exact per-fold choices are in jobs/*/selections.csv. Acquisition uses a fixed Matérn recipe, so counts across all studies must not be interpreted as independent votes for a kernel. Observation noise and target normalization are retained for every state. See GP_posterior_registry.csv and training model.json for warnings and parameters.
