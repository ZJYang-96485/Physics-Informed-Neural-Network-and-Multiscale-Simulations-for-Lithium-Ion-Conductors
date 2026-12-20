# What the measurements can test

## Independent scope and eligibility

The [Kim and Choi archive, version 2](https://doi.org/10.17632/h2y7mj4kt7.2) reports 72 sequence and eight highly dynamic MJ1 cells. The [associated study](https://doi.org/10.1039/D4EE04787G) describes a 35% SOC fast-charge window and 25 °C conditions. We verified the local 24G ZIP by SHA-256. The recorded steps are partial. The earlier timing scan found 12,000 high-rate steps across the 80 files. The maximum was 638.2 s. There is no continuous 900 s high-rate record through a verified CC–CV transition. Versions are one study. We can identify 80 distinct file records. Batch and serial-number linkage to earlier Kim programs is unconfirmed. Treat the program groups separately and do not claim 80 independently verified holdouts.

The 24G screening code and the initial 24H pass select on inputs. No held voltage column was used to train or select the predictions in this workflow. This audit cannot establish a universal absence of prior access or physical reuse. The transfer templates are from the separate 24F 2C forecasts whose electrochemical development used earlier IDs 1–4. We preserved the original strict screen. An inactive entry at t = 0 and 10 s active sampling prevented strict full-origin scoring. We locked the narrower [diagnostic protocol](../protocol/diagnostic.json) before opening outcomes. The input-only [eligibility list](../results/Diagnostic_inputs.csv) specifies the first continuous positive 6.9–7.1 A segment through 300 s per file. All 80 had samples at 10, 20, …, 300 s, with selected steps ending at 576.05–577.65 s. No records were censored before 300 s. The initial 10 s has no active voltage observation. No steps were joined.

The immediately preceding recorded step was a discharge for every selected segment. Estimated prior throughput spans 14.86–1,286.47 Ah using the local clock and observed samples. Prior net charge is not an SOC initialization. Preparation, current commands, controller transitions, per-cell capacity, starting SOC, thermal trajectory, cutoff and polarization state at this window are insufficiently established. [The input audit](../results/Diagnostic_inputs.csv) preserves the basis of these exclusions. All 80 remain unscored for absolute voltage. No measured temperature trace is asserted. The model temperatures are available in the [curve table](../results/Partial_traces.csv.gz).

## Forced-current voltage change

The prespecified prediction is a charge-coordinate replay. The measured input is almost exactly 7 A. We integrate the active samples as right-held intervals, including the initial interval for charge only. For each available model use the fixed 2C template $V_m(Q)$ and starting offsets $d=0,0.7,1.4$ Ah. This approximation shifts along a precomputed curve. It cannot reconstruct polarization from arbitrary past cycling.

$$
Q_k=\sum_{j=1}^k I_j\Delta t_j/3600,\quad
\widehat{\Delta V}_k=1000[V_m(Q_k+d)-V_m(Q_1+d)].
$$

The observation is $1000[V(t_k)-V(10\ {\rm s})]$ mV. Signed error is forecast minus observation. We integrate signed or absolute error by trapezoids over [10,100] and [10,300] s, divide by 90 or 290 s, then average once per file within program. The independent [forecast hash](../protocol/voltage_issue.json) predates the voltage extraction. The data carry no absolute voltage prediction and no physical current-control validation. See [all conditional predictions](../results/Delta_issued.csv) and [per-record errors](../results/Change_errors.csv).

| Program | Model | MAE through 100 s | Bias through 100 s | MAE through 300 s | Bias through 300 s |
|---|---|---:|---:|---:|---:|
| Sequence | Particle | 19.67 | +10.13 | 22.99 | −10.72 |
| Sequence | Empirical | 44.08 | +42.48 | 29.37 | +9.50 |
| Dynamic | Particle | 20.50 | +19.72 | 14.96 | +1.74 |
| Dynamic | Empirical | 52.07 | +52.07 | 26.20 | +21.96 |

All values are in mV at the nominal zero offset. Both methods are sensitive to inventory. For example, the dynamic particle MAE rises from 14.96 to 166.35 mV at the predeclared 0.7 Ah shift. An apparent advantage at one assumed starting point cannot establish model superiority. The archive data are CC BY 4.0. Derived tables select intervals, normalize voltage to the first active sample and add numerical predictions. [License](https://creativecommons.org/licenses/by/4.0/).

## Retrospective checks and measurement gap

The four earlier [MJ1 initial charge records](https://doi.org/10.17632/75dyz5mt6d.1), IDs 5–8 at 3C, remain retrospective. Crossing 4.1995 V is distinct from a controller switch. Using the same four IDs, the common CV window starts at the latest measured or six-model crossing and ends at the earliest trace end. Mean coverage is 75.6%. The [recomputed scores](../results/Current_summary.csv) agree byte for byte with 24G. Particle and empirical MAEs are 0.196 and 0.360 A on this window. Truncating the common interval at 900 s leaves only 7.2% mean CV coverage and reverses the ordering to 0.942 and 0.418 A. The particle transition-time MAE is 85.75 s versus 16.25 s. The crossover prevents a single unqualified preference.

The [Xu line](https://doi.org/10.17863/CAM.89944) retains the frozen 24E optical observation operator, subtraction direction, projected sampling, blur, timing, center and edge masks with sensitivity variants. At 35 min the observed edge minus center is −0.03546 in source units and the NMR-based projected response is +0.00534. The terminal sign is wrong. A projected concentration signal alone does not identify three flux components. No orientation-resolved second particle was admitted.

The [24G evidence table](../results/Evidence.csv) includes other rates, electrode-only measurements, microscopy and unverified transitions. The new [metadata scan](../results/Source_screen.csv) has 141 hits and 140 distinct DOIs, with 16 new hits relative to that search baseline. The neutron records concern a different chemistry, and the ESRF records include metal interfaces, phase or damage studies without verified co-registered orientation and lithium response under the required forcing. For [Merryweather et al., Cambridge](https://doi.org/10.17863/CAM.70023) we downloaded and inventoried both figure archives, including optical and voltage data. See [file verification](../results/Cambridge_files.csv). These data are useful for optical context. We did not verify a common indexed 3D geometry, quantitative response calibration, projection and blur model, current, temperature and timing for a second eligible test. This is an eligibility finding within the reviewed sources, not a claim of global unavailability.

The reference cell is a different 5.153198326 Ah model. All [57 archived controls](../results/All_57.csv) stay inside the recorded 0.35–3 M salt and 0–50 °C operating limits with current error below 1 mA. Earlier 16 A runs first left support at 1 s. We exclude later unsupported states. At 10 A, 900 s supplies at most 2.5000 Ah versus 3.60724 Ah required from 10% to 80%. The ideal SOC ceiling is 58.5136% and the minimum time is 1,298.61 s before any taper. Opening a slot cannot change this charge balance.
