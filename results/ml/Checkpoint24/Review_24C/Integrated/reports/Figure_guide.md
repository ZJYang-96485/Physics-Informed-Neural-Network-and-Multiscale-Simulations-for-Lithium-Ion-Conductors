# Scientific captions and source guide

Every plate is available as an individual PDF, an editable SVG and a 360 dpi PNG. The paired CSV gives the precise data files, hashes and plotting script.

## A voltage advantage is insufficient for 80% charge in 15 minutes

**Presentation.** The open slot delays taper in two reserved networks. Both miss the target with unchanged electrolyte and with stronger cooling in the stress test.

**Report.** Panel a shows an unseen beginning-of-life charge. Panel b maps one modeled local particle in a separate 16 A study. Grey lines in c are prior networks. The two colored lines show new predictions. Panel d starts at 10% on a 5.1532 Ah window. Salt pair means 2.5 times both electrolyte diffusivity and conductivity. The open slot delays taper in two reserved networks. Both miss the target with unchanged electrolyte and with stronger cooling in the stress test.

**Limitation.** The measured cell has no registered slot. The 2.5× electrolyte coefficients are hypothetical. All time crossings carry anode-potential warnings.

[PDF](../figures/14_Poster.pdf) · [SVG](../figures/14_Poster.svg) · [PNG](../figures/14_Poster.png) · [Source hashes](../figures/sources/14_Poster.csv)

## The lookup transfers best to unseen slow charge curves

**Presentation.** The matched lookup averages 1.63 mV on four unseen cells over 99.5% of recorded samples.

**Report.** Panel a compares measured and predicted voltage for cell E. Panel b shows all supported residuals. Panel c resolves the low-voltage start and panel d shows the four held IDs. Markers in a and c subsample the observations for readability. Models were frozen before retrieving these cells. The matched lookup averages 1.63 mV on four unseen cells over 99.5% of recorded samples.

**Limitation.** All four cells come from a single beginning-of-life study at a nominal 25 °C. This is a low-rate test.

[PDF](../figures/01_Blind.pdf) · [SVG](../figures/01_Blind.svg) · [PNG](../figures/01_Blind.png) · [Source hashes](../figures/sources/01_Blind.csv)

## A mismatched voltage origin dominates the first minutes

**Presentation.** The pseudo-equilibrium midpoint misses the rested starting voltage by about 200 mV.

**Report.** Panel a shows training data and long-rest proxies. Panel b fits stoichiometric endpoints using the same electrode OCP laws but different constraints. Panel c preserves the initial blind residuals. In d the same recorded current drives four cell models from the same prescribed initial state. The pseudo-equilibrium midpoint misses the rested starting voltage by about 200 mV.

**Limitation.** Panel d is conditional on measured current. Cells carry no registered geometry labels. The hypothetical particles are sensitivity cases.

[PDF](../figures/02_Offset.pdf) · [SVG](../figures/02_Offset.svg) · [PNG](../figures/02_Offset.png) · [Source hashes](../figures/sources/02_Offset.csv)

## Pulse agreement changes with the state of the cell

**Presentation.** At pulse 12 the mean measured 10 s drop is 81.1 mV. The DFN gives 82.0 mV.

**Report.** Panels a and b use experiment 5 RPT0, pulse 12 of 25. Markers are subsampled measured steps. Panel c divides the early drop by measured current. Panel d subtracts observed signed voltage change from simulated change. The first pulse lacks a preceding simulated rest sample in this export. At pulse 12 the mean measured 10 s drop is 81.1 mV. The DFN gives 82.0 mV.

**Limitation.** The curves are aligned to measured pulse onsets. A 0.1 s drop at the sampling limit cannot isolate contact resistance.

[PDF](../figures/03_Pulses.pdf) · [SVG](../figures/03_Pulses.svg) · [PNG](../figures/03_Pulses.png) · [Source hashes](../figures/sources/03_Pulses.csv)

## A distributed response reduces errors on two new protocols

**Presentation.** The particle model lowers C/2 discharge MAE from 31.1 to 24.2 mV across four cells.

**Report.** Panels a and b show discharge voltage and residuals at 2.5 A. Panel c shows the longer pulse sequence on the prediction clock. Panel d pairs each cell across the RC and distributed response. Neither protocol was used for fitting. No matched lookup exists for these conditions. The particle model lowers C/2 discharge MAE from 31.1 to 24.2 mV across four cells.

**Limitation.** Neither empirical model predicts the final discharge cutoff before its capacity domain runs out. A missing cutoff fails the event test.

[PDF](../figures/04_Rate_transfer.pdf) · [SVG](../figures/04_Rate_transfer.svg) · [PNG](../figures/04_Rate_transfer.png) · [Source hashes](../figures/sources/04_Rate_transfer.csv)

## Different models allocate polarization differently

**Presentation.** Moving the time-scale ceiling shifts two Sunwoda fit minima from 16,000 to 32,000 s under cell-wise validation.

**Report.** Panel a measures excess validation error above the best scale in each temperature group. The vertical marks the former ceiling. Panels b and c fit four development cells and show deletion profiles in grey. Panel d pairs resistance terms at the fitted minima. Moving the time-scale ceiling shifts two Sunwoda fit minima from 16,000 to 32,000 s under cell-wise validation.

**Limitation.** A fitted scale multiplies an assumed spectrum. It does not directly measure a crystal diffusivity.

[PDF](../figures/05_Identifiability.pdf) · [SVG](../figures/05_Identifiability.svg) · [PNG](../figures/05_Identifiability.png) · [Source hashes](../figures/sources/05_Identifiability.csv)

## An open slot delays the switch to voltage control

**Presentation.** At 100 s the open twin is 15.9 mV lower. It extends 16 A charging by 18.9 s and adds 0.95 percentage points by 900 s.

**Report.** The DFN uses the particle response at each positive electrode location. Circles mark cutoff in a and the end of common current in b. The fixed-current comparison stops there. Panels c and d follow the two controllers past the 900 s line. Both miss 80%. At 100 s the open twin is 15.9 mV lower. It extends 16 A charging by 18.9 s and adds 0.95 percentage points by 900 s.

**Limitation.** P08 is a modeled particle population. The electrode has equal nominal active loading by construction. Wetting and packing are unverified.

[PDF](../figures/06_Taper.pdf) · [SVG](../figures/06_Taper.svg) · [PNG](../figures/06_Taper.png) · [Source hashes](../figures/sources/06_Taper.csv)

## More accepted lithium comes with more heating

**Presentation.** Every open twin delays taper and runs hotter at the deadline under the same lumped heat law.

**Report.** All shifts are open minus intact at 10% start. Blue indicates the four original axial parents, purple the texture challenge and teal the two new parents. Panels a and b show the common-current voltage shift and cutoff. Panels c and d compare inventory and temperature under voltage control. Every open twin delays taper and runs hotter at the deadline under the same lumped heat law.

**Limitation.** A pair shares its orientation network. Multiple structures from one network cannot establish independent material replication.

[PDF](../figures/07_Parents.pdf) · [SVG](../figures/07_Parents.svg) · [PNG](../figures/07_Parents.png) · [Source hashes](../figures/sources/07_Parents.csv)

## A numerical time crossing depends on electrolyte and heat loss

**Presentation.** Multiplying both electrolyte coefficients by 2.5 gives 80.93% for the open case. Doubling heat loss brings it down to 79.78%.

**Report.** Panel a outlines time hits in gold. Panel b connects simulated settings at 3.2 nominal C from 10%. Each c and d column changes one input from the joint 2.5× case. Temperature held at 25 °C removes the crossing. The lower diffusion inputs are separate literature scenarios. Multiplying both electrolyte coefficients by 2.5 gives 80.93% for the open case. Doubling heat loss brings it down to 79.78%.

**Limitation.** This P07 sensitivity has unresolved primary field convergence. The coefficient changes have no measured support. Negative potentials are warning flags.

[PDF](../figures/08_Access.pdf) · [SVG](../figures/08_Access.svg) · [PNG](../figures/08_Access.png) · [Source hashes](../figures/sources/08_Access.csv)

## Area and exchange current remain confounded

**Presentation.** At the 1% relative cutoff, voltage under fixed current resolves four combinations of eight varied parameters.

**Report.** Panels a and b show relative singular values for voltage alone and after adding current and temperature. Panel c differentiates time to 80% against log parameters. Panel d shifts each parameter by ±0.1 log units in both twins. The dashed line is the unperturbed paired shift. At the 1% relative cutoff, voltage under fixed current resolves four combinations of eight varied parameters.

**Limitation.** Sensitivity depends on the chosen scaling and the P08 operating point. This is a local numerical diagnostic without experimental error bars.

[PDF](../figures/09_Rank.pdf) · [SVG](../figures/09_Rank.svg) · [PNG](../figures/09_Rank.png) · [Source hashes](../figures/sources/09_Rank.csv)

## A voltage correction transfers to 32 more cells

**Presentation.** Correcting the voltage origin lowers early MAE from 172.87 to 8.43 mV. A lookup still reaches 6.74 mV.

**Report.** The E4 G example uses a binary recording verified against 82,030 complete text rows. Panel b plots signed residuals. In c and d each open marker is a cell and each red bar the group-pooled cell mean on a logarithmic axis. The original and corrected models share the particle spectrum. The RC correction uses the same construction. Correcting the voltage origin lowers early MAE from 172.87 to 8.43 mV. A lookup still reaches 6.74 mV.

**Limitation.** All groups come from one study before aging. The fitted voltage correction is empirical. It cannot identify a crystal diffusion coefficient.

[PDF](../figures/10_Transfer.pdf) · [SVG](../figures/10_Transfer.svg) · [PNG](../figures/10_Transfer.png) · [Source hashes](../figures/sources/10_Transfer.csv)

## A faster electrolyte does not make the design robust

**Presentation.** The apparent time advantage under enhanced electrolyte transport depends on cooling, solid diffusion and the surface law.

**Report.** Panels a and b add absolute grid, step and cell solver movements to 0.5 percentage points or 5 seconds on each side. Only P13 separates both classes after clock alignment. Panel c changes one assumption at a time. Panel d weights the slot area by transfer conductance and recomputes its lag. P13 and P14 were reserved for the coupled test. The apparent time advantage under enhanced electrolyte transport depends on cooling, solid diffusion and the surface law.

**Limitation.** All panels multiply electrolyte diffusivity and conductivity by 2.5. These are sensitivity tests. Error bars omit parameter uncertainty.

[PDF](../figures/11_Robustness.pdf) · [SVG](../figures/11_Robustness.svg) · [PNG](../figures/11_Robustness.png) · [Source hashes](../figures/sources/11_Robustness.csv)

## Linking solid flux to the charging clock

**Presentation.** Local interfacial current from the positive electrode drives an independent 3D calculation.

**Report.** Panel a shows a cutaway at x ≥ 2 µm with subsampled vectors. Panel b uses the same color and plots the section at x = 2.016 µm. Panels c and d mark 100 s on simulated voltage, current and SOC. The layer is 133.82 µm from the negative current collector. Flux scale = 63.104 µmol per square meter per second. Local interfacial current from the positive electrode drives an independent 3D calculation.

**Limitation.** The assumed diffusion coefficient and active area set the dimensional flux scale. The particle is a numerical reconstruction.

[PDF](../figures/12_Registered.pdf) · [SVG](../figures/12_Registered.svg) · [PNG](../figures/12_Registered.png) · [Source hashes](../figures/sources/12_Registered.csv)

## Direct forcing tests the replacement particle law

**Presentation.** The direct 3D calculation tests the surface lag under a local current history generated outside the fit.

**Report.** Panels a and b compare the held P13 history with the model that supplied the current. Open symbols show subsampled direct states. The dotted line is the deadline. Panels c and d show early deviations and the common bath required by the auxiliary boundary calculation. Full solver limits remain in Layer_runs. The direct 3D calculation tests the surface lag under a local current history generated outside the fit.

**Limitation.** This checks one positive-electrode location. A bath variable outside the physical interval invalidates the original bath interpretation.

[PDF](../figures/13_Check.pdf) · [SVG](../figures/13_Check.svg) · [PNG](../figures/13_Check.png) · [Source hashes](../figures/sources/13_Check.csv)
