# Checkpoint 24D | Does an oriented particle opening help a full cell charge faster?

**The opening shortened the modeled time to 80% when connected pore space was preserved. That advantage did not establish an 80% charge in 15 minutes.** The fastest of eight primary open cases reached **71.2017%** by 900 s. It was **8.7983 percentage points, 0.45339 Ah and 270.30 s** short. Its predicted cell temperature was already 75.59 °C and the transport properties were extrapolated. No design is ready for an operating recommendation.

[One-page brief](../START_HERE.pdf) · [Group meeting slide](../figures/12_Group_meeting.pdf) · [Figure guide](Figures.md) · [Offline viewer](../Flux_viewer.html) · [Experiment proposal](Experiment.pdf)

## Five decisions

| Decision | Verdict | Basis |
| --- | --- | --- |
| Numerical qualification | **Pass for the tested computations** | All 232 matched-clock comparisons passed. Six primary early vector tests failed. Separate finer meshes qualified all 30 requested event–depth–mask combinations on D13R. |
| Measured curve prediction | **Unresolved** | Four independent held cells challenged three new rates. A rate-aware baseline was better for switching and accepted charge. The particle model was better for taper current. The physical cell model has no independently established MJ1 correspondence. |
| Matched geometry effect | **Unresolved across packing and physical conditions** | The nominal time saving is resolved in 8/8 open–intact pairs. Only D16R has a resolved 900 s SOC gain. The full pore penalty reverses the CC timing shift in every nominal pair. Usable physical loading remains unmeasured. |
| Conditional 80% crossing | **Pass for the numerical sensitivity only** | Three pairs separate on the reconstructed liquid law after numerical margins. D13R and D15R also pass the area-independent solid and axial gates. D14R fails axial retention. All three exceed the supported property envelope. The primary branch fails in every pair. |
| Experimentally confirmed performance | **Unresolved** | No registered comparison combines independently known initial SOC, usable capacity, wetting, time-resolved control and verified operating limits. There is no confirmed 80% result attributable to the opening. |

**Strongest counterexample.** With the alternative liquid law D13R reached 80.99% open and 79.06% intact. Its open lower bound was 80.47% and upper arrival time was 882.27 s. However, the open negative electrode crossed the conservative salt limit at 25.74 s. Doubling the heat-loss coefficient reduced the open result to 79.21%. For D16F both intact and open variants passed numerically with the alternative liquid law. The opening cannot receive credit for enabling that crossing.

## What the original senior-design objectives received

| Project link | Implemented evidence | Interpretation |
| --- | --- | --- |
| Å-scale energetics and nm-scale motion | The [provenance table](../results/Physical_provenance.csv) separates the 0.66338 eV LiCoO₂ pathway from a trajectory with no persistent hops in 80 ps. | Neither determines an NMC811 diffusion coefficient. |
| µm-scale morphology | Prior dimensionless LiFePO₄ phase-field sensitivity, one EBSD specimen, one independent cathode CT stack and new oriented Voronoi networks. | No calibrated geometry map from the earlier phase field to NMC811 was established. The phase-field numbers remain provenance only. |
| Predict unseen oriented structures | Parent-held directional conductance at 96³, with orientation, 32³ and residual-ridge comparisons. | [Prediction improved](Prediction.md) but the coarse ratio was a better screening variable. |
| Design and return verified labels | A shared pool, equal-cost GP, ridge and random choices, fresh paired verification, one refit and a held four-network shortlist. | The feedback criterion was axial retention. Coupled charging supplied a second evaluation. A full-cell optimization advantage remains undemonstrated. |
| Return to physics and experiments | Matched trios, conservative layer response, property censoring, direct local replays, and new high-rate forecasts. | No single specimen connects the cell, crystallography, wetting and measured high-rate curves. |

## 1. What was tested without using new outcomes for fitting

The [prospective protocol](../Protocol.md) and [split records](../locks/shortlist.json) identify the datasets and geometry seeds. P13–14 are regression cases. D13–16 are new networks. Each D network has two primary crystal assignments, random (R) and radial fast planes (F). The matched S permutations test spatial placement. The four networks are the independent units. Sensor traces, simulations, time points and meshes are repeated observations. Parameter uncertainty, deterministic numerical bounds and experimental sampling error are kept distinct.

**Measured curves.** On [Kim et al. v1](https://doi.org/10.17632/75dyz5mt6d.1), forecasts made from cells 1–4 at up to 1.5C were frozen before the high-rate study. For cells 5–8 at 2, 2.5 and 3C, absolute switch-time error was 11.17 s for rate extrapolation versus 75.50 s for the particle-based model. Corresponding charge errors were 10.03 and 37.27 mAh at 900 s. The latter predicted taper currents more accurately, 0.167 versus 0.336 A. The separately frozen same-program median reached 10.17 s and 3.69 mAh. All 12 steps ended at the one-hour cap. These data cannot assign experimental SOC. See the [measured report](Experimental_evidence.md) for trace support, uncertainty, temperature, current replay and the missing MJ1 DFN inputs.

**Structure.** The [CT and optical audit](Structure.md) shows how a one-voxel mask change can move mean apparent relative diffusion from 0.108 to 0.194 across regions within one specimen. CT intensity cannot establish which surfaces exchange lithium. Prior optical data were reused for replication and the original sign failure was retained. No fresh registered optical validation was available.

**Prediction and selection.** Held directional MAE fell from 0.0391 to 0.0144 in R and from 0.0468 to 0.0121 in F after ridge correction. But the ratio from two separate predictions accepted D14R and D15F incorrectly. Common coarse errors canceled in the matched ratio. [Figure 13](../figures/13_Conductance_screen.pdf) shows why a better point predictor can make a poorer design decision. With one additional fine pair per acquisition rule all three rules found a feasible example. There is no evidence for a GP policy advantage.

## 2. Why the nominal gain is small at the deadline

The [original baseline](Numerics.md) was reproduced before changing the electrolyte law. Use the same integrated M50 model for all primary contrasts. At 10% initial SOC the 5.1531983 Ah window requires **3.60724 Ah**. A continuous 16 A request would deliver 4.000 Ah. Only 0.39276 Ah can be lost to taper. D16F accepted 3.15385 Ah and lost 0.84615 Ah to taper. D16F is the best nominal opening among the prespecified eight. Its intact twin already reached 70.62%.

| D13R example | 4.2 V event (s) | Charge at 900 s (Ah) | SOC (%) | Time to 80% (s) | Temperature at 900 s (°C) | Energy to 900 s (Wh) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Intact | 325.10 | 3.08115 | 69.791 | 1,243.13 | 70.86 | 12.638 |
| Blocked opening | 327.36 | 3.08672 | 69.899 | 1,237.75 | 71.17 | 12.657 |
| Accessible opening | 344.35 | 3.12976 | 70.734 | 1,195.20 | 73.85 | 12.803 |
| Accessible, full pore penalty | 315.33 | 3.07972 | 69.763 | 1,227.45 | 74.82 | 12.625 |

At 100 s the three unpenalized cases had the same 3.474 V bulk open-circuit voltage. Opening the blocked wall reduced total polarization from 467.88 to 450.31 mV. Across the eight new cases the open-minus-blocked voltage shifts were −17.57 to −9.00 mV. The common CC interval contributes zero to the charge difference. During the split-controller interval D13R gained 3.29 mAh. On common CV it gained a further 45.32 mAh. Across all eight cases, split-control gains were 1.25–3.95 mAh and common-CV gains 25.39–53.08 mAh. The largest difference between the segmented integrals and paired solver capacities was 0.0053 mAh or less over the entire comparison table. See [events](../results/Events.csv), [integrated differences](../results/Pairs.csv) and [Figure 8](../figures/08_Matched_curves.pdf).

The baseline open twins saved 26.53–56.70 s to 80% and closed 5.41–10.38% of the original intact deficit nominally. D13R closed 9.24%, with a numerical bounds range from −0.91% to 18.40%. D16R gained 1.107 SOC points with bounds of 0.066 to 2.147. The other seven intervals included zero. This is a deterministic resolution test. Four networks do not support a claim of statistical superiority.

## 3. Why packing and texture change the result

The narrow cut preserves 96.71% of the active solid and the 0.50 µm cut preserves only 93.46%. Reject the latter before compensation. With particle count and thickness fixed, the narrow cut reduces modeled areal capacity from 5.018 to 4.853 mAh/cm². Replacing the mass requires 1.034 times as many particles or a thickness change from 75.6 to 78.17 µm at unchanged count density. Nominal area is 0.1027 m². The illustrative 4.8 g/cm³ density gives 24.13 mg/cm² restored versus 23.34 mg/cm² unreplaced. The total solid-site capacities are 5.83 and 8.73 Ah for negative and positive electrodes. Their full-site ratio 0.667 differs from the 1:1 modeled usable window set by stoichiometry. The archived positive volume fractions leave no explicit binder fraction. [Volume alternatives](../results/Volume_and_balance.csv) close the accounting with isolated and connected voids and retain the separate 3% binder scenario.

For the nominal 0.25 µm cut, changing the fraction of inaccessible recovered pore space from zero to one reduces effective through-plane porosity from 33.50% to 31.24%. The primary cell calculation changes the transport multiplier while retaining nominal electrolyte storage. This approximation cannot validate real pore filling or equal usable capacity. [Figure 9](../figures/09_Access_and_packing.pdf) shows all tested fractions, including the finite-supply control.

* Opening the wall lengthened CC by an average 19.23 s in R and 12.82 s in F before the penalty. With the full penalty it shortened CC by 9.58 and 16.70 s respectively. The nominal reversal in three of four F cases occurred between 0.25 and 0.50. Three of four R cases switched between 0.50 and 0.75. The fourth R case switched above 0.75. Four networks cannot establish a universal texture shift.
* After the numerical bounds, only four of eight contrasts have a resolved positive CC change at one end and a resolved negative change at the other. Their supported brackets cover the entire tested range. [The bracket table](../results/Sign_intervals.csv) preserves all zero crossings without monotone fitting. Under the full penalty, the mean SOC change is near zero in R and negative in F. No full-penalty SOC change clears the paired bound. Three R cases retain a resolved time saving despite earlier taper.
* D13R at partial mouth contact reached 69.93%. Weak exchange over the full wall gave 70.55% and finite supply 70.66%, versus 70.73% with full contact. At 32³, varying normal resistance from 0.015 to 0.15 gave nominal savings of 47.91 to 52.61 s. The intact 2 µm scale sensitivity reached 71.66%, exceeding the narrow opening under the same nominal inventory. It rescales diffusion time and area with the same dimensionless kernel. It is a separate unqualified comparison.
* [The 3D audit](Fields.md) shows reduced local depletion together with increased through-electrode spread. The early 64³–96³ mesh failures were preserved. Limiting the surface to faces shared by both twins retained the sign at each depth. This is evidence for the mechanism in the numerical model.

Only six of the eight primary contrasts clear both particle gates. In [the scenario order](../results/Screening_order.csv) D16F has the largest lower SOC bound across the five packing settings at 69.67%, with worst upper arrival time 1,208.78 s. This order is a sensitivity comparison on repeated synthetic structures. No design passes the required combination of observed loading, support and robustness. **Zero of five recommendation positions are filled.**

## 4. Why a favorable numerical crossing is insufficient

The historical [Nyman law](https://doi.org/10.1016/j.electacta.2008.04.023) is a 25 °C concentration relationship. Lumped heating leaves the strict temperature condition immediately. For the open D13R trajectory the concentration-only lower limit was crossed at 23.73 s on the negative side, 1.33 µm from its collector. The run minimum was 0.000717 M at 346.35 s. It is separate from the 73.85 °C temperature **at** 900 s. The raw state remains below the solver's 0.010 M property-argument floor for part of the run.

The alternative uses [Landesfeind and Gasteiger](https://doi.org/10.1149/2.0571912jes). We checked concentration and temperature component by component. Printed coefficient rounding materially changed the transference number. Using the rounded coefficients gave 80.47% for D13R open versus 80.99% for the reconstructed plotted fit. [The methods](Methods.md) specify the withheld anchors and the conservative common envelope. For this case, salt crossed 0.35 M after 25.74 s and temperature passed 50 °C at 309.92 s. The combined unsupported fraction integrated over nodes and time through 900 s was 66.58%. The other open cases exited just as early. Reject extrapolated states as support for the deadline.

[Figure 14](../figures/14_Rate_limit.pdf) tests the integral constraint separately. From 10% the minimum average current is 14.42896 A on this window. At that constant request all 16 intact and open cases tapered before 900 s, reached 75.37–78.31% and left the envelope after 34.37–36.06 s. At 12.5 A the first exit was 567.66–573.09 s. The highest tested request with a supported trajectory through 900 s for all pairs was 10 A. SOC there was 58.51%. At 5 A the supported result was 34.26%. These are model checks under an assumed composition. A 0% start requires 3.2C on the same usable-capacity basis. The 16 A request is insufficient even with no taper from zero. D13R open reached 64.72% in the original law and 75.65% in the alternative.

The negative-electrode potential proxy was below zero in every baseline twin. It signals a limitation and cannot prove plating. The [scaled sensitivity analysis](../results/Rank.csv) resolved only one of nine directions using the voltage history, and three with voltage, current and temperature together. The area and exchange columns had correlation 0.99999965. Treat their effective product as confounded. The combination of thermal sensitivity, unknown heat loss, unsupported states and unverified wetting precludes a physical design claim.

## 5. What would change the decision

The highest-value experiment pairs independent fabrication batches with registered wall wetting and connected pore volume at matched measured usable loading. Each batch supplies intact, blocked and accessible arms with synchronized current and temperature. This separates wall accessibility from removal and heat rejection. For a planning effect of 0.04 Ah and a paired SD of 0.04–0.08 Ah, a two-sided 5% test at 80% power requires 10–34 independent batches before attrition. The SD is an assumption. [The study proposal](Experiment.md) details the pilot and the [power table](../results/Power.csv) shows other assumptions.

[Methods](Methods.md) · [Numerical audit](Numerics.md) · [Source register](Sources.md) · [Computing and preservation](Execution.md) · [Review checks](../README.md)
