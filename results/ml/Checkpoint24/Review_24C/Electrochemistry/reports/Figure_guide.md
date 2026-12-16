# Scientific captions and source guide

Every plate is available as an individual PDF, an editable SVG and a 360 dpi PNG. The paired CSV gives the precise data files, hashes and plotting script.

## What particle access can change during charging

**Presentation.** Opening the slot raises the supported extraction limit in five of six tests. The unmodified cell misses the 15-minute target.

**Report.** Panel a shows the held B8T25 comparison. Panel b starts a 5.1532 Ah model window at 10%. Panel c gives the refined equal-removal flux section. Panel d compares paired particle limits to intact. Bars bound numerical changes and open circles mark failed primary field checks. Opening the slot raises the supported extraction limit in five of six tests. The unmodified cell misses the 15-minute target.

**Limitation.** The measured cell, the simulated reference and the synthetic particles are separate systems. No measured geometry links the three.

[PDF](../figures/24_Poster.pdf) · [SVG](../figures/24_Poster.svg) · [PNG](../figures/24_Poster.png) · [Source hashes](../figures/sources/24_Poster.csv)

## The printed rate and the measured current imply different charge

**Presentation.** The six held cells accept about 0.719 Ah from Ch2 over 900 s of recorded active time.

**Report.** Panel a compares currents. Panel b shows the measured plateaus at archived checkpoints. In c the dashed line integrates the printed schedule to 900 s and thin colored traces integrate recorded current. In d open circles assume unit efficiency. Bars span ±5% capacity, ±2 percentage points at the start and efficiency from 0.98 to 1. They are sensitivity ranges. The six held cells accept about 0.719 Ah from Ch2 over 900 s of recorded active time.

**Limitation.** The nominal 1.10 Ah and 8% starting point are assumptions. Undocumented gaps would consume deadline time.

[PDF](../figures/01_Protocol.pdf) · [SVG](../figures/01_Protocol.svg) · [PNG](../figures/01_Protocol.png) · [Source hashes](../figures/sources/01_Protocol.csv)

## A close voltage forecast depends on the operating regime

**Presentation.** The lookup tracks the 25 °C charge closely and misses more of the 55 °C trace.

**Report.** Panels a and b show cycle 1 in the first reserved ID of each displayed group, with every seventh measurement marked for legibility. Panels c and d use every unique supported time. Positive residuals indicate overprediction. The clock starts at the first sample of the displayed branch. The development protocol sets currents and durations. The lookup tracks the 25 °C charge closely and misses more of the 55 °C trace.

**Limitation.** These examples use a forecast clock on overlapping support. Neither trace measures absolute state of charge.

[PDF](../figures/02_Charge.pdf) · [SVG](../figures/02_Charge.svg) · [PNG](../figures/02_Charge.png) · [Source hashes](../figures/sources/02_Charge.csv)

## Discharge is a separate test of the voltage model

**Presentation.** At discharge cutoff the one-RC residual grows much faster than the lookup residual.

**Report.** Panels a and b show cycle 1 in the first reserved ID of each displayed group, with every seventh measurement marked for legibility. Panels c and d use every unique supported time. Positive residuals indicate overprediction. The clock starts at the first sample of the displayed branch. The development protocol sets currents and durations. At discharge cutoff the one-RC residual grows much faster than the lookup residual.

**Limitation.** These examples use a forecast clock on overlapping support. Neither trace measures absolute state of charge.

[PDF](../figures/03_Discharge.pdf) · [SVG](../figures/03_Discharge.svg) · [PNG](../figures/03_Discharge.png) · [Source hashes](../figures/sources/03_Discharge.csv)

## A simple voltage lookup beats the transferred cell model

**Presentation.** Mean lookup charge error rises from 2.47 to 18.36 mV at the held temperature.

**Report.** Panels a and b show charge and c and d show discharge on a logarithmic scale. Points are individual cells. Thin lines connect models for a cell. Dark bars are arithmetic means across cells. Evaluation uses the shared time support. The development fit adds a voltage offset and a current term to the DFN. Mean lookup charge error rises from 2.47 to 18.36 mV at the held temperature.

**Limitation.** The transferred DFN uses another cell design and can exceed its reference voltage window. Its errors are diagnostic.

[PDF](../figures/04_Transfer.pdf) · [SVG](../figures/04_Transfer.svg) · [PNG](../figures/04_Transfer.png) · [Source hashes](../figures/sources/04_Transfer.csv)

## Good voltage predictions can miss controller events

**Presentation.** Unseen-cell cutoff models miss transitions. Reusing earlier measurements can recover the timing.

**Report.** Panels a and b count reached stages for all six held and seven high-temperature cells. A clock always issues its scheduled switch. In c the diagonal marks equal cycle 75 errors using measurements through cycle 4. In d each line connects the same calibrated cell at cycles 125 and 175. Colors follow the temperature key in Figure 4. Unseen-cell cutoff models miss transitions. Reusing earlier measurements can recover the timing.

**Limitation.** Every later voltage crossing coincides with the predicted duration by construction. It provides no independent timing evidence.

[PDF](../figures/05_Transitions.pdf) · [SVG](../figures/05_Transitions.svg) · [PNG](../figures/05_Transitions.png) · [Source hashes](../figures/sources/05_Transitions.csv)

## Discharge exposes systematic error in the reference cell

**Presentation.** The DFN tends to overpredict the measured voltage in the LG discharge tests.

**Report.** LG M50 cell 03 is shown. Panel a compares constant-current voltage. Panel b tests current during the voltage hold. In c the marks are measurements and the curves are simulated values at the same elapsed times. Panel d subtracts measurements on shared support. All three cells are scored separately. The DFN tends to overpredict the measured voltage in the LG discharge tests.

**Limitation.** This same-study check uses a prescribed ambient and step-local time. Measured temperature and starting charge vary.

[PDF](../figures/06_LG.pdf) · [SVG](../figures/06_LG.svg) · [PNG](../figures/06_LG.png) · [Source hashes](../figures/sources/06_LG.csv)

## Error depends on what the voltage comparison weights

**Presentation.** Sample spacing changes the apparent voltage error, especially near discharge cutoff.

**Report.** Panels a and b integrate absolute errors by time on the common portion of each step. The horizontal labels identify each protocol block by its discharge rate. Panel c shows predicted minus measured time to 2.5 V. Panel d shows sample-averaged temperature errors. Sample spacing changes the apparent voltage error, especially near discharge cutoff.

**Limitation.** Four discharge rates on each cell are repeated measures. Charging always uses 1.5 A regardless of the following discharge.

[PDF](../figures/07_LG_rates.pdf) · [SVG](../figures/07_LG_rates.svg) · [PNG](../figures/07_LG_rates.png) · [Source hashes](../figures/sources/07_LG_rates.csv)

## The voltage ceiling curtails the requested current

**Presentation.** At a 3.2C request, the model switches at 227 s and tapers from 16 A to 6.03 A by 900 s.

**Report.** Panels a–d use a 10% start and a 5 Ah current rating. Open circles locate switches within the display window. Dotted verticals mark 900 s. SOC is normalized by the 5.1532 Ah window. Only the first 30 min are shown. Full curves extend to the 0.25 A hold cutoff. At a 3.2C request, the model switches at 227 s and tapers from 16 A to 6.03 A by 900 s.

**Limitation.** The effective model omits validated plating and aging kinetics. The plotted temperatures flag extrapolation.

[PDF](../figures/08_Fast_charge.pdf) · [SVG](../figures/08_Fast_charge.svg) · [PNG](../figures/08_Fast_charge.png) · [Source hashes](../figures/sources/08_Fast_charge.csv)

## Raising the nominal rate cannot sustain a 15-minute charge

**Presentation.** From 10% SOC, increasing the request from 3.2C to 4C adds only 0.75 percentage points by 900 s.

**Report.** Panel a shows terminal voltage through the full charge. Panel b compares two starting states with the 80% target. Panel c separates constant-current and constant-voltage capacity for the 10% start. Panel d restarts the simulated cell at the same state for each discharge. From 10% SOC, increasing the request from 3.2C to 4C adds only 0.75 percentage points by 900 s.

**Limitation.** The 0% start at 4C and the 3C discharge violate the electrolyte bound and are excluded.

[PDF](../figures/09_Deadline.pdf) · [SVG](../figures/09_Deadline.svg) · [PNG](../figures/09_Deadline.png) · [Source hashes](../figures/sources/09_Deadline.csv)

## Internal warnings precede the terminal voltage limit

**Presentation.** The minimum anode potential difference becomes negative about 200 s before the voltage hold.

**Report.** At 3.2C, a and b show the minimum negative-electrode surface potential difference and electrolyte concentration. The dashed line marks the switch. In c the shaded band denotes the separator. Positions run from the negative to the positive electrode. Panel d uses 1 s output sampling for warnings and solver detection for the switch. The minimum anode potential difference becomes negative about 200 s before the voltage hold.

**Limitation.** The potential is a warning indicator. It does not demonstrate deposition. The salt and temperature levels are diagnostic markers.

[PDF](../figures/10_Limits.pdf) · [SVG](../figures/10_Limits.svg) · [PNG](../figures/10_Limits.png) · [Source hashes](../figures/sources/10_Limits.csv)

## A finite-rate voltage curve contains a reversible and a kinetic part

**Presentation.** C/5 charge and discharge differ by 0.561 Wh on the matched capacity interval.

**Report.** Panel a gives electrode potentials against Li/Li⁺ and their difference. Panels b and c compare voltage and polarization at matched inventory. Panel d tests the open-circuit approximation by following the 30 min rest. The bulk OCV gap falls to 0.061 mV. C/5 charge and discharge differ by 0.561 Wh on the matched capacity interval.

**Limitation.** The complete simulation ends 0.0665 Ah below its initial inventory. The reported energy comparison trims that unmatched tail.

[PDF](../figures/11_Equilibrium.pdf) · [SVG](../figures/11_Equilibrium.svg) · [PNG](../figures/11_Equilibrium.png) · [Source hashes](../figures/sources/11_Equilibrium.csv)

## Peak locations can be tested against smoothing choices

**Presentation.** Several full-cell features remain at similar positions across all three filters.

**Report.** Panels a and b use separate monotone constant-current branches. Panels c and d show the reciprocal derivative on logarithmic axes. The raw trace is grey. Line keys denote 31, 51 and 81 samples. Open marks denote matched interior peaks. The tables include area and position ranges. Several full-cell features remain at similar positions across all three filters.

**Limitation.** Smoothing sensitivity is numerical. Full-cell peaks cannot establish which electrode or phase is responsible.

[PDF](../figures/12_Derivatives.pdf) · [SVG](../figures/12_Derivatives.svg) · [PNG](../figures/12_Derivatives.png) · [Source hashes](../figures/sources/12_Derivatives.csv)

## Rest relaxation and a swept voltage probe different dynamics

**Presentation.** The simulated 120 s pulses produce an initial voltage shift of about 117 mV in either direction.

**Report.** Panels a and b start at 50% SOC with 5 A pulses and 900 s rests. The reported immediate jump is a model step response. The sample period is 1 s. Panels c and d show simulated two-electrode scans after an initial ramp to 4.10 V. A voltage sweep differs from a fixed-voltage charge hold. The simulated 120 s pulses produce an initial voltage shift of about 117 mV in either direction.

**Limitation.** One slow falling-sweep peak resolves. No transport coefficient or two-rate peak trend can be inferred.

[PDF](../figures/13_Pulses.pdf) · [SVG](../figures/13_Pulses.svg) · [PNG](../figures/13_Pulses.png) · [Source hashes](../figures/sources/13_Pulses.csv)

## The 1 kHz real part is not a resolved high-frequency intercept

**Presentation.** Extending the calculation to 10 kHz changes the inferred resistance at every state.

**Report.** Panels a–c show the response from 1 mHz to 1 kHz at 20, 50 and 80% SOC. Panel d extends the real part by one decade. The curves nearly coincide there. The frequency, mesh and drift checks are recorded separately. Extending the calculation to 10 kHz changes the inferred resistance at every state.

**Limitation.** These are linearized simulations with assumed double-layer capacitance. No measured spectrum is assigned to the model.

[PDF](../figures/14_Impedance.pdf) · [SVG](../figures/14_Impedance.svg) · [PNG](../figures/14_Impedance.png) · [Source hashes](../figures/sources/14_Impedance.csv)

## Positive-particle diffusion alone does not close the deficit

**Presentation.** Even 100 times the positive solid diffusivity leaves the reference near 72% SOC.

**Report.** Panels a and b use the 3.2C reference at 10% initial SOC. The salt pair means electrolyte diffusivity and conductivity. All three adds positive solid diffusion. Panel c extends these contrasts. In d each line connects three negative diffusion scenarios at one cooling coefficient. Every case retains a negative potential warning. Even 100 times the positive solid diffusivity leaves the reference near 72% SOC.

**Limitation.** Multipliers change the cell equations directly. None is an identified consequence of cutting an opening.

[PDF](../figures/15_Attribution.pdf) · [SVG](../figures/15_Attribution.svg) · [PNG](../figures/15_Attribution.png) · [Source hashes](../figures/sources/15_Attribution.csv)

## Event agreement can hide a trajectory error

**Presentation.** At high rates the 20-point voltage differences exceed 5 mV while finer comparisons meet all three numerical targets.

**Report.** Panels a–c compare the full common trajectory, switch and endpoint. Red guides mark numerical thresholds. Scales are linear near zero and logarithmic for larger differences. The tolerance contrast holds the grid fixed. Panel d shows the magnitude of the most negative electrolyte concentration for each excluded case. A small violation still fails the bound. At high rates the 20-point voltage differences exceed 5 mV while finer comparisons meet all three numerical targets.

**Limitation.** Numerical targets are provisional. Convergence does not validate physical parameters or remove the failed trajectories.

[PDF](../figures/16_Resolution.pdf) · [SVG](../figures/16_Resolution.svg) · [PNG](../figures/16_Resolution.png) · [Source hashes](../figures/sources/16_Resolution.csv)

## Restoring areal capacity changes electrolyte access

**Presentation.** At narrow-slot retention the homogeneous cell controls span −0.55 to +0.14 percentage points at 900 s.

**Report.** Panels a and b compare a thicker coating with open or dead-end voids to fixed-thickness repacking with dead-end voids. Panel c expresses electrolyte resistance relative to the unchanged coating. Panel d shows the resulting SOC change at fixed 16 A. Shading gives the provisional ±0.5 point resolution. At narrow-slot retention the homogeneous cell controls span −0.55 to +0.14 percentage points at 900 s.

**Limitation.** These are volume-only cell controls. The measured surface area, pore connectivity, exchange and packing feasibility remain unknown.

[PDF](../figures/17_Loading.pdf) · [SVG](../figures/17_Loading.svg) · [PNG](../figures/17_Loading.png) · [Source hashes](../figures/sources/17_Loading.csv)

## The narrow opening helps only with adequate supply

**Presentation.** Five full-contact pairs clear the fixed-inventory screen. Reducing access can reverse the gain.

**Report.** Panels a and b compare normalized critical rates. Bars sum grid, time, channel and event movements from each pair. The cross flags a failed vector check. P11 and P12 test another texture. Panel c shows mesh envelopes across parents against both retention screens. Panel d reports raw ratios, including unresolved cases. Five full-contact pairs clear the fixed-inventory screen. Reducing access can reverse the gain.

**Limitation.** The response is a concentration-limited particle current. Full-cell charge also depends on electrolyte, kinetics and heat.

[PDF](../figures/18_Design.pdf) · [SVG](../figures/18_Design.svg) · [PNG](../figures/18_Design.png) · [Source hashes](../figures/sources/18_Design.csv)

## A compact transient model transfers across input histories

**Presentation.** In the reserved tests the maximum surface-fraction error stays below 0.00036.

**Report.** Panel a shows current reversal and a tapered waveform. In b open symbols are the five-mode predictions and lines the direct 3D calculations for P07. Panel c magnifies their residual. Panel d contrasts coarse changes in grey with 64 to 96 changes against the 10% limit. In the reserved tests the maximum surface-fraction error stays below 0.00036.

**Limitation.** The comparison uses the same 32³ solid for fitting and testing. It checks drive transfer, with spatial fidelity assessed separately.

[PDF](../figures/19_Response.pdf) · [SVG](../figures/19_Response.svg) · [PNG](../figures/19_Response.png) · [Source hashes](../figures/sources/19_Response.csv)

## Predicting axial transport and choosing a design are separate tests

**Presentation.** The ridge correction changes conductance error, yet both point policies propose full narrow access.

**Report.** Panels a and b show predictions locked before the new fine solves. Panel c first averages errors within each parent. Panel d rotates the lattice while preserving morphology. The separate policy ledger records abstentions and unresolved comparisons. The ridge correction changes conductance error, yet both point policies propose full narrow access.

**Limitation.** Rotation is a 32³ sensitivity. The 45° calculation uses the full off-diagonal tensor and has no fine-mesh confirmation.

[PDF](../figures/20_Generalization.pdf) · [SVG](../figures/20_Generalization.svg) · [PNG](../figures/20_Generalization.png) · [Source hashes](../figures/sources/20_Generalization.csv)

## Internal access redistributes lithium at equal removal

**Presentation.** The open twin exposes a second extraction surface and carries less solid at the same lithium removal.

**Report.** P07, 128³ solids at r* = 0.8 and t* = 1. The central section is at x = 2.016 µm. Color scales span both designs. White lines trace grain contacts and arrows project the vector onto z and y. Grey indicates no active solid. Concentration and flux are dimensionless. The open twin exposes a second extraction surface and carries less solid at the same lithium removal.

**Limitation.** A normalized prescribed flux probes transport in a synthetic grain network. Equal removal per particle is distinct from equal fractional depletion.

[PDF](../figures/21_Inventory.pdf) · [SVG](../figures/21_Inventory.svg) · [PNG](../figures/21_Inventory.png) · [Source hashes](../figures/sources/21_Inventory.csv)

## A taper changes the spatial flux pattern

**Presentation.** The same particle receives a smaller net current by the deadline than near the switch.

**Report.** The intact and open P07 twins receive the same unmodified DFN charge history. Columns select the nearest interval end to 100 s, 4.2 V cutoff and 900 s. Color gives dimensionless flux magnitude. Arrows show in-plane components at the section centers. The labels report actual sampled times. The same particle receives a smaller net current by the deadline than near the switch.

**Limitation.** This one-way replay sets a diffusion time of 900 s by assumption. A two-way cell response is assessed separately.

[PDF](../figures/22_Waveform.pdf) · [SVG](../figures/22_Waveform.svg) · [PNG](../figures/22_Waveform.png) · [Source hashes](../figures/sources/22_Waveform.csv)

## Linking solid flux to the charging clock

**Presentation.** The unmodified reference drives a separate 3D particle calculation at a matched time.

**Report.** Panel a shows a cutaway at x ≥ 2 µm with subsampled vectors. Panel b uses the same color and plots the section at x = 2.016 µm. Panels c and d mark 99 s on simulated voltage, current and SOC. Flux is dimensionless. Red rings indicate samples, with SOC drawn as a dashed line. The unmodified reference drives a separate 3D particle calculation at a matched time.

**Limitation.** This prescribed waveform has no feedback. Its time mapping and absolute molar flux are unidentified.

[PDF](../figures/23_Registered.pdf) · [SVG](../figures/23_Registered.svg) · [PNG](../figures/23_Registered.png) · [Source hashes](../figures/sources/23_Registered.csv)
