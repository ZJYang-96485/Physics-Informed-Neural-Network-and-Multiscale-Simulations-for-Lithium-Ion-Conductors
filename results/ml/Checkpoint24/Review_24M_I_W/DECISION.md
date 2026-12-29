# What changes at the reacting surface?

**24M-I   /   Windows numerical validation**

Wetting an internal wall weakened the simulated effect of grain orientation. The reduced model captured that change over 900 seconds. Short transients and local flux still failed qualification.

| Outcome | Decision | Evidence |
|---|---|---|
| Surface lag | 8 of 8 passed | Worst guarded error was 4.13% against 48³ and 3.71% against 64³. |
| 24 s pulse pair | 0 of 8 per model | The original and refitted models missed the 10% limit. |
| Native flux | 0 of 24 resolved | At 96³, median raw vector error was 18.51%. |
| Experiment | No match | 36 pulses and 12 historical cell curves lacked support. |

## 01   Why surface lithium matters

Four MJ1 cells reached the voltage-limit proxy at 584 to 602 s under 3C charge. To investigate one possible contribution to current taper, we tested the lag between bulk and reacting-surface lithium concentrations. F and R are two grain-axis assignments on the same simulated solid.

## 02   What the wall changes

At fixed charge, the F minus R surface lag at 900 s changed from -87.3 to -31.7 mol/m³ when the slot opened. The direct change was +55.6 mol/m³ across two mesh placements. The numerical range was 52.8 to 58.3. The reduced model gave +53.0. This is one simulated nine-grain particle.

## 03   Why the history matters

At 240 s the two schedules had removed identical amounts of lithium. The schedule ending in a 120 s rest left the surface 366 to 578 mol/m³ closer to the bulk. Local currents during rest can cancel at the particle boundary. The model conserves inventory but cannot locate those currents reliably.

## 04   Why to keep the poster

On six previously studied networks, ridge cut mean curve error from 5.71% to 3.47%. Its error in the orientation difference rose from 3.26 to 4.83 mol/m³. The paired interval for that increase includes zero. Evaluate the design comparison directly. Keep panels c through e.

## 05   The missing measurement

The full-cell 3C records exceeded the assumed particle inventory limit by 218 s. The harvested pulses lack verified preparation and loading. Windows reproduced the numerical interface. Joint Mac review is pending. The evidence does not establish a measured taper forecast.

## One next experiment

Reserve a pulse and rest on one indexed cathode with measured wetting, active loading, equilibrium state, temperature, reference potential and registered lithium imaging. Freeze predictions before revealing the response.

[Full assessment](REPORT.md) · [Equations](METHODS.md) · [Eligibility](ELIGIBILITY.md) · [Reproduce](REPLAY.md) · [Evidence register](checks.csv)
