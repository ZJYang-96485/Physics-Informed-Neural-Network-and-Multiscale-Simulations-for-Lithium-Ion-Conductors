# Additional tests and their limits

## A short pulse probes a different part of the voltage response

The [Kim, An and Choi deposit](https://doi.org/10.17632/p5vbbytz3x.1) includes 81 MJ1 identifiers at 25 °C, with 17 nominal SOC steps per preparation. The public protocol specifies a 10 s pulse at 2C following rest, then 20 min of relaxation. The raw zip was downloaded after the extra forecast lock. The source SHA-256 starts 3abb6b58. Its retention table has six diagnostic periods. Treat F as the presumed first period and D as a separate repeat for the same IDs. The file structure supports this ordering, but an explicit F-to-D specimen ledger was unavailable. No cell count was added to the main charge cohort.

The baseline model has no instantaneous resistance contribution after interruption. For a 7 A pulse of duration 10 s with initially zero incremental polarization, its predicted recovery magnitude in mV is

$$
r(t)=1000 R_p (7\,\mathrm A)\sum_j w_j(1-e^{-10/\tau_j})(1-e^{-t/\tau_j}).
$$

A flat response predicts zero. For nonzero reference time $a$, use $r(t)-r(a)$ and compare with $1000|V(t)-V(a)|$. No test-derived impedance or multiplier was used. A preceding charge-memory sensitivity applies ideal 2.5% increments at each preparation rate and the declared rest, assuming the same polarity for this alternative only. The pulse-only prediction is sign symmetric. Each error averages the 17 magnitudes within a cell, then sample times, then cells. This compares voltage magnitudes. It does not establish a discharge or charge polarity, reconstruct a current waveform, or identify a local electrode.

For the 0.1C preparation the 600 s timestamp occurs twice. In F the median transition into that second row is −288.78 mV, then the first two seconds rebound by 251.15 mV. The next two seconds change by only 5.74 mV. Treating the second 600 s row as unloaded is inconsistent with a slow-relaxation model. We preserve that raw comparison as a failed alignment. The 2 s and 10 s reference times use differences between fixed forecasts. These sensitivity windows were defined after inspecting the layout and the first trace. The second-preparation program has another 600 values without its own time column. Two-second spacing is inferred there.

| F series after 0.1C preparation | 10 s | 60 s | 300 s | 600 s | 1200 s |
|---|---:|---:|---:|---:|---:|
| Mean absolute change from 2 s (mV) | 12.58 | 25.37 | 30.07 | 30.25 | 30.04 |
| Frozen particle response (mV) | 1.42 | 3.88 | 5.55 | 5.93 | 6.17 |

Across those times the particle MAE was 21.07 mV, compared with 25.46 mV for one RC. The difference is almost deterministic because both models underpredict the observed amplitude in the same direction and share the same program across cells. A narrow leave-one-out range is not strong evidence of a better mechanism. The useful finding is the missing recovery amplitude. An electrode-resolved pulse and rest test at matched SOC and recorded temperature would help separate reference voltage, hysteresis and polarization. A ten-second pulse cannot answer the 900 s taper question.

## A boundary condition can dominate a transverse conductance measurement

The axial caps cross a flat face of the particle. On the rounded transverse exterior the legacy rule uses only the most extreme voxel layer. From 64³ to 96³ the projected contact on the negative intact side falls from 4.00 to 1.33 µm². Refining the mesh changes the area that drives the solution. All 16 original transverse cases fail the 5% rule. No change to a regression method can repair the definition of that test.

An additional calculation fixed a 1 µm-wide projected band across x. For loading in y, select exterior y-normal faces within |z| < 0.5 µm, beyond 1.7 µm in the signed loading direction. Interchange y and z for the second direction. The slot remains insulated. Use the same normalized unit potential difference, and keep the positive and negative projected areas separately. Slots can remove contact area. A fixed physical strip and a shrinking extreme layer solve different boundary-value problems.

Nine of 16 strip calculations met 5% on 64³–96³. All 16 met it on 96³–128³, with maximum movement below 0.7%. The follow-up was motivated by measured failures. It is a conditional numerical diagnostic. No comparable electrode contact has yet been measured. The two transverse values, measured with restricted contacts, are geometry- and boundary-dependent conductances. They are not entries of a homogenized intrinsic material diffusivity tensor.

We refitted the same regression forms using only D01–08R under the new contact definition. No architecture or hyperparameter changed. The new reference results already existed when that secondary question was specified. Against 128³, mean normalized absolute errors were 0.08490 for the orientation control, 0.00611 for 32³ and 0.00237 for the ridge correction. Of eight transverse ratios, two meet 95% at their point estimates. The ridge and coarse controls made zero false acceptances or rejections, while the orientation control rejected both point-estimate positives. One envelope crosses 95%. These are repeated configurations of two parents. The small count and after-the-fact choice of boundary condition preclude a stand-alone classifier claim.

On unchanged axial contacts, successive conservative lower estimates for D18F were approximately 94.41%, 94.94% and 94.9914%. The last still straddles the rule. The 128³–160³ point ratios span 95.29–96.93% with no reference negatives. Point-estimate success on this subset tells little about false-acceptance risk.

## Particle size changes the leverage of access

For the complete D17R trio, scaling the entire particle from 4 to 2 µm changes the opening from 0.25 to 0.125 µm. At the same 10 A, the open-minus-blocked voltage benefit at 900 s decreased from 23.37 to 6.19 mV and the time saved to modeled 80% fell from 25.54 to 2.04 s. At 2 µm the modeled temperature approached 49.81 °C. All 12 smaller-particle runs remained within R02. No additional high-current test is implied. The closure keeps dimensionless contact coefficients fixed and changes both specific area and diffusion time. This is a scale sensitivity, with no independent experimental replication or fixed dimensional interface calibration.
