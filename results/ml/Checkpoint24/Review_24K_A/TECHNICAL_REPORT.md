# 24K-A | Key findings

## Where the prediction held up

The models used a fixed 120-second decision time. Each program was scored separately on 78 ten-second samples from 130 to 900 seconds. The comparison used the corresponding fast-start historical template and excluded records sharing the test channel. Local forecast receipts preceded scoring. Prior exposure outside the available logs remains unknown.

- **D2Slow.** Ridge reduced mean absolute error by 1.86 mV against the program mean. Omitting any one channel left a gain of 1.03–2.14 mV. Six channels warrant independent replication.
- **D3Slow.** Ridge increased error by 57.03 mV against the nearest early curve. On every channel, the 10 and 30 second voltage residuals were outside the pooled training range. The largest ridge error was 76.13 mV. The ridge-corrected sphere averaged 32.00 mV, still well above the 6.89 mV nearest-curve result.
- **External cells.** After recalibrating at 0.5C on two CALCE cells, ridge lost to the mean on cell 37 and won on cell 38. This does not establish direct transfer from 3C.

The [comparison table](Key_results.csv) reports positive gain when ridge reduces error. The 95% intervals resample paired channel differences 10,000 times and are descriptive for these small groups.

## What voltage alone misses

The sphere missed all ten D3Slow taper events observed by 900 seconds. Two other records had no observed event by then. On the separate 5.1532 Ah reference, the ideal 10 A ceiling delivers 2.50 Ah in 900 seconds. Starting from 10% state of charge, that reaches at most 58.51%.

## Spatial result for follow-up

Across six simulated parent networks, a correction to the coarse concentration-gap prediction reduced mean absolute error from 97.80 to 25.14 mol/m³. The minimum open-minus-blocked projected contrast was +36.32 mol/m³ over two orientations per parent and 49 independent shift combinations per orientation, including numerical allowances.

![24J simulation showing projected changes for one network and paired bounds for all six parents](figures/projection.png)

The measured cells had no matched 3D networks. A separate LCO comparison showed mixed agreement with a single-phase model. The next experiment needs registered geometry and measured wall access under both loading histories. Design ranking remains on hold.

[Decision summary](README.md) · [Sources and attribution](SOURCES.md)
