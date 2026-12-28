# D116R | Registration can overwhelm the wall signal

**Treat the 900 s result as sensitive to image alignment.** At ±10 nm independent offsets, the fully accessible slot retains a positive contrast after numerical allowances. Reducing its exchange coefficient to one quarter while holding wet area fixed makes the sign unreliable. Use repeated images of the same state with fixed fiducials and independent path-length calibration before comparing mechanisms.

[Registration maps](figures/01_registration.pdf) · [Exchange and thickness](figures/02_sensitivity.pdf) · [Unchanged-image control](figures/03_artifact.pdf) · [Equations](Methods.md) · Replay instructions

## What changed

All numbers below are simulated concentrations in mol m⁻³. Each row compares an active slot to the same void with blocked walls. The first difference is the shifted-history minus reference-history projected concentration. The second is its near-slot mean minus its far-field mean. The last difference compares the two wall states. Masks are fixed on the physical sample. Positive margins retain the aligned sign after the sum of observed mesh and time movements. The common-shift column moves the modified history by the same amount in both wall runs. The independent columns allow unequal shifts.

| Wall | Time (s) | Aligned signal | Common ±25 nm margin | Independent ±10 nm margin | Independent ±25 nm margin |
|---|---:|---:|---:|---:|---:|
| Full | 800 | 193.07 | 191.33 | 144.78 | 77.15 |
| Full | 850 | 132.10 | 130.67 | 82.97 | 13.65 |
| Full | **900** | **95.43** | **94.09** | **45.59** | **−24.84** |
| Quarter | 800 | 66.69 | 64.17 | 17.15 | −53.37 |
| Quarter | 850 | 47.91 | 45.68 | −2.32 | −74.36 |
| Quarter | **900** | **35.89** | **33.61** | **−15.21** | **−88.48** |

[All margins](data/fine_minima.csv) · [All 294 offset combinations](data/fine_pair_grid.csv) · [Nominal error components](data/fine_nominal.csv)

**Full exchange.** Of the 49 simulated shift pairs at 900 s, two lose a positive margin. At open −25 nm and blocked +10 nm, the raw contrast is still +4.38, but the margin is −0.10. At open −25 nm and blocked +25 nm, the raw contrast itself reverses to −17.76. A common shift through ±25 nm leaves at least +94.09. The 800 s and 850 s observations are secondary clocks. They cannot replace the prespecified 900 s result.

**Quarter exchange.** This new direct sensitivity uses the same slot area, with its Robin exchange coefficient reduced to 0.25 of the exterior value. The aligned 900 s signal is 37.61% of the full result. Scaling the full result by one quarter would predict only 23.86. At independent ±10 nm, the worst raw value reaches −11.41. Even before any thickness bias, 13 of the full 49 shift pairs lose a positive margin and 11 change raw sign. Changing the wall law changes the experiment's alignment requirements.

**Thickness.** At independent ±10 nm, a shared ±25 nm path bias leaves a full-exchange margin of +45.44, close to +45.59 without bias. Independent signed biases of that magnitude on the two modified-history images reduce the margin to +18.39. The weaker case is already unresolved at ±10 nm. At independent ±5 nm, its margin is +9.34 with no path error, +1.98 with independent 5 nm path biases and −5.39 with 10 nm biases. These finite perturbations bracket selected calibration errors. They do not define a continuous tolerance, a detector specification or a statistical interval.

[Full exchange sensitivity](data/thickness.csv) · [Quarter exchange sensitivity](data/fine_thickness.csv)

## What the earlier study missed

The 64³ raw estimate under opposing 25 nm shifts stays positive at +7.86 for full exchange. The 160³ result changes sign. Even the nominal coarse estimate looks plausible at +97.56 against +95.43. At 32³, one or both shifted images lose support on 48 of each 49 pairs, so the coarse calculation cannot supply a grid-qualified margin at nonzero offsets. A good nominal prediction cannot certify an image under registration error. See [coarse control](data/coarse_minima.csv) and [every support loss](data/coarse_support_loss.csv).

**Exploratory mechanism check.** Decompose each difference into a pair that moves together and a shifted copy of the unchanged reference image. The first term isolates the modified-history contrast under a known common displacement within each wall. The second term measures the apparent contrast created by moving a fixed image relative to itself.

$$C_M(d)-C_{Rb}(0)=\left[C_M(d)-C_{Rb}(d)\right]+\left[C_{Rb}(d)-C_{Rb}(0)\right].$$

At the adverse full-exchange pair (−25,+25) nm, the two contributions are +100.10 and −117.86, summing to −17.76. For quarter exchange at (−10,+10) nm, they are +38.18 and −49.59, summing to −11.41. The corresponding history differences retain their sign when each pair moves together. This algebraic control uses known shifts. It does not establish that the original observations can be corrected from image intensities alone. It also cannot identify signed 3D flux directions. See the [component ledger](data/artifact_pairs.csv), [summary](data/artifact_summary.csv) and [identifiability argument](Methods.md).

## Evidence and limits

The original 24L-W D116R camera data reproduce all 42 wall-region entries, 147 paired shifts and 24 minima within 7.25 × 10⁻¹³ mol m⁻³. The retained 160³ comparisons were admitted in the original archive. The primary local-field mesh choice was different. The 160³ camera test is a fixed imaging sensitivity. It does not change the earlier signed-field decision.

New single-worker CPU simulations cover 18 coarse controls and six fine quarter-exchange trajectories, totaling 5,784 implicit steps. The paired 128³/5 s, 128³/2.5 s and 160³/5 s quarter-exchange simulations were added after the 64³ timing pilot. This exploratory extension had a separate protocol lock before assessing any new quarter-exchange projection results. It checks conservation and projection movement without full 3D vector admission. Earlier B and O camera inputs were reused. D116R was chosen because its adverse result was known. All tests involve **one exposed simulated network and zero new parents**.

Across all new trajectories, maximum inventory error was 2.95 × 10⁻¹⁴ or less in fractional occupancy, maximum normalized bulk and sheet defects were below 2.75 × 10⁻¹², and maximum relative balance error was below 6.08 × 10⁻¹³. Coarse B and O native snapshots agreed within 0.00189 mol m⁻³ pointwise, including float32 storage precision. The 48 supported camera comparisons agreed within 5.60 × 10⁻⁵ mol m⁻³. The script retained all 54 unsupported 32³ single-wall shifts. One path separator mismatch in the initial ledger preflight was corrected before the protocol lock. No numerical acceptance threshold changed.

Summed worker time including setup and verification was 11,069.79 s wall and 10,976.42 s CPU. Peak working set was 1,515.52 MiB. Camera postprocessing, plotting and wrapper time are separate. No GPU was used.

[Coarse trajectories](data/coarse_traces.csv) · [Fine trajectories](data/fine_traces.csv) · [Field control](data/coarse_camera_replay.csv) · [Protocol](Protocol.md) · [Fine extension](Fine_extension.md) · [Post hoc control](Artifact_protocol.md)

## Figure captions

**Figure 1. Opposing image displacements can change the measured sign.** Panels a–c show the spatial interaction at 900 s from 160³ projected fields. The solid and dashed contours mark the near and far thresholds, with 2,002 near pixels and 12,388 far pixels on the native camera grid. Gray pixels have insufficient solid path. The shared color scale saturates at ±525 mol m⁻³, affecting 0.38% of displayed valid pixels. Panels d–f show all 49 offset pairs at each clock as discrete categories. The box encloses independent ±10 nm, the dashed diagonal uses a common displacement and crosses mark a nonpositive numerical margin. Sources are camera maps and [paired offsets](data/pairs.csv).

**Figure 2. Weak slot exchange requires tighter registration.** Panel a compares signed signals for two exchange strengths on identical wet area. Bars are the sum of mesh and time movements over both walls. Panel b shows the minima under common and independent shifts at 900 s. Panels c and d impose equal additive path errors or independently signed errors on the two modified-history images, retaining independent ±10 nm shifts. The path error applies only to the measured denominator. Sources are the [nominal signals](data/fine_nominal.csv) and the two thickness tables above.

**Figure 3. An unchanged-image control isolates the registration artifact.** The active-wall image moves by d and the blocked image by −d. For the full and quarter cases at 900 s, the black apparent signal is the sum of the blue and orange contributions. The orange term can exceed the entire history effect. Bars report numerical movement per term. The comparison was added after seeing the historical result. Source is [the algebraic decomposition](data/artifact_pairs.csv).
