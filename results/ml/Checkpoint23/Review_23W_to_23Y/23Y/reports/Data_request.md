# Measurements that would change the decisions

This is a proposed acquisition specification. No requests have been sent. The sampling targets are design recommendations for a pilot. Instrument capability and precision need a feasibility study.

## 1. Can microstructure add predictive value?

Request NMC811 with at least two independently manufactured batches per class in development and an untouched laboratory or production batch for a final test. Start with single-crystal and polycrystalline electrodes at 25% porosity. Record particle-size distribution, BET area, electrode thickness, active loading, electrolyte composition, calendering, crack accessibility, grain sizes, texture and uncertainty. Match these covariates where possible. Assign a permanent electrode, cell and parent-particle ID. Retain replicates within class, randomize acquisition order, and determine the required independent sample count from between-cell scatter in the pilot.

Ask for raw current, voltage versus Li/Li⁺, time and temperature on both branches after formation. Use 22 ± 1 °C for the Chien comparison, the same 600 s pulse, 1 h rest and impedance schedule, with an OCP record through the 3.80–4.30 V window. Preserve frequency flags and cycle number. Sample the first 60 s at ≥2 Hz to recover the 5–40 s fit and provide the original fit window, mass/area convention, relaxation rule and exact outlier flags. Repeat a matched subset with 1800 s pulses and 12 h rests to quantify protocol effects.

For Raju Fig. 3c specifically, request per-cell charge and discharge tables with $x$, initial and final relaxed voltage, estimator, fitted slope, unit and area definition, cycle, temperature and error bars for each porosity. Ask whether electrode thickness can be matched between classes. A paired experimental comparison requires common physical support. Split by whole manufacturing batch and cell before tuning. Fix the strongest simple comparator and evaluate both log error and coverage on complete independent cells. Repeated pulses from one cell cannot establish population uncertainty.

## 2. Can a model predict the motion of a reaction front?

Use the same particle for imaging and indexed texture. Request the Pandya Fig. 4a particle ID, numeric unprojected $(t,z,y,x)$ stacks, actual voxel dimensions and time stamps per plane, photometric sign, raw intensity and reference fields, attenuation correction, per-plane normalization and masks. Resolve 5 versus 8 µm depth and 48 versus 62 min for the 2C trace. Request an ordinary numeric export of the Fig. 2 file with shape and dtype, and a mapping from optical frames to the electrochemical log. Include calibrated axial point-spread function, drift landmarks, beam exposure and current interruptions.

For a new 4–16 µm NMC811 series, target ≤0.1 µm lateral and ≤0.25 µm axial pitch, with measured optical resolution specified separately. Target a full volume every 30 s or faster during reversals and at least once per minute through the cycle. This gives several observations during a 2–5 min model delay. Include a synchronized electrical clock to within 1 s. Retain 2C, 1C and C/2. Record the actual branch switch, preconditioning, state, temperature, rest state and reversibility. Reserve independent particles before processing. Compare measured intensity and its timing through the calibrated forward observation model. Only compare concentration when an independent calibration exists.

For BIL scan 98 request the indexed 100-slice export, matching phase and symmetry file, Euler angle units and convention, detector calibration, handedness, sample-to-image transform, milling direction and actual section spacing. Include registration transforms and residuals, confidence, non-indexed masks, void labels, grain IDs and component counts before repair. Ask for a second independent specimen with the same protocol. A destructive post-cycling volume needs a documented transform and uncertainty against pre-sectioning images. A different particle cannot supply the missing geometry.

## 3. Can normal resistance be identified?

Prioritize one resolved boundary at a known normal direction in a bicrystal or registered polycrystal. Measure composition or chemical potential on both sides with a common calibration and determine the independent through-current on the same physical facet. Report the sign convention, area, interfacial storage and lateral current. Acquire both normal and tangential forcing and repeat at matched 20%, 50% and 80% filling on both branches. Use a known small perturbation about each state and include ±1 °C temperature control. Measure bulk directional diffusivity and surface exchange on matched controls. Keep an independent estimate of tangential transport.

Aim for ≤50 nm spatial sampling near the boundary with at least three resolved points in each grain to extrapolate limiting values. Report the effective spatial resolution separately, exclude partial-volume points and model convolution. A nanometre-wide interphase may demand higher resolution. Acquire at least ten samples over the fastest relaxation and synchronize the current. Test practical precision against the [profile calculation](../data/profile_summary.csv) before quoting a resistance interval. Its noise settings are hypothetical. At present even the base joint-information scenario does not reach the reference criterion over the local range.

## 4. What is needed before an electrode simulation?

Resolve the particle-scale tests above, then quantify particle packing, contact area, electrolyte connectivity, concentration-dependent coefficients, local reaction rates and state-dependent crack wetting. A single open slot in a well-stirred reservoir cannot establish how much electrolyte reaches a particle interior under cell load. Test measured current relaxation under the same forcing before using any quantitative comparison with NMC532. Hold back at least one independent electrode for validation.

