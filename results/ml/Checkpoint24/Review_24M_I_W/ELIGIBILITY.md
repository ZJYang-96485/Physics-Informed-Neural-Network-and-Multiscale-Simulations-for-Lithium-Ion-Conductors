# Can a measured drive be assigned to D48?

**No physical replay qualified.** The 36 pulses in one charge record and the 12 historical full-cell curves all lack the required assignment. The simulated 900 s runs are the only common drives evaluated. No experimental response entered the Windows fit. The [target register](targets.csv) carries 12 previously exposed targets and the first excluded charge pulse. Matching IDs alone cannot establish physical equivalence.

## From measured current to a local boundary condition

Under the positive-extraction convention, write $I_{\rm term} = I_{\rm side}+I_{\rm cap}+\sum_d a_d V_d j_d$. For a known nonnegative cathode share and a uniform active layer, $j=I_p/(aV)$. Under a separate assumption of no simultaneous opposing currents, $0\le I_p\le I_{\rm term}$ during charge. This bound supplies no unique waveform. Counterflow or storage during relaxation makes even that inequality unjustified. The available records do not resolve those terms. No fitted split was used. The screens below assign the entire positive current to extraction as a conditional stress test.

At the maximum supported current density and minimum supported mean concentration, the ceilings are

$$I_{\max}=\sum_d a_d j_{\max,d} V_d,\qquad Q_{\max,\rm Ah}=\frac{F}{3600}\sum_d V_d(c_{0,d}-c_{\min,d}).$$

Margins are limit minus requirement. The temperature proxy is minus the largest absolute offset of the sensor from 25 °C. An unavailable first crossing is blank when the tested quantity stayed in range. A missing physical assignment stays unknown even when proxy margins are positive. Each arm recomputes wet area and its own density ceiling. The axial and depth allocations remain unknown. The uniform density is only the volume-weighted requirement if the entire particle population uses that same arm. At least one depth must reach it.

## A–C · Harvested electrode

- [A, Kuhn et al. v1.0.0](https://zenodo.org/records/15537295) is a three-electrode coin-cell record with harvested MJ1 NMC working electrode, graphite/SiOx counter and Li reference. Only one charge Parquet member qualifies for ordering by path. `2327` is its original record ID. Independence at the specimen level remains unknown. The discharge member 2321 is outside the requested charge branch. [Member inventory](eligibility/members.csv) records filenames, licenses, sizes, source and metadata digests. The charge file passed the deposited MD5 and independent SHA-256 after a truncated download was recovered with verified byte ranges. Its original bytes remain outside this packet.
- [The extractor](scripts/harvest.py) reads only indices, time in seconds, current in amperes, recorded temperature in °C and command. The full 1,375,794-row chronology contains 76 indexed groups. Each of 36 charge commands starts with a tiny positive instrument reading before negative current. Split the reversal, keep the first sample in prehistory and set zero at the first negative reading. Extraction is minus instrument current. Retain all samples through the following uninterrupted rest. This observed sign change and lack of a supported initial state preclude treating each onset as a fresh equilibrium. [Chronology and hashes](eligibility/GITT_history.csv) give both clocks, left and right charge integrals, and interval means computed by trapezoidal integration. Hash UTF-8 LF bytes of `t0_s,t1_s,I_A` plus rows with each value formatted as `.12g`. This is a measured terminal forcing proxy. No pulse was used to estimate an OCP or transport coefficient.
- [GITT0001](conditions/GITT0001.json) uses command 4 and rest 5. The instrument starts at +2.497 µA, then reverses about 2.00 ms later at source time 10800.57794 s. Peak extraction is 0.501 mA. First rest occurs at 804.241 s, and the complete window lasts 8034.494 s. The sensor spans 25.712–25.907 °C. The [closest timestamps](eligibility/GITT_delays.csv) for relaxation at 2, 10, 30 and 60 s fit inside 900 s. The 120 s observation falls outside. The voltage column was never requested. Across the record, windows last 8034.49–11061.66 s, temperature spans 25.089–25.907 °C and maximum sample spacing is 5.001 s or less. [All 144 arm checks](eligibility/GITT_support.csv) fail physical assignment at time zero. Later horizon crossings are retained. Cropping the rest cannot fix the initial condition.
- [B](https://zenodo.org/records/15537435) derives equilibrium information from related GITT data. Only metadata were reviewed. Using that result to predict its source pulse would be retrospective. [C](https://zenodo.org/records/15496570) supplies a related parameterization, inspected as text. Its 18 mm disk convention, 74 µm thickness and $0.92(1-0.23)$ active fraction imply $1.334\times10^{-8}$ m³. Dividing the 5.26 mAh cm⁻² capacity by this active thickness and F implies a concentration **swing** of 37,438 mol m⁻³. A capacity swing cannot establish the full site density of 63,104 mol m⁻³ or either stoichiometric endpoint. The parameter reference is 298.46 K. Actual disk mass, active loading, depth variation, equilibrium lithium and internal temperature at onset remain unverified. GITT0001 passes conditional peak and charge limits under this proxy. It cannot license transfer of these model conventions to the measured specimen.

## D · Four previously studied MJ1 cells

[Kim et al.](https://doi.org/10.17632/75dyz5mt6d.1) and the pinned 24E export provide four cells at three rates. The 2 s measurement grid yields a first 4.1995 V sample at 584–602 s for 3C and 786–804 s for 2.5C. At 2C all four are censored at 900 s. These are [sampled voltage proxies](eligibility/measured_events.csv). Other cell processes contribute to taper.

[J3](https://doi.org/10.1016/j.est.2023.108396) gives an optimistic volume ceiling of $2(615)(58)(0.071)(1-0.171)$ mm³ = 4.1990 cm³, counting every nonporous solid in two coatings as active. This places v1 at 5.1132 A and 0.63489 Ah under the stated starting condition. The [independent audit](eligibility/historical.csv) reproduces the pilot conversion for every cell, rate, arm and cutoff. Each rate below summarizes the same four cells. Required volumes are means from cumulative charge.

| Rate | Peak by 240 s (A) | Minimum volume at 240 s (cm³) | Minimum volume at 900 s (cm³) | Earliest inventory violation (s) | Sensor through 900 s (°C) |
|---|---:|---:|---:|---:|---:|
| 2C | 7.00 | 3.09 | 11.57 | 328 | 25.63–47.84 |
| 2.5C | 8.75 | 3.86 | 14.27 | 262 | 26.12–56.98 |
| 3C | 10.50 | 4.63 | 15.72 | 218 | 26.02–62.80 |

All 12 already exceed the current limit by 240 s. The 3C inventory fails before the end of the prefix. At 3C at least 51.3% of the peak demand and 73.2% of the 900 s charge would have to be accounted for elsewhere to satisfy these conditional ceilings. These are discrepancies in required support, **not estimates of side reactions**. Assigning more depth layers cannot overcome the summed ceilings. The measured surface temperatures also do not prescribe an interior temperature field.

In the [exposed 3C replay](eligibility/historical_3C_errors.csv), the earlier RC, particle and rate predictors overestimate incremental 240–900 s charge by 99.05, 85.53 and 25.84 mAh on average. Full-window voltage MAE is 42.90, 46.16 and 10.04 mV respectively. This comparison diagnoses earlier errors. There is no new whole-cell holdout here.

## E–F · Other observations

[E](https://doi.org/10.17632/p5vbbytz3x.1) describes 81 MJ1 cells with two distinct preparations and 2C, 10 s pulses followed by 1200 s rest. Under the nominal 3.5 Ah convention the conditional 7 A peak and 1210 s duration already exceed support. Polarity, prior history, thermal state and active geometry would require raw evidence. The metadata screen is one protocol, with no subject-level inference. [F](https://doi.org/10.17863/CAM.89944) illustrates optical contrast during loading and rest. It cannot assign D48 orientation, wetting or lithium concentration. No additional documented lower-rate candidate with a complete verified assignment was identified among these sources.

## Physical requirements for the next comparison

The distinct 5.1532 Ah design objective requires 3.60724 Ah or 14.429 A average to move from 10% to 80% in 900 s at ideal efficiency. A 10 A cap reaches at most 58.51% from that start. The MJ1 and numerical layer have different capacities. Full-pulse use of A would require an independently calibrated material, state and temperature law, complete prehistory, support beyond 11,062 s and a fresh direct benchmark. A shorter controlled pulse and rest on a single registered specimen is a more direct test. Keep the held cathode potential private until the predictions, sphere and area controls are frozen.
