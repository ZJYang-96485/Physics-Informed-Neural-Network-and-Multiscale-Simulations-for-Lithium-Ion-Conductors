# Physics-informed field prediction

## Decision

Retain the numerical solver as the reference. The transformer improves an unassisted prediction, but its extra value over the input solve is small. A more converged numerical approximation outperformed it. The 23J GP, XGBoost and AIGINN retain their original scalar and atomistic roles. They have no spatial field target here.

## Model and split

The 23T network is implemented in **src/cathode_transport/fields/transformer.py**. It uses physical grains as attention tokens. [Transolver](https://arxiv.org/abs/2402.02366) provides context on reducing attention cost. Here the tokens come from supplied segmentation. No global voxel attention is used.

- Material context encodes mechanism, log contrast, normal resistance, tangential coefficient and drive axis. Formula, status, temperature and state stay in metadata. The study cannot independently identify chemistry embeddings, calibrated saddle effects or temperature response from these design cases.
- Grain features include centroid, axial coordinate dispersion, volume, six tensor components and accessible area. R enters through the transformed tensor and symmetry-reduced disorientation. Area-weighted messages combine neighbor embedding and ordered pair statistics for surface area, normals, disorientation, interface coefficients and port location.
- One 48-wide, four-head, pre-normalized attention layer with a 96-wide feedforward block mixes grain information. Padding is masked. The decoder queries both neighboring grains, material context, coordinates, face axis and boundary type. Attention cost is quadratic in grain count plus a linear face decoder. Runs use at most 18 real grains. Grain reindexing is immaterial to the formula. The solver passes a coordinate cycle test. The neural decoder uses laboratory components and has no guarantee of rotational equivariance.
- Direct training predicts a trace. The assisted model predicts a 0.1-scaled correction to 12 diagonal-preconditioned CG iterations initialized by the affine drive. Auxiliary inputs include signed face residual and neighboring cell values and fluxes. The message-only ablation omits self-attention. Boundary values are imposed exactly. A fixed physical matrix yields the face flow and cell vector. The loss adds 20 times trace MSE, squared relative vector L2 and 0.25 times squared relative half-face L2. No reference trace, flux or residual enters the model input. The assembly produces target-free matrix blocks.
- AdamW, batches of 12, 110 epochs, cosine learning rate 0.0025 to 0.00008, weight decay 0.0005, gradient clipping at 1. Selection uses validation mean vector error. Seeds 23 and 42 for direct, 23, 42 and 91 for residual, and 23 for message-only. Direct and residual results average the respective traces. [Training history](../data/Training_History.csv) records the plateau and assisted overfit. Best assisted epochs were 9, 17 and 20 on a zero-based scale. Direct fits selected 102 and 108. The late direct plateau does not establish that every possible direct model has converged.
- From 205 qualified 12³ fields, omit the channel and both cubic variants from fitting and selection. Fit 94 cases on 20 parents, validate 24 on five. Evaluate 24 in-family cases on five unseen parents, 23 cases on six unseen neck parents, 24 across six stochastic variants of one entirely withheld EBSD source and three held-out mechanism cases on G05. Thirteen other material-mode rows with training or validation geometry are unused in those comparisons. No paired variant crosses a parent split. CT and resolution probes remain outside learning. Material transfer has only one independent geometry.

## Error and uncertainty

Vectors and concentrations use relative L2 over active cells. Angular differences are averaged above 1% of the reference peak. Hot and cold localization use Jaccard overlap of top and bottom deciles with fixed cell counts. An individual joint pass needs mass imbalance <0.1%, local residual <10⁻⁶, bounded cells, <5% conductance error, <10% concentration and vector errors and both overlaps ≥0.5. A pass concerns this discrete field only.

| Method | New parent J error | Held-out neck J error | New parent G error | Hot overlap, new parents | Joint passes on 24 new-parent cases |
|---|---:|---:|---:|---:|---:|
| Direct | 72.30% | 121.09% | 67.99% | 0.259 | 0 |
| CG12 | 22.84% | 41.71% | 8.41% | 0.560 | 0 |
| Messages with CG12 | 22.64% | 41.46% | 7.94% | 0.567 | 0 |
| Residual with CG12 | 22.56% | 41.30% | 7.91% | 0.571 | 0 |
| Projected CG12 | 13.56% | 21.03% | 5.81% | 0.785 | 12 |
| Projected residual | 13.40% | 20.88% | 5.32% | 0.785 | 12 |
| CG24 | 9.08% | 14.58% | 4.70% | 0.786 | 0 |
| Projected CG24 | 5.39% | 8.49% | 1.56% | 0.907 | 21 |

Error averages weight parents equally. Pass counts are raw cases. The [paired bootstrap](../data/Paired_Group_Bootstrap.csv) uses 10,000 resamples of parent means. The CG12 to residual improvement was 0.28 percentage points with descriptive 95% range 0.05–0.56. Message-only to residual was 0.086 points with range −0.115 to 0.333. The comparison uses different ensemble sizes. Five parents, repeated comparisons and limited support preclude a general attention advantage.

Projection minimizes normal-flow changes at fixed proposed sheet divergence with a sparse cell-incidence solve. It enforces local continuity, insulation and cell balance. The trace and cell potentials do not change. The post-projection flows therefore depart from the constitutive prediction. For the projected residual that change averaged 17.9% relative to corrected half-face norm on new parents, versus 7.3% for CG24 plus projection. This extra solve carries real cost. No end-to-end speed advantage is established. The projected residual passed 8/23 neck cases, 15/24 EBSD cases and 2/3 G05 mechanism cases. These are conditional numerical tests.

Three-seed RMS vector spread is a poor uncertainty radius. Twice the norm of component standard deviations covered 9.6% of new-parent cells on average. A diagnostic calibration divides vector error by spread plus 0.005 and takes the maximum of case 90th percentiles over the five validation parents. The resulting factor 27.69 covered 98.7% of new-parent cells, with a much larger radius. No exchangeability or finite-sample coverage claim applies to these spatially correlated cells. [Spatial uncertainty](../data/Spatial_Uncertainty.csv)

## Time-dependent experiment

A seventh model uses normalized time, reservoir level, accessible surface, old face-average concentration and a five-iteration initial approximation. Add the known storage-dependent affine flux offset to the loss operator. The 20 existing parents supply eight frames at Δt = 0.012 each. Initial concentration is 0.08, exchange coefficient 0.9, unit reservoir for four steps and zero thereafter. Train on 12 parents, select on three and test on three plus two necks. The single run used seed 121, 85 epochs, AdamW with default 0.01 weight decay, cosine decay from 0.002 to 0.00005, gradient norm limit 1 and batches of 12. Best validation epoch 79. All one-step inputs include the exact previous solution. This tests solver acceleration for one step. It does not test autonomous rollout.

On the three new parents, CG5, residual and CG10 gave 14.20%, 6.08% and 1.74% vector error. Residual concentration error averaged 1.01% but mean mass imbalance was 1.36% and local residual 0.145. The neck residual error rose to 7.07% and mass imbalance to 4.40%. CG10 also failed the mass criterion on average. Do not deploy a time-step surrogate without coupling storage and surface constraints. [One-step results](../data/Time_Comparison.csv)

**Recommendation.** Retain the steady preconditioner as the baseline. Prioritize conservative, constitutively consistent iterations, independent geometry refinement and contact-mode preservation. For future learning, compare learned initial guesses at matched residual tolerance and total wall cost. Effective response tensors are obtained from independent affine drives. This checkpoint does not validate an autonomous tensor network.
