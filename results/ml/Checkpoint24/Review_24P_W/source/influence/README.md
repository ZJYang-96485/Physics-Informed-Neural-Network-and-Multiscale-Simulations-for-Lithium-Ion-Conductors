# Does the ranking depend on two straight voltage segments?

[Figure](influence.pdf) · [Raw and processed rows](../mj1/tables/matched.csv.gz) · [Design](PLAN.md) · [Code](diagnose.py) · [Scores](tables/summary.csv) · [Cell predictions and errors](tables/cases.csv.gz) · [Coefficients](tables/coefficients.json.gz)

**The 13 flagged readings used in the voltage fit affect absolute error. Their omission leaves the ranking against both controls intact.** Removing the two full steps reverses it. The same reversal occurs after removing the other pair of steps, which had no midpoint flag. This post hoc comparison tests a specific link between the alerts and the ranking. It cannot determine whether any reading was interpolated.

## Figure 5. Training coverage changes the apparent value of transport memory

**a.** At 2.5C, cells 2 and 3 each show a 32 s stretch with the same 0.4 mV change at each 1 s sample. The voltage fit uses every fifth second. Open symbols are the seven and six affected training observations. The number of voltage-fit rows is 4,320. Each run is one straight stretch even though overlapping parity checks flag it twice.

**b–c.** For the 3C test, subtract the 37-mode model's mean absolute error from each control's mean absolute error. Positive differences favor the 37-mode model. Circles and diamonds represent the sphere and two-timescale electrical control. A line joins two comparisons under the same training choice. The four test cells 5–8 have equal weight and are shared across every row. Panel b scores added charge over 240–900 s. Panel c scores current from the measured voltage threshold to 900 s. The table uses A and the figure displays mA. Individual residuals retain the prediction-minus-record sign. The connecting lines indicate paired comparisons, with no interpretation as confidence limits.

All fits exclude 3C, use the quadratic law and retain the C/20 curves of cells 1–4. Controllers observe only the first 240 s of the test cell. In the figure, “13 voltages” drops those rows only from the voltage regression. “Heat” drops the indicated 2.5C steps from thermal calibration only. “Voltage” removes both 2.5C voltage blocks only. “Both” removes those same cells' 2.5C steps from both objectives. The cells still contribute at other rates. Masking a voltage objective leaves the history of current and all other states intact. Every case recomputes the shared offset using its own area fit.

| Omission | BE37 charge MAE (mAh) | Sphere gain (mAh) | Electrical gain (mAh) | Sphere gain (mA) | Electrical gain (mA) |
|---|---:|---:|---:|---:|---:|
| None | 7.982 | +2.590 | +5.974 | +9.10 | +31.52 |
| 13 flagged voltages | 8.622 | +2.606 | +5.863 | +10.10 | +32.61 |
| 90 thermal rows, cells 2 and 3 | 9.077 | +2.579 | +5.912 | +10.94 | +35.51 |
| 360 voltage rows, cells 2 and 3 | 6.538 | −2.228 | −2.409 | −14.89 | −18.21 |
| Both fits, cells 2 and 3 | 5.467 | −1.370 | −1.330 | −13.08 | −15.30 |
| Both fits, cells 1 and 4 | 5.639 | −1.625 | −1.516 | −13.45 | −18.23 |

Whole voltage-block omission is sufficient for reversal on these data. Thermal omission alone is insufficient. Of six possible paired 2.5C omissions from both fits, four yield negative gains against both controls on both outcomes. The exceptions are cells 1 + 2, which preserve the original signs, and cells 2 + 4, with mixed signs. Omitting cells 3 + 4 increases BE37 charge error to 14.736 mAh. Every pair leaves just two training examples at the fastest included rate. These are overlapping perturbations of one training set. The six comparisons do not estimate the frequency of a fault or the probability of generalization.

The model remains sensitive to calibration composition, including data outside the flagged readings. A common temperature bias, timing change, state dependence or other channel effect could still enter the fitted law. The seven-mode kernel also stays close to BE37. The analysis supplies no unique identification of a grain-scale mechanism.

## Replay

Run `python -B source/influence/diagnose.py` at the package root. It first reproduces all six no-omission voltage coefficient vectors and the two-block voltage omission, then checks 48 earlier scores and 240 model-by-cell forecasts across ten settings. Run `python -B source/influence/plot.py output.pdf` to regenerate the plot. [Model equations, feature ordering and bounds](../../mj1/README.md) and the [first crossed test](../../mj1/explore/README.md) document the shared model, thermal calculation and reference exclusions. The current cases report predictions through signed errors and observed targets from [the primary table](../../mj1/scores/primary.csv.gz). No additional specimens or independent acquisitions entered this comparison.
