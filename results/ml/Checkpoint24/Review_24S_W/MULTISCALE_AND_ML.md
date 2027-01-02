# Multiscale and predictive evidence

## 1. Energy screening succeeds under a narrow definition

**Question.** Given a parent crystal and the set of proposed hops in the archive, can a linear model estimate the mean sampled energy span for an unseen composition? The retrospective answer is yes under the stated screen. Directional kinetics remain unqualified.

The 24Q table contains 1,681 distinct trajectory hashes. Each matched the 22N DFT identity registry and image count. The target is $\frac{1}{n_p}\sum_j(\max_i E_{pji}-\min_i E_{pji})$ for parent $p$, where $i$ runs over sampled images of path $j$. Every profile span was checked against energies relative to its first image within $10^{-6}$ eV. The archive marks **0/1,681** as strictly direction-qualified. No profile energy enters the descriptors.

The 21 IonPath file holds 3,362 target-free endpoint structures. Its raw digest is in `data/dft.json`. Normalizing CRLF to LF in memory reproduces the declared digest `8c46217279e060222ee5ecb24105d9bc4b12631c6154a3ab8b8a4e0ee929cada`. All 1,681 pairs preserve the mover index, Li species, lattice and spectator coordinates modulo lattice. Every explicit planned displacement matches its length within 1.83 × 10⁻⁸ Å. In 41 paths from 35 parents the intended edge differs from the shortest periodic image. Preserve that winding. Independent 22P comparisons for minimum-image length, volume per site, nearest non-Li distance and minimum 3 Å coordination show no differences above 10⁻⁵ in their native units. The original endpoint generator was unavailable. Prospective access to exactly this set of proposed paths and selection independence from historical calculations are unproven.

The 32 geometric features include length, three squared cosines relative to lattice vectors, volume per atom, Li fraction, mean/minimum/maximum over the two ends for the nearest six distinct non-Li host sites, the two ordered counts inside 3 Å, four midpoint distances, oxygen fraction including fourth-shell ties, and straight-segment clearance. All use the initial host. A singular-value bound expands the periodic image search until omitted images cannot change the retained quantities. Average features within parent before learning. No IDs, image geometries, saddle heights or cached learned embeddings are fed to the model.

Five folds keep all occurrences of each normalized composition together, using the supplied permutation seed 240901. Polymorphs stay together. The 867 parents have equal weight and cover 651 compositions. Fit transforms and vocabulary on training parents only. Unit ridge uses an unpenalized mean intercept. The kit composition ridge is centered, with a separate standardized control for the path model. Perturbing all held responses by 123 eV left predictions unchanged. No path or group was excluded.

| Parent MAE in eV | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Fold 5 | All 867 |
|---|---:|---:|---:|---:|---:|---:|
| Train median | .46267 | .47918 | .46937 | .47326 | .46476 | .47000 |
| Train mean | .49653 | .50203 | .51021 | .53363 | .52808 | .51463 |
| Composition and symmetry | .46303 | .49344 | .48602 | .47722 | .53040 | .49008 |
| Standardized composition and symmetry | .48949 | .51145 | .51021 | .47899 | .57156 | .51673 |
| Plus planned path | .34364 | .36147 | .31508 | .29410 | .36779 | **.33582** |

The path ridge improves on all controls in 5/5 folds. Its average signed error is −0.00366 eV, yet it underestimates mp-1639499 by 3.320 eV. **33/867 estimates are negative**, including −1.436 eV for mp-27508 against 1.692 eV. These are invalid energy spans, left unaltered for honest scoring. Omitting the 35 non-minimum-image parents from the error summary without retraining yields 0.33360 eV. This diagnostic does not qualify individual barriers. See `code/path_screen.py`, `code/integrity.py`, `data/dft.json` and `data/geo.json`.

## 2. Motion and phase-field transfer

The ordered Li₀.₇₅CoO₂ saddle check recovers a 2.815 Å basal step with 0.66338 eV forward rise. Reanalysis of four independent 23V production trajectories removes host center-of-mass drift after unwrapping successive fractional increments. Li displacements at each lag are averaged over time origins and ions to form the directional second moment $M=\langle\Delta r\Delta r^T\rangle$. The collective analogue sums ion displacements first and divides by Li count. No long-time $M/(2t)$ plateau is established.

| Seed | Mean K | Late basal MSD exponent | SD of block MSD, Å² | Persistent hops |
|---|---:|---:|---:|---:|
| 272 | 369.16 | 0.0495 | .00345 | 0 |
| 273 | 365.41 | −0.0272 | .00223 | 0 |
| 274 | 384.52 | 0.0142 | .00434 | 0 |
| 275 | 321.61 | 0.0115 | .00445 | 0 |

Each replica has 24 Li, 20 ps and a 1 fs interval. The four contiguous 5 ps blocks use a 2.5 ps lag. Host drift stayed below 0.010 Å. Periodic crossings are distinct from hops. A nearest-site change must persist for 0.15 ps inside 0.90 Å. Across all combinations of 0.75/0.90/1.05 Å and 0.075/0.15/0.30 ps we find zero persistent hops. Synthetic two-hop and short-excursion controls passed. Residence is right-censored. Near-zero late exponents over roughly 6–10 ps support localized motion during observation. The data cannot identify a diffusion coefficient or exclude rare events. Temperature replication and chemistry matching also fail.

For 23V LiFePO₄ we tested nine stored frames for each time step. Native all-step mean drift and the largest restriction shift were each ≤1.67 × 10⁻¹⁶. Each 2³ or 3³ block was averaged with no new extrema. At reduced time 0.08 the 48³ → 24³ and 48³ → 16³ constant lifts have RMS filling discrepancies 0.05426 and 0.08763. Halving the native time step changes the last 48³ field by 0.00568 RMS. Native drift, loss of spatial detail and temporal sensitivity measure different errors. For spatially varying capacity the correct block filling is $\sum C_iV_i X_i/\sum C_iV_i$. With an evolving capacity or nonmatching geometry the overlap volumes and boundary sources must be supplied. The separate synthetic regression is in `evidence/remap.txt`. See `code/atom_transfer.py` and `data/atom.json` for directional tensors, signed slopes, residence tests and frame-by-frame amounts.

## 3. Prospective scalar models

Each input is the 240 s difference A minus B for one matched network. The primary targets are surface lag and the mean signed outward current on the highest 5% of active area. The potential rise and native RMS of the z flux component are diagnostic. Potential shares the lag constitutive law. RMS is insensitive to reversal. None of these targets establishes a signed vector surrogate.

Use coarse scalar $c$, fine scalar $y$ and fixed covariates $[c,D_{50},D_{90},\langle c_x^2\rangle]$. The diameters come from equally weighted ideal sections of the whole parent. The last feature is volume weighted in the crop. Fit $r=y-c$ on 24 power networks. Standardize using training means and population SDs only, with 1 for constant columns. With design $Z$, unit-penalty residual ridge gives

$$
\hat y=c+\bar r+z^T(Z^TZ+I)^{-1} Z^T(r-\bar r).
$$

The coarse and offset controls use $c$ and $c+\bar r$. Scalar ridge uses the first column. The supplied solver fits residuals despite the protocol's direct-fit wording. We preserved that code and additionally locked literal direct scalar and geometry fits of $y$ before any held fine solves. Their coefficients and predictions are in `receipts/additional.rcpt`. Direct geometry ridge produced 0.08386 and 0.68048 mol m⁻³ lag MAE on blind and shift parents. This exposes the cost of estimating the entire response with only 24 training examples in this setup.

| Cohort and target | Coarse | Offset | Scalar | Geometry | Better than best control | Median allowance |
|---|---:|---:|---:|---:|---:|---:|
| Blind lag, mol m⁻³ | .03734 | .03533 | .02350 | .01350 | 7/8 | .75770 |
| Shift lag, mol m⁻³ | .11249 | .07488 | .06928 | .04565 | 4/8 | 1.57768 |
| Blind top 5%, µA m⁻² | 14.99 | 16.09 | 18.15 | 17.71 | 4/8 | 277.16 |
| Shift top 5%, µA m⁻² | 29.92 | 24.06 | 22.64 | 94.01 | 0/8 | 392.49 |
| Blind potential, µV | .59098 | .55924 | .37194 | .21371 | 7/8 | 11.991 |
| Shift potential, µV | 1.78048 | 1.18518 | 1.09651 | .72251 | 4/8 | 24.971 |
| Blind RMS z, nmol m⁻² s⁻¹ | .16343 | .17380 | .08668 | .08296 | 3/8 | 6.781 |
| Shift RMS z, nmol m⁻² s⁻¹ | .17521 | .07245 | .04796 | .04716 | 5/8 | 9.428 |

Each cell in the four model columns is parent macro MAE. The decision threshold is ≥10% reduction and wins on ≥6 of 8 against the same strongest aggregate control. On blind lag, 24530100 was the only exception. The largest geometry error was 0.02723 on 24530101. On shift lag, 24530200, 202, 204 and 206 missed the paired comparison. The worst error was 0.09364 on 24530200. Bias was −0.00448 and +0.02938 respectively. Bias and per-parent residuals for all models appear in `tables/ml_metrics.csv` and `tables/ml_predictions.csv`.

**Shift diagnosis.** The training D90 interval was 0.6770–0.7247 µm. Two blind values modestly exceeded it. All shifted values were 0.5470–0.5528 µm, averaging about 12 training SDs below the mean. In the linear hot-current residual, D90 alone contributes −72.0 µA m⁻² on average on shift. Mean model residual is −94.0 µA m⁻². This is extrapolation of a correlated descriptor. It does not identify a causal grain-size effect.

**Resolution.** The allowance $u$ sums $|y_{25}-y_{50}|+|y_{50}-y_{50,\Delta t/2}|$ over both arms before differencing. It is a sensitivity diagnostic excluding geometry, with no probabilistic coverage. Report sign only for $|y|>u$ and order only for $|y_i-y_j|>u_i+u_j$. Geometry got 4/4 eligible blind signs for each primary target and 7/7 and 12/12 comparable pairs respectively. Every primary control also got all these pairs. Shift provided zero eligible lag signs or pairs and just one eligible hot-current sign and one pair. RMS z had no eligible signs or pairs in either group. A correct ordering of the same few resolved examples does not establish added ranking value.

**Frozen prediction stress test.** For the first four complete blind pairs, the geometry lag MAE advantage over scalar ridge fell from 32.0% on the registered 25 nm labels to 3.50% at the 25 nm half-step and 0.71% on 16.67 nm labels. The latter comparison was 0.02967 versus 0.02988 mol m⁻³ with only two paired wins. The median absolute change of the paired contrast was 0.00815 mol m⁻³ across the finer grids and 0.00745 upon fine time-step halving. Cancellation substantially reduces the conservative 0.20187 arm-based allowance, yet both changes exceed the finer-grid advantage. This post-lock subset is descriptive and incomplete. It does not replace the registered evaluation.

## 4. Measured cost

One Windows CPU worker and one numerical thread. The complete 40-network supervised panel took 388.9 s including orchestration and duplicate checks. Timed cheap work includes the parent grid, feature generation, two 50 nm histories and all four predictions. The competing cost includes only the two 25 nm solves and event reductions. Startup, the duplicate coarse solve and half-step verification are excluded from the direct reference cost. The coarse worker also includes solver pinning and imports. No 3D fine field is delivered by ML.

| Eight-parent batch | Coarse plus ML | 25 nm only | Cost ratio |
|---|---:|---:|---:|
| Blind | 6.208 s | 47.404 s | 7.64 |
| Shift | 5.948 s | 62.491 s | 10.51 |

Median warm inference cost summed across four targets was 4.76 µs per parent. Ridge fits took about 0.097 ms total. Minimum training-label and input cost was 159.25 s, or 194.19 s with recomputation and numerical checks, excluding orchestration. Against the blind throughput this implies approximately 31 additional parents to recover the minimum setup expense or 38 including checks, conditional on identical hardware and a useful endpoint. The blind lag fit meets the discrete accuracy screen. Coarse physics provides the speed advantage and ML reduces its discrete lag error relative to the offset. ML has no established acceleration for physical predictions or for the high-current observable. The shift ratio is engineering timing only.
