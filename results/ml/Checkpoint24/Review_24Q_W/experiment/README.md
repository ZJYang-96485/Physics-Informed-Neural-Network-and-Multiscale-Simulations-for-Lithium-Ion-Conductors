# Experimental evidence | Two retrospective tests

**Neither record links a measured 3D grain network and accessible surface to its own voltage.** On Kuhn 2327, weighting the pulses by transferred charge reverses the average effect of updating the reference. On Kim MJ1, the advantage of memory over a quadratic law without memory changes sign between the two excluded-rate tests. Seven modes are already very close to 37. These experiments cannot establish where current entered a particle. See the [proposed measurement](MEASUREMENT.md).

![Loaded errors, pulse influence and individual cell comparisons](experiments.png)

[Vector figure](experiments.pdf) · [Plan and code pins](plan.json) · [Replay](evidence.py)

**a** shows the coupled hybrid on one positive electrode measured against Li. Shading marks the longer, higher-current pair. **b** shows the change in mean error after omitting a pulse from scoring only. “All” keeps every pulse. Below zero favors the secant. **c–d** use MJ1 full cells and compare each control with 37 backward Euler modes (BE37) at the rate excluded from calibration. Positive values favor BE37. Lines span four cell differences, some coincident. They show observed spread. The taper axis uses mA while the tables use A.

## Kuhn 2327 | One electrode, twelve consecutive pulses

Calibration used pulses 1–18, followed by diagnostics 19–24. We replayed the seven frozen 24O loaded predictions at every native sample of 25–36. The fixed slope was 48.021161 mV/mAh. For pulse i, the secant divides the difference of the last two **pre-pulse** 5 s voltage medians by the signed extracted charge between those cutoffs. Applying the slope change to charge since the current cutoff can propagate relaxation or drift as well as equilibrium change. There is no post-pulse voltage anchor or new fit.

We integrate the signed current by trapezoids, including the initial reversal and switch intervals. Loaded MAE integrates absolute voltage error over charge from the first positive sample through the last loaded sample. Linear errors are split at zero crossings. Signed errors use forecast minus observation. [All pulses](pulses.csv) include the observed rise, signed mean and terminal residuals, MAEs and matched area sphere. [All 168 model scores](pulse_models.csv.gz) include signed charge-third errors. Q denotes loaded MAE in mV here. [Omissions](pulse_omissions.csv) retain earlier history and all anchors.

| Pulse or mean | Fixed MAE (mV) | Secant MAE (mV) | Change (mV) |
|---|---:|---:|---:|
| 25 | 9.584 | 2.714 | −6.870 |
| 26 | 1.767 | 12.815 | +11.048 |
| 25–26, equal | 5.676 | 7.765 | +2.089 |
| 27–36, equal | 2.722 | 1.503 | −1.219 |
| All, equal | 3.214 | 2.546 | −0.668 |
| All, pooled sustained mAh | 4.199 | 4.634 | +0.435 |

Eleven pulses improve. Pulses 25 and 26 enter with similar slopes of 89.81 and 87.59 mV/mAh, but their measured end rises fall from 58.45 to 34.33 mV. The secant overshoots the end of pulse 26 by 26.48 mV. Each of these two pulses transfers approximately five times the charge of a later pulse. The first pair and remaining ten carry 1.11680 and 1.11682 mAh respectively. The switch from about 1 mA for 2010 s to 0.5 mA for 804 s also occurs later in extraction, after 10.05 mAh. Amplitude, duration, prior history and starting lithium are confounded.

All 12 single omissions still favor the secant under equal weights (−1.733 to −0.104 mV). Pooled changes span −3.103 mV without 26 to +2.870 mV without 25. Only omitting 26 flips the pooled result. Using 24P raw counter increments within and across pulses gives +0.435 mV again. This checks integration on the same acquisition. No high-error pulse was removed.

With the secant, the mean gain over the equal-specific-area sphere is **75.50 µV** with equal weights and **41.92 µV** with charge weights. Both fall below corresponding 24P sensitivities of **105.73 and 124.34 µV**, as does each single-omission gain. We combined the archived per-pulse maximum absolute changes from step, jitter, timing, drift, integration step, mesh, placement and assumed temperature (±5 K) with the same weights. These sums have no confidence coverage. Repeated pulses on one specimen supply no independent variance estimate.

## Kim MJ1 | Charge and taper after 240 s

Fit development cells 1–4 only. All-rate calibration uses dynamic steps 12, 16, 20, 24, 28, 32 and 36 plus the four C/20 reference curves. Removing step 32 (2.5C, 8.75 A) retains 3C and tests interpolation. Removing step 36 (3C, 10.5 A) tests extrapolation. We withheld the indicated step across all development cells, both voltage and heat fits and the template. Both test rates were scored in each regime. The empirical mean requires development data at the same rate.

The table reports **added-charge MAE in mAh / taper current MAE in A** across evaluation cells 5–8. Bold test rates were excluded from development. [Per-cell data](cells.csv) give signed and absolute errors, onset times, measured and predicted increments, offsets and alternative endpoints. [Full means](means.csv) also include the exponential 37-mode variant.

| Training | Test | No memory | Electrical | Sphere | Seven modes | BE37 | Same-rate mean |
|---|---|---:|---:|---:|---:|---:|---:|
| All | 2.5C | 13.264 / .3528 | 14.764 / .3943 | 14.983 / .4057 | 14.477 / .3932 | 14.507 / .3938 | 3.242 / .0959 |
| All | 3C | 7.335 / .1441 | 5.950 / .1448 | 5.497 / .1451 | 5.161 / .1482 | 5.153 / .1481 | 7.725 / .0841 |
| Omit 2.5C | **2.5C** | 16.800 / .4424 | 18.588 / .4899 | 18.910 / .5052 | 18.088 / .4850 | 18.125 / .4857 | — |
| Omit 2.5C | 3C | 4.105 / .1345 | 4.516 / .1442 | 4.755 / .1480 | 4.805 / .1534 | 4.815 / .1533 | 7.725 / .0841 |
| Omit 3C | 2.5C | 8.438 / .2211 | 11.286 / .3018 | 12.375 / .3384 | 12.580 / .3449 | 12.603 / .3453 | 3.242 / .0959 |
| Omit 3C | **3C** | 19.715 / .2388 | 13.957 / .1932 | 10.572 / .1708 | 7.978 / .1618 | 7.982 / .1617 | — |

At excluded 2.5C, BE37 loses to the no-memory control on both outcomes for all four cells, reaching the voltage proxy 28–42 s early and underpredicting charge. At excluded 3C it beats that control for every cell. Against seven modes at excluded 3C it loses 0.00462 mAh and gains 0.0000635 A. Both differences are smaller than respective maximum half-step movements of 0.03625 mAh and 0.000168 A. With all rates at 3C the template beats BE37 on mean taper. Its charge error exceeds BE37 on only **one** of four cells despite a larger mean. Omitting one cell can reverse the mean charge ranking.

### What was frozen

We used the pinned 24P quadratic resistance law with identical bounded fits, temperature model and fixed bases. The no-memory model is called `area`. The two-pole electrical control uses 20 and 200 s. The sphere and reduced models use fixed projections. All dynamic models share a prefix offset from the median no-memory residual at 180–240 s. They see 0–240 s inclusive, then solve the 4.2 V constant-current/constant-voltage controller on their own states to 900 s in 1 s steps. The same-rate control instead uses the development mean trajectory relative to its 240 s counter. It can learn a shared controller signature.

[Coefficients](fits.csv.gz), [main trajectories by hash](forecasts.csv.gz) and [all-forecast digest](freeze.csv) were frozen before opening suffixes. All 160 main forecasts agree with and without a randomized dummy suffix. An equivalent resistor-capacitor recurrence reproduces all 24 main BE37 trajectories within 10⁻⁸ in native output units. A memory gain alone cannot identify a grain network.

Charge loss measures the absolute error in counter change from 240 through 900 s. Taper loss integrates absolute current error by trapezoids from the first **measured** voltage ≥4.1995 V to 900 s, including continued predicted constant current. All primary cases have both events. This proxy differs from the controller log. [Paired gains](paired.csv) subtract BE37 loss from each control, resampling four entire cells 10,000 times with replacement using seed 240301. The 2.5th and 97.5th percentiles describe sensitivity within one exposed run. Each cell has its own channel. Cell, channel and shared ambient effects remain confounded.

A stable gain requires a lower percentile above the maximum paired half-step movement, positive means on omitting any one cell and positive means under every applicable challenge. We checked ±0.1 mV shifts, integrated charge, a 2 s observation clock, a 1% current drop, the device log and the calibration changes below. BE37 never passes this test for both outcomes against every control. [Cell omissions](cell_omissions.csv) additionally show excluding 5 and 6 at 2.5C due to **later** counter alerts at 975 and 977 s. Neither alert enters the forecast horizon. This extra two-cell check is descriptive.

### Flagged readings and training support

[Per-case challenges](sensitivity.csv.gz) and [means by training choice](training.csv.gz) retain all outcomes. With 3C excluded, dropping 13 fitted readings in two straight voltage stretches at 2.5C (cell 2 at 265–297 s, cell 3 at 316–348 s) increases BE37 charge MAE from 7.982 to 8.622 mAh. It still beats both sphere and electrical controls on both means. Dropping both voltage blocks alone reverses both rankings. Dropping just their heat contributions leaves both rankings intact.

Removing two entire 2.5C training blocks from both fits reverses both comparisons on both outcomes for pairs 1+3, 1+4, 2+3 and 3+4. This includes the unflagged pair 1+4. The six tests overlap and cannot diagnose an instrument fault. The `references` challenge removes C/20 references 1 and 4. The `trim` challenge also removes dynamic blocks 2+3. No 2.5C block challenge is applicable when that rate is absent. Neither source supplies independent validation of a measured wetting intervention. Removing one dataset leaves only the other test.

## Offline reproduction and sources

From the review root, with `$P` pointing to the local [24P review at 48927df](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/48927dfea110fa1304e17f8770af935e157cba44/results/ml/Checkpoint24/Review_24P_W), run the following commands on a single numerical thread.

~~~powershell
'OMP','OPENBLAS','MKL','BLIS','NUMEXPR' | ForEach-Object {
    Set-Item -Path "Env:${_}_NUM_THREADS" -Value '1'
}
python -B experiment/verify.py
python -B experiment/evidence.py $P
python -B experiment/figure.py
~~~

The [quick check](verify.py) uses only Python 3.11+ and this folder. It checks archive integrity and table arithmetic. The second command re-integrates loaded errors, refits the MJ1 models, verifies the forecast freeze and re-scores all 1,864 cases. It reads [pinned sources](24P.sha256) in place. Preserve exact bytes including line endings. The full replay compares exact coefficient and trajectory digests in the original numerical environment. Modified numerical libraries can change those digests. The [last command](figure.py) compares both rendered files byte for byte, which also depends on fonts and rendering libraries. The tested stack uses Python 3.13.5, NumPy 2.1.3, SciPy 1.15.3 and Matplotlib 3.10.0.

The plan was recorded at 05:24:30 UTC on 31 December 2026 before extraction at 05:24:35 and scoring work at 05:24:39. All attempted cases completed. The original evidence job took 22.65 s wall and 21.33 s sampled CPU with 150.77 MiB sampled peak process memory. A separate read-only replay passed in 30.12 s. The maximum 2327 loaded score difference from 24P was 4.92 × 10⁻¹⁰ mV. MJ1 checks matched 392 original, 240 influence and 24 reference-only cases to within 5 × 10⁻¹¹ in mAh and A. These comparison sets overlap. Only the retained windows are replayable here. Rebuilding the upstream particle trajectories or auditing the entire acquisition requires earlier inputs.

Optional verification of [2327.npz.xz](2327.npz.xz) uses PyArrow 19.0.0, the structured `charge.parquet` with adjacent `charge.json` and `electrode/nominal.npz` in 24O_Reproduce. Set `$Parquet` and `$Nominal` to the two local data files. The archive's 51 arrays matched a second extraction using the [same code](extract.py).

~~~powershell
python -B experiment/extract.py $Parquet $Nominal
~~~

Decompress XZ before reading as NPZ with pickle disabled. For pulses 24–36, pre and load are 3 × N arrays of elapsed seconds, signed Parquet current in A (negate for extraction) and measured V. Zero contains the first rest triplet. Pulse 24 supplies prehistory only. Fixed contains native loaded mV forecasts for 25–36, in order B, RC, area sphere, volume sphere, coupled, 37 modes and Robin. The secant combines the pre-rest voltages and current-derived charge spans in these arrays. The counter reweighting and stress components come from 24P tables. For MJ1 use the 24P data directory for synchronized step clocks and the C/20 grid. Its README documents coefficient ordering and acquisition limits.

Data are adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Yannick Kuhn, Bhawna Rana, Micha Philipp, Christina Schmitt, Roberto Scipioni, Eibar Flores, Dennis Kopljar, Simon Clark, Arnulf Latz and Birger Horstmann released the [2327 structured data](https://doi.org/10.5281/zenodo.15537295) and [raw counters](https://doi.org/10.5281/zenodo.15536952). Dain Kim, Donghae Kim, Jinho Ha, Hyoungbin Seo and Yoon Koo Lee released the [MJ1 data](https://doi.org/10.17632/75dyz5mt6d.1). This review selects windows, derives scores, fits models on development cells and plots comparisons. Original source identities and changes appear in 24P `DATA_PROVENANCE.csv`. No new measurements were made.
