# 24K-A | Charging history changes the forecast

**Retest ridge on D2Slow only.** With two minutes of voltage data, ridge beat the strongest simple forecast on all six D2Slow channels. It lost on every D3Slow channel.

[One-page decision](24K_A_Decision.pdf) · [Key findings](TECHNICAL_REPORT.md) · [Comparison table](Key_results.csv) · [Sources](SOURCES.md)

| First 3C charge after a slow block | Ridge MAE | Best simple forecast | Ridge wins |
|---|---:|---:|---:|
| D2Slow · VTC6 | **3.04 mV** | Mean 4.89 mV | 6/6 |
| D3Slow · 25R | 63.93 mV | **Nearest prefix 6.89 mV** | 0/12 |

All 18 records qualified. The score averages absolute voltage error from 130 to 900 seconds, giving each test channel equal weight. These public-data comparisons are retrospective. Channel labels cannot establish independent cell identities.

![Jeong v1 voltage errors for six D2Slow and twelve D3Slow channels](figures/channels.png)

All six D2Slow ridge forecasts exceeded 4.2 V at some point, by up to 7.04 mV. The results support a fresh replication on D2Slow. They do not justify a charging recommendation or a ranking of cathode designs.
