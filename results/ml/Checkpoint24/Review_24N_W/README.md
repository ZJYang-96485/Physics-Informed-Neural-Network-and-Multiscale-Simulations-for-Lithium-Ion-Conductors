# Checkpoint 24N · Does particle transport improve charging predictions?

**The model captured the simulated surface response. Simpler electrical models predicted the measured recovery more accurately.** A second, unfitted calculation reproduced only 0.611 mV of the observed mean 2.209 mV recovery. One reused cathode record cannot identify a texture or wetting effect.

[One-page decision](DECISION.md) · [Report and next experiment](REPORT.md) · [Equations](METHODS.md) · [Poster decision](POSTER_DECISION.md)

| Test | Main comparison | Scope and evidence |
|---|---|---|
| Surface model | 16/16 waveforms and 12/12 recoveries passed, up from 12/16 and 4/12. One earlier doublet still failed. | One simulated D48 particle, two grid placements. [Scores](numerics/paired/summary.csv) · [Historical controls](numerics/regression.csv) |
| Electrode prediction | A one-pole circuit gave 0.263 mV mean absolute error versus 0.983 mV for the fitted 3D template. | 12 chronological interruptions on one electrode. [Findings](electrode/FINDINGS.md) · [Pulse errors](electrode/results/scores/errors.csv) |
| Direct physical calculation | The direct model missed by 1.598 mV versus 1.770 and 1.934 mV for matched spheres. | Prescribed current, equal arm weights, no assigned specimen. [Results](physical/results/summary.csv) · [Precision requirements](physical/results/precision.csv) |
| Cell forecast from 240 s | At 3C, the same-rate mean achieved 7.72 mAh and 0.084 A versus 63.38 mAh and 0.736 A for the area model. | Four development and four previously examined evaluation cells. Both 2.5C intervals include zero. [Findings](cell/FINDINGS.md) · [Paired intervals](cell/scores/paired.csv) |

The separate 5.1532 Ah design requires 3.60724 Ah to go from 10% to 80%. At 10 A the ideal 900 s limit is 2.500 Ah. The existing poster is retained. A [matched electrode experiment](REPORT.md#next-experiment) is the proposed next test.

## Verification

Run `python -B verify_review.py` inside this folder with Python 3.10 or newer. It checks the [file digests](SHA256SUMS.txt), recomputes key paired-case counts and pulse and cell means, and checks the conditional simulation summary. On Windows, extract with Git line endings preserved or use GitHub's ZIP download.

The [full local replay](verification.json) also checked raw records and rebuilt two 48³ direct trajectories. Original data, complete code, large arrays and machine-specific logs remain local. The publication copies adapt links and omit local replay and maintenance instructions. Paths in the analysis lock, receipts and claim register describe the original run. The published CSV score tables preserve their original bytes.

[Source index](sources.csv) · [Data exposure](exposure.csv) · [Domain limits](support.csv) · [Exclusions](exclusions.csv) · [Tensor sensitivity](tensor/README.md)
