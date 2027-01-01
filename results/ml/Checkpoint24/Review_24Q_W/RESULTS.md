# 24Q | What equal reactive area does and does not control

## Two questions give different answers

**Where the particle reacts affects simulated voltage and local flux.** Moving reactive area from the exterior into an existing slot reduced the predicted positive-electrode potential at 240 s for both orientation assignments under all three equal-area treatments. At the same inventory and current, the two assignments could move by different amounts. Their separation could therefore either narrow or widen. These comparisons concern a modeled 4 µm particle, without a resolved electrolyte or a calibrated full cell.

Eight synthetic networks each saw the same two histories. F uses a site-dependent slow-axis rule and R a seeded Cartesian assignment on the same grains. B blocks the slot. O wets the whole slot without losing any exterior. S wets the slot and suppresses the corresponding fraction everywhere on the exterior. P and N instead remove an equal area from opposite caps. See [structure and dimensions](figures/01_structure.pdf), [input register](MATERIALS_AND_STRUCTURE.md) and [equations and numerical gates](simulation/METHODS.md).

| Access change from B | Reactive area (µm²) | Lower potential for a fixed assignment | Narrower F–R gap | Wider | Unresolved |
|---|---:|---:|---:|---:|---:|
| O, extra area | 89.82127 | 32/32 | 16 | 0 | 0 |
| S, distributed | 74.84316 | 32/32 | 15 | 0 | 1 |
| P, remove +x cap | 74.84316 | 32/32 | 12 | 3 | 1 |
| N, remove −x cap | 74.84316 | 32/32 | 12 | 0 | 4 |

There are 32 single-assignment comparisons and 16 paired contrasts per row. Histories and masks repeat the same eight networks. Only four networks were unused in the screened project catalog. The generator, diffusivities and assumed kinetics are common to all. The counts describe these cases, without population confidence intervals. The [per-arm shifts](simulation/locations.csv.gz) and [numerical margins](simulation/margins.csv.gz) include both 64³ placements.

### Primary comparison at 240 s

Each Δ is the signed F−R potential difference. Negative Δ favors F under the narrow criterion of lower charging potential at fixed current. Point estimates use placement 0. The interaction is ΔS − ΔB. The reduction is |ΔB| − |ΔS|. The interval spans both placements plus mesh, time and algebra allowances. The last column separately requires the post-swap sign to clear its own numerical allowance. Units are µV.

| Network | History | ΔB | ΔS | Interaction | Reduction | Numerical range | Lower after S |
|---|:---:|---:|---:|---:|---:|---:|:---:|
| D48 | A | −234.90 | −67.22 | +167.68 | +167.68 | +138.04 to +197.29 | F |
| D48 | B | −274.38 | −77.38 | +197.00 | +197.00 | +168.04 to +225.83 | F |
| D240415 | A | −150.84 | −37.18 | +113.67 | +113.67 | +87.66 to +139.64 | F |
| D240415 | B | −179.25 | −42.51 | +136.74 | +136.74 | +110.89 to +162.52 | F |
| D240416 | A | +31.49 | −8.50 | −39.98 | +22.99 | −3.45 to +47.85 | Unresolved |
| D240416 | B | +43.79 | −14.23 | −58.02 | +29.55 | +3.32 to +54.36 | Unresolved |
| D240417 | A | −233.19 | −23.93 | +209.26 | +209.26 | +181.83 to +236.36 | F |
| D240417 | B | −270.55 | −31.39 | +239.16 | +239.16 | +211.99 to +266.13 | F |
| D240418 | A | −48.84 | −3.22 | +45.61 | +45.61 | +19.35 to +71.78 | Unresolved |
| D240418 | B | −58.00 | +0.29 | +58.29 | +57.70 | +32.38 to +83.50 | Unresolved |
| D240419 | A | −35.56 | −6.64 | +28.92 | +28.92 | +2.74 to +55.33 | Unresolved |
| D240419 | B | −41.05 | −9.39 | +31.66 | +31.66 | +6.25 to +57.39 | Unresolved |
| D240420 | A | −90.15 | −21.61 | +68.54 | +68.54 | +40.70 to +96.52 | F |
| D240420 | B | −105.77 | −18.38 | +87.39 | +87.39 | +60.51 to +114.57 | F |
| D240421 | A | −54.27 | −24.95 | +29.32 | +29.32 | +5.80 to +53.62 | F |
| D240421 | B | −63.09 | −29.39 | +33.70 | +33.70 | +10.46 to +57.75 | F |

The finest meshes agree on **shrinkage under both histories for all four new networks**. D240416 A remains unresolved. D240418 B illustrates why a small difference can be unreliable even as its reduction is clear. The signed contrast changed from +0.29 to −0.12 µV between placements. The distributed treatment gives no resolved reversal of preference. In contrast, P reverses preference for D240416 on both histories. N does so for D240416 and D240418 on both histories and D240420 on B.

### Holding area fixed does not isolate the slot

On D240419 B, F−R went from −41.05 µV in B to −9.39 µV in S and −71.69 µV in P. The two swaps differ only in the exterior activity distribution. The reduction was +31.66 µV in S and −30.64 µV in P. In D240416, P enlarged the gap by 32.51 µV on A and 34.80 µV on B while also reversing its sign. All three widening results survived the registered numerical screen. [Figure 4](figures/04_location.pdf) shows every network and both histories.

The strongest separate location control leaves the slot inert throughout. H and L respectively remove the positive and negative x caps, fixing the reduced exterior area at 59.86505 µm². L−H changed the signed F−R contrast beyond numerical allowance in **8/8** comparisons across D48, D240416, D240418 and D240419. The shifts ranged from −68.13 to +156.11 µV at placement 0. The distributed exterior-only sham Y also differed from H in all eight. Between the two wetted caps, N−P changed the F−R contrast in 13/16 cases. Exterior location is consequential even without any internal reaction. A single slot-versus-blocked difference therefore cannot attribute the full effect to internal wetting.

## How the field enters the potential

Each history extracts the same charge. Mean Li fraction falls from 0.794962 to 0.793207. The final layer current is 0.5 mA, equivalent to 1.82408 pA for a modeled particle. Matched active area fixes the mean outward flux at 0.25260 µmol m⁻² s⁻¹. Local current can still concentrate where transport sustains surface Li. At placement 0 the slot carried 16.40–24.48% of loaded S current across arms, against 20.01% of active area.

The kinetic law links the face state to one common potential. In the distributed swap, the mean-state uniform term cancels against B. In [the voltage accounting](simulation/components.csv), the change in the equilibrium term at the active-surface mean spanned −419.35 to −137.40 µV across F and R including both placements. The mean-state change in the exchange term was +0.19 to +0.58 µV and the heterogeneous remainder stayed below 0.03 µV in absolute value for individual arms. This close correspondence follows the assumed linear equilibrium slope and the small loading. It is not an independent test of that slope.

[Two detailed examples](simulation/partition.csv) separate the retained exterior from the newly weighted slot. The counterfactual reference is the blocked exterior mean. These are terms in a weighted mean, not separate interventions.

| F assignment, A | Slot share of current | Retained exterior term (µV) | New slot term (µV) | Total S−B (µV) |
|---|---:|---:|---:|---:|
| D48 | 17.64% | −146.61 | −13.74 | −160.13 |
| D240416 | 22.20% | −193.09 | −69.50 | −262.24 |

The retained exterior accounts for most of the mean-state shift in both examples. The two terms sum to the equilibrium component alone. [Figure 2](figures/02_surface.pdf) uses common linear scales for outward flux and concentration. The active area on each exterior facet is fractional in S. Visible colors show active density, without assuming resolved microscopic islands. Camera rays intersect the slotted extrusion and retrieve values from the corresponding numerical faces.

[Figure 3](figures/03_section.pdf) keeps Cartesian signs. It uses a common inverse hyperbolic sine color scale with a linear width of 0.003 µmol m⁻² s⁻¹ to show weak flux around zero without clipping peaks. The lower-x trace in D48 F ranges from −0.317 to +0.129 in B and −0.214 to +0.103 in S, in µmol m⁻² s⁻¹. Color is the signed component at the midplane. The cell concentration is 31.25 nm on the negative side. [Eight saved sections](simulation/planes.npz) include R and both traces across sheet contacts. The plots show reference fields on one discretization. The voltage allowances do not certify each local flux value.

### Interruption and recovery

With unchanged bulk state, the first zero-current solution contains opposing reactions. For S, outward and inward totals had equal magnitude 0.185–0.292 pA across the 32 placement-0 arms. Slot current could be negative or positive (−0.025 to +0.074 pA). Zero net current does not immobilize Li. Loaded-to-zero potential drops were 811–844 µV for S, yet none of the 16 F−R **jump differences** resolved. A sample taken on the wrong side of interruption could overwhelm the target.

Over +2 to +120 s the decay was 270–425 µV for S against 408–659 µV in B. F−R recovery signs cleared the numerical test in 3/16 S comparisons and 12/16 B comparisons. Starting at +10 s increased these to 9/16 and 16/16. The earlier state is more sensitive to discretization. These endpoints were kept separate from the loaded decision. [Endpoint components](simulation/endpoints.csv.gz) allow reanalysis.

## Numerical resolution and dependence on assumptions

The compact event archive has 1,515 unique arms. It contains 1,327 fresh direct solves and 188 retained 24P controls. Four of the 192 reusable historical controls were replayed for matched sections. The historical comparisons agreed on all 240 checked numerical summary values to within 4.74 × 10⁻¹⁰ µV before CSV rounding. Six independent bath eliminations agree to within 1.60 × 10⁻⁷ µV. Eight tighter solves checked the algebra floors. In 1,390,320 represented accepted steps there were zero adaptive rejections. Maxima were 2.45 × 10⁻⁹ for local residual, 2.78 × 10⁻⁹ for sheet residual, 2.00 × 10⁻⁸ for kinetic residual, 1.85 × 10⁻¹⁴ for normalized inventory error and 6.08 × 10⁻²⁷ A for fixed-current mismatch, rounded. See [arm diagnostics](simulation/arms.csv.gz), [independent controls](simulation/controls.json) and [failures](FAILURES.md).

For S the mesh contribution to the F−R load allowance was 8.62–11.84 µV. Moving the grid added 4.08–6.10 µV and halving the step added 0.14–0.19 µV. Grid effects dominate the tested time-step effect. This is a finite sensitivity study. No extrapolated continuum truth was established.

The separate [32³ challenges](simulation/coarse.csv.gz) show why parameter uncertainty matters. Using 73 µm instead of 74 µm increases extraction per active volume by 1.37% at fixed layer current. It increased the reduction by 0.37–2.75 µV in four exposed comparisons. The benchmark remains at 74 µm. The D240416 B reduction was 33.27 µV at baseline, 86.90 and 4.95 µV at 0.5× and 2× diffusion, 59.49 and 25.82 µV at 0.1× and 10× exchange, and 19.52 and 60.20 µV at 0.5× and 2× slope. These are one-at-a-time challenges, not uncertainty distributions or qualified fine-grid effects.

## The experimental bridge

[Site 5](ebsd/EBSD.md) carries measured NMC811 crystal rotations into a continuous tensor calculation with the electrochemical pulse law. Replacing the full tensor with the nearest slow axis lowered the predicted 240 s rise by 99.55 µV in the original section. Moving the same reacting area on the same external face gave effects of opposite sign in two windows. At fixed orientation counts, moving access from one face to the other also reversed the assignment ranking in the balanced window. The original and nearby windows, rotations, numerical refinements and depth variants all derive from **one section**. [The four plates](ebsd/Site5.pdf) include signed vector components, depth dependence and the same-normal masks. The exposed square windows do not establish the topology of a real slotted particle.

[Detector results](detection/RESULTS.md) concern observation of the paired difference of magnitudes. [Measured pulses and full cells](experiment/README.md) test existing electrical and transport descriptions in two distinct retrospective settings. Their specimen identities do not link to Site 5. An instrument passing the synthetic detector would still leave that gap. [24R](experiment/MEASUREMENT.md) should measure the missing links before optimizing a surface arrangement.
