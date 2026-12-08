# Model development and promotion contract

| Contract | Production family | Training inputs | Output and abstention |
|---|---|---|---|
| TransportXGB-v0 | 22Q XGBoost depth 3, 280 trees, learning rate 0.035, regularization λ=4, minimum child weight 8 | 1000 × (1/T − 1/298.15), x_Li and lithiation/delithiation branch. Fit-only scaler and deterministic evenly spaced thinning to 70 points per curve | log₁₀ apparent GITT chemical diffusivity, converted to m²/s for the interface. LG M50 positive-electrode protocol envelope only |
| TransportXGB interaction candidate | Same learner and regularization | Add x_Li × inverse temperature and x_Li × branch from the existing operating variables | Candidate evaluation only. A new independent GITT cohort is required for promotion |
| AIGINN0 | 22N SiLU/dropout/Softplus BVSE readout, frozen MPT endpoints, fit-only physical scaling and PCA 16 | 28 archived physical/BVSE covariates and 16 PCA coordinates from frozen embeddings. Three immutable ensemble weights per original fold | Li nonspin PBE sampled-profile max−min in eV. Distinct from kinetics and directional barriers |
| Group-budget AIGINN | Same per-fold historical head config, seed repeated across matched policies, host-balanced loss, AdamW 0.002, internal held groups determine epoch count | Grouped revealed labels and all associated training-only input blocks. Backbone weights and acquired test split roles remain frozen | Experimental readouts only. Reproducible with fold-specific model JSON, scaler/PCA and Torch state |
| GP acquisition | Fixed Matérn 3/2 main covariance models. RBF, length and noise checks | Condition on acquired groups and a disjoint label-free reference. Structural kernel weights physical/BVSE 0.6 and endpoint embedding 0.4. The visual PCA projection is separate | Conditional variance or reduction over each reference domain. No transport inference service |

Record target definition, licensed source lineage, frozen hashes and exact physical conditions with every dataset. Develop transport features only when independently measured on the same specimen and available at inference. For new transport performance, retain at least one source outside the training lab, predeclare temperature and stoichiometry support, check points with common response operator, test curve-balanced errors and transfer with grouped splits, and report empirical interval coverage at independent specimens. For structural improvements, require the intact locked benchmark and an independent held source of sampled maxima and minima. Directional NEB tasks and prototype/ion transfer use their own panels. A small conditional improvement without equal-cost or independent corroboration stays exploratory.

For any change proposed for promotion, preregister the minimum useful effect, complete matched sensitivity across group and pathway budgets, evaluate applicability and uncertainty by independent group, and pass serialization/replay and interface tests. Freeze the original versions and publish new versions with auditable paired comparisons. Existing two-cell transport tests and single-family DFT tests cannot support cross-lab or cross-chemistry deployment.

## Label alignment

| Information source | Promise | Fit/enrollment constraint |
|---|---|---|
| BVSE and nonspin PBE sampled profile range | Paired pathway energetics | Physical mapping and same definition. Proxy covariate or explicit discrepancy model |
| UMA sampled Li/Na ranges | Lower-cost approximate path evidence | Validate paired errors, energy conventions and Na support. Keep source labels typed |
| Directional NEB | Saddle relative to specified initial endpoint | Map endpoints, spin/U, charge and path vector. Separate response |
| MD displacement diffusion | Tracer tensor or collective diffusion if deliberately measured | Potential, clock and composition matter. Independent correlation data for mobility |
| Continuum simulation | Effective tensor given model and boundary conditions | Record geometries and solver, keep model-trained predictions in simulation domain |
| GITT, PITT, ICI | Operator-dependent chemical response or time constant | Keep methods, length scales and phases visible, abstain if unknown |
| Ionic conductivity | Collective charge response | Separate electronic contribution and measure mobile-carrier density for mobility |
