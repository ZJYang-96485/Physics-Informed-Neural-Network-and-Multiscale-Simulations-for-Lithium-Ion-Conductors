# Why the coarse-informed predictors work

**GO for in-family residual screening with a simulation check. NO-GO for blanket interval coverage.**

The inherited [23U comparison](../sources/Model_Comparison_Table.csv) used 36 training parents and 12 held-out parents. The reported 0.03936 came from a direct GP. Coarse G alone gave 0.03165, an assisted GP gave 0.00276 and ridge gave 0.00213. The old test cases were reserved for audit.

## A fresh parent experiment

The [split ledger](../data/Parent_Split.csv) separates 96 training, 32 calibration and 40 test parents from radial shapes, transverse orientations, changed interfaces and channel mechanisms. Seeds and full mask/rotation combinations are disjoint in the admitted cohorts. Six additional geometries reuse one EBSD specimen. They provide no independent experimental test. The channel test with axes aligned was added after detecting oblique solver failures. It is a separate diagnostic. Each score targets one scalar G at 32³.

| Model | Test MAE | Coverage of nominal 90% | Interpretation |
|---|---:|---:|---|
| Direct GP | 0.03910 | 92.5% | Descriptors alone |
| Direct XGBoost | 0.03845 | 92.5% | Same descriptor block |
| Coarse solution | 0.03182 | 95.0% | 8³ prior |
| Mean offset | 0.00318 | 95.0% | One fitted scalar |
| Grain and contact ridge | 0.00196 | 95.0% | Low-cost correction |
| Coarse field GP | 0.00218 | 92.5% | Nonlinear correction |
| Coarse field XGBoost | 0.00176 | 97.5% | Lowest observed error |
| Message passing | 0.00215 | 100% | Grain graph, two blocks |
| Grain attention | 0.00221 | 97.5% | One layer, three heads |

The largest decrease comes from correcting the systematic coarse bias. The paired 5,000-resample parent interval for ridge improvement over an offset is 0.00056–0.00193. Field XGBoost improves the point estimate over contact ridge by 0.00020 with an interval from −0.00025 to 0.00065. No superiority follows. These are descriptive pairwise comparisons without correction for model selection. The 40 test cases also serve as learning-curve diagnostics. The 80 prospective cases below were sealed separately.

## Physical information and cost

All coarse-assisted methods require a simulation. Orientation means and harmonic contrast, size and solid fraction, directional contact area, turns, spanning paths, and coarse flux heterogeneity enter successive blocks. [Exact input lists and costs](../data/Model_Comparison_Table.csv) separate ingredient generation and estimator evaluation. The GP and ridge require milliseconds to fit and predict once descriptors exist. The graph ensembles take seconds. Their input setup time is shared, and model startup affects the first fitting run. Search costs charge high-fidelity calls separately.

The controlled neural test asks whether area-weighted contact messages or unconstrained cross-grain attention add information beyond pooling. All receive per-grain coarse fields and use three seeds, 24 hidden channels, AdamW, 151 full-batch updates, volume pooling and the same residual. [Training histories](../data/Net_Training.csv) accompany the pooled, message and attention baselines. Pooled MAE was 0.00212. This evidence does not justify larger networks. Prior atomistic AIGINN and sampled-path models have different labels. Their embedding and particle targets lack a same-state join. Numerical-only masks for DFT, MD and BVSE are kept at zero, outside model fitting. No LiCoO₂ constant is attached to NMC811.

## Uncertainty and shifts

Calibration takes the 30th ordered absolute error on 32 independent parents. Contact ridge coverage falls from 95% on the fresh test set to 71.9% on the orientation shift and 75% on the interface shift. The aligned channel shift gives 84.4% for ridge and only 6.25% for the field GP. Neither represents physical uncertainty. Exact widths, bias and errors by parent are in [predictions](../data/Predictions.csv). Maintain a conservative solver fallback and recalibrate within each new mechanism.

## Physical feedback

After the prospective search, the same ridge and GP configurations were refitted on the original 96 plus 126 unique new references. [Predictions](../data/Frozen_Predictions.csv) were written before computing 80 independent labels. On this restricted 4 μm, intact design space, GP MAE changed from 0.00327 to 0.00227 and ridge from 0.00264 to 0.00226. This tests the benefit of additional in-domain labels. It does not isolate the acquisition policy that produced them.

[Feedback audit](../data/Feedback_Audit.csv) · [Paired intervals](../data/Paired_MAE.csv) · [Phase-transfer test](../data/Phase_Transfer_Predictions.csv) · [Equations 31–33](Physics_Equations_and_Sources.pdf)
