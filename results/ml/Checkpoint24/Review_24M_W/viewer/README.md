# D48 | Lithium redistribution during an interrupted drive

**Open [D48_fields.html](D48_fields.html) in a local browser.** The HTML contains the fields and renderer. It needs no server, network, local solver or GPU. The two static figures summarize the same interrupted drive. All results describe one simulated grain network.

## Explore the saved states

1. Choose a comparison. The two panels hold wall access fixed while changing the slow-axis assignment, or hold texture fixed while changing access.
2. Choose a clock. The stored states occur at 0.25, 120, 240, 540, 720, 800, 850 and 900 s. Each state belongs to the interval ending at that timestamp. For example, 720 s is the last driven state. The next 180 s have zero net extraction.
3. Drag the 3D cutaway or use the arrow keys with the 3D panel focused. The near side of the active plane is removed automatically. Switch the 3D arm between A and B. Select a section and use the slider for any of 32 positions. Hover or tap the matched sections to compare concentrations and signed components at the same location.
4. Choose concentration, concentration relative to the bulk, magnitude or a signed Cartesian component. Color scales are fixed across arms and clocks. Select **Full scale** to include all extrema. The readout uses unsaturated values. Arrows display direction at every second index within the plane when the in-plane norm exceeds 0.20 µmol m⁻² s⁻¹.

### What the renderer represents

The 4 µm domain contains 27,040 solid finite volumes on the centered 32³ mesh. A 0.25 µm slot stays void under blocked B and open O. A positive wall transfer coefficient exposes the full slot area under O. F places the slow axis along the smallest absolute center coordinate in each grain. R uses seeded Cartesian assignments. All four cases share cell positions, clipped volumes and grain identities. This is a single material assumption at 298.15 K.

A colored cube or square occupies its whole 125 nm host cell when that cell intersects the solid. The partial-volume calculation uses true cell centroids and clipped volume weights. The raster outline is only a display convention. A probe reports the centroid and solid fraction. Color represents cell mean concentration or the selected signed field. For outward rate $Q_{if}$ in mol s⁻¹, face centroid $\mathbf x_f$ and cell centroid $\mathbf x_i$, the solid vector is

$$\mathbf J_i = V_i^{-1}\sum_f Q_{if}(\mathbf x_f-\mathbf x_i).$$

The exported components use µmol m⁻² s⁻¹. Grain-contact trace rates enter separately from bulk and external face rates. Local conservation and this first-moment construction do not guarantee convergence of the pointwise field. The arrows illustrate directional redistribution on a development grid. A cross-section omits the component normal to the plane. No measured profile, flux certification or design ranking follows.

## Figure 1 | Lithium redistributes during a 180 s rest

[PDF](D48_sections.pdf) · PNG · SVG · [Cell values](D48_sections.csv.gz)

**Report caption.** Matched sections through the D48 particle at $x=+0.0625$ µm. Panels a–d correspond to the last interval of extraction, ending at 720 s. Panels e–h show the same sections after 180 s without net extraction. Columns hold blocked F, blocked R, open F and open R in order. All eight sections use the same concentration scale centered on the common volume mean of 44,523.77 mol m⁻³. White regions show air or the slot. Lines follow changes in grain label. Equal-length arrows are signed in-plane directions, sampled at every third grid index in each direction with $\sqrt{J_y^2+J_z^2}>0.20$ µmol m⁻² s⁻¹. Every panel contains 836 solid cell records before arrow subsampling. The 32³ grid shows a change in the concentration pattern during rest. Arrow lengths do not measure rate.

**Presentation caption.** The bulk concentration stays constant while the local concentration contrast weakens and lithium continues to flow.

## Figure 2 | A resting particle can still exchange lithium locally

[PDF](D48_rest.pdf) · PNG · SVG · [Native intervals](D48_rest.csv) · [Placement checks](Slot_placement.csv) · [Sensitivity envelopes](Slot_envelope.csv)

**Report caption.** Panel a shows the same net current imposed on each particle, with rests from 120 to 240 s and 720 to 900 s. Positive current denotes lithium extraction. Panel b compares the volume average and the area-weighted wetted solid trace before the Robin film drop. Panel c takes their difference for each texture and access state. The blocked F and R lags fall from 1,665 and 2,356 mol m⁻³ at 720 s to 242 and 462 mol m⁻³ at 900 s. Panels a–c use all 210 intervals from each centered 32³ trajectory. The concentration lines add only the known uniform initial condition. Panel d shows open-slot current during the final rest. The 48³ centered values are interval means. The bands use both mesh placements and the mesh plus time sensitivities described below. The common bath permits simultaneous inward and outward local transfer. Exterior faces compensate the integrated slot current. Positive and negative slot currents are model-dependent consequences of that shared bath.

**Presentation caption.** Zero net current still permits compensating exchange between the exterior and slot. The open-slot direction at the end of rest differs between F and R on this particle.

**Uncertainty changes the interpretation.** The first interval after shutoff, 720–720.125 s, gives −0.16064 pA for open F on the centered 48³ grid and +0.01150 pA after a half-cell shift. The centered and shifted 32³ estimates are +0.08799 and −0.11025 pA. The first 24 intervals for F remain unresolved through 780 s. All remaining 18 intervals are inward, beginning with 780–785 s. R remains outward in all 42 intervals. The last interval, 890–900 s, gives the combined sensitivity ranges [−0.07021, −0.06460] pA for F and [+0.24882, +0.25273] pA for R. The calculations cannot identify a reversal time for F. The late direction applies to an integrated rate under the assumed common bath. It does not verify individual cell vectors.

### How the signed-current sensitivity was calculated

Each of the two placements uses a nominal 48³ trajectory, a nominal 32³ trajectory and a 32³ trajectory with two half steps over each nominal interval. The half-step value is a duration-weighted mean over that same interval. For placement $p$,

$$u_p=|I_{48,p}-I_{32,p}|+|I_{32,p}^{\rm half}-I_{32,p}|.$$

A positive sign requires $I_{48,p}-u_p>0$ for both placements. A negative sign requires $I_{48,p}+u_p<0$ for both. Otherwise the sign is unresolved. The plotted limits are the smallest lower and largest upper endpoints across placements. The separate `spread_pA` is the absolute difference between the two 48³ estimates. These are exploratory deterministic sensitivities for an integrated quantity. They have no statistical confidence level. This calculation does not override the separate high-resolution local-field admission rule.

## Data lineage and checks

[Snapshot table](Snapshot_summary.csv) · Native input audit · Figure ledger · Windowed current audit · Browser tests

Only `results/w48{FB,RB,FO,RO}_32_0_interrupt_1/native.npz` and the corresponding hash-checked trace and metadata are used for the viewer. The frame labels in the archive are interval endpoints. Each native row contains concentration and $J_x,J_y,J_z$ in the original geometry order. The scripts rebuild geometry using `src/shape.py` and verify geometry digests and volume-weighted concentration. No transport step runs. Panel d additionally reads the sealed summary traces from the two 32³ and 48³ placements. The HTML preparation script checks the solver and waveform script hashes against the held-waveform lock.

The standalone HTML rounds fields once to float32. Maximum rounding differences are 0.001954 mol m⁻³ or less for concentration and 0.000001 µmol m⁻² s⁻¹ or less for any flux component. Figures and tables read the original arrays in double precision. `D48_rest.csv` reports seconds, amperes and mol m⁻³. The plotted particle currents use pA. The summary reports volume-weighted RMS flux in µmol m⁻² s⁻¹. `I_in` sums only inward fluxes, with negative sign.

The local browser test checks all 32 fields against independent mean concentrations and RMS norms, including controls, hover readout, camera rotation, switching, linked planes, mobile layout and network isolation. The two scientific figures were checked as PDF, SVG and high-resolution PNG. The rendering scripts need Python, NumPy, pandas, SciPy and Matplotlib in the original run. Rebuild with `python -B fields.py`, `python -B slot_uncertainty.py`, then `python -B field_figures.py`. The optional offline QA script `test_viewer.cjs` uses the workstation's existing Playwright and Edge. `qa.py` checks figure tables and composes review thumbnails.
