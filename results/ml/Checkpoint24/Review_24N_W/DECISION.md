# 24N • Can simulated lithium transport improve charging predictions?

**Keep the surface model for the specified D48 tests. Hold any experimental claim about its 3D mechanism. Keep the existing poster.** All measurements here were reanalyzed from previously studied records.

| Decision | Evidence and strongest limitation |
|---|---|
| Is the simulated surface response accurate? **Yes, within the four specified drives.** | On one synthetic particle, the new reduction passed 16/16 waveforms and 12/12 recovery tests at both placements. The old model passed 12/16 and 4/12. One historical doublet still missed the 10% threshold at 10.48%. |
| Is the measured cathode feature predictable? **Partly, within this record.** | On 12 chronological rests from one electrode, a one-pole circuit had 0.263 mV mean absolute error for the 2–120 s drop. Two poles gave 0.263 mV for the centered curve. The 3D template gave 0.983 and 0.762 mV. It did better than the circuits on two high-current pulses, then overpredicted all ten lower-current drops. |
| Can the 3D contribution be identified? **No.** | Direct 3D replay reduced endpoint error to 1.598 mV from 1.770 and 1.934 mV for two matched spheres. It still accounted for only 0.611 of 2.209 mV mean drop. No measured specimen had independently assigned orientations and wetting. |
| Does a free cell forecast improve? **At 3C, an empirical control helps.** | Four previously examined cells scored from 240 to 900 s. A mean trajectory from four other cells at that rate gave 7.72 mAh and 0.084 A versus 63.38 mAh and 0.736 A for the new area model. The simulated memory gain collapsed to zero. The advantage at 2.5C was inconclusive. |
| Is the design feasible? **No under 10 A.** | The ideal ceiling is 2.500 Ah in 900 s. The required 3.60724 Ah needs at least 14.429 A on average. From 10% this ceiling reaches only 58.51% of the specified 5.1532 Ah. |

**Next experiment.** Check whether a matched cathode pair can resolve the predicted orientation contrast at fixed wetting. Target ≤5 µV per reading and ≤5 ms synchronization under the stated slope bound. Reserve new electrodes for independent testing. [Derivation and limits](REPORT.md#next-experiment) · [Methods](METHODS.md) · [Review checks](README.md#verification) · [Poster decision](POSTER_DECISION.md)
