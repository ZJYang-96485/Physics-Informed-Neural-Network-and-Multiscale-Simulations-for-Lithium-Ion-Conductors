# Measured geometry and local flux verification

## One registered section

The direct 23S reconstruction reproduced every archived grain label and grain rotation. Of 268,951 pixels, 175,805 were indexed and 146,026 remained after removing small components. There were 1,705 grains including scan-edge grains, 1,605 interior profiles and 1,463 contact pairs. The observed diameter Q10/Q50/Q90 was 0.21851/0.36996/0.70693 µm. The median moment aspect ratio was 1.644. The total staircased contact length was 319.30 µm, with 3.30% below 15° full disorientation. Median full disorientation was 62.30° versus a median pole gap of 49.10°. These are distinct crystallographic quantities.

Using 3° and 10° instead of 5° gave 1,616 and 1,575 interior profiles. A mean angular deviation filter ≤1° at the original threshold reduced that count to 1,486. Eight-neighbor connectivity gave 1,668. Edge exclusion and the minimum component size mean that more connections need not reduce the retained count. No new specimens arise from threshold changes.

### Where the generator works

Historical nine-domain parents retain nine sites and 21–24 contacts. The pooled median across all their sections at −¼ pixel is 1.448 µm, 3.92 times the observed median. The masked-envelope comparison holds total volume, distance metric and sampling pitch fixed. The following values summarize the 16 network-placement combinations of the eight blind seeds. Each row gives the median of each per-placement quantile. Pass counts require the same parent to meet all three limits at both placements.

| Generator and normal | Q10, µm | Q50, µm | Q90, µm | Passed |
|---|---:|---:|---:|---:|
| Uniform pooled | .2326 | .3568 | .5499 | 0/8 |
| Weighted pooled | .2257 | .3656 | .7058 | 8/8 |
| Weighted x | .2185 | .3192 | .6077 | 0/8 |
| Weighted y | .2394 | .4184 | .8435 | 0/8 |
| Weighted z | .2459 | .4260 | .8541 | 0/8 |

Eight-neighbor scoring preserved 8/8 and 0/8 pooled results. The weighted diagram has a median of 683.5 surviving sites, 3,892 contacts and 392.2 µm² grid interface area, versus 800, 5,010.5 and 493.0 µm² for uniform. Half-integer medians summarize integer counts. The model contracts the distance metric along x, elongating grains along x. A cut perpendicular to that axis tends to be smaller. The pooled distribution conceals those directional differences. Only one native measurement plane exists. Comparing all three normals to it is a sensitivity check and cannot establish the real three-axis distribution.

**Shape and texture remain unresolved.** Across 24 blind network-normal combinations at −¼ pixel, the median of the weighted directional aspect medians was 2.34. The median of the directional size medians changed from 0.418 µm to 0.460 after symmetry-aware merging and to 0.343 after also imposing missing-index masks. These equally weighted medians differ from the pooled profile statistic by construction. The measured grain-weighted second pole moments were (0.333, 0.343, 0.324), whereas synthetic volume-weighted moments averaged (0.190, 0.342, 0.468). Different weights and depth assumptions prevent a matched texture claim. The nine-pole assignment can even give neighboring sites exactly the same orientation while the transport model retains a resistive seam. Contact identity is an assumption.

## A conserved solution can still miss local current

The main solve table contains 461 integrations, including paired repeats. The 320 panel solves comprise 40 parents × 2 histories × 4 integrations, including a repeated coarse result for checking. There are also 30 three-solve supplemental cases, two three-solve predefined refinements, 18 temporal checks and nine three-solve post-lock arms. Replays, the earlier 24Q demonstration, development timing and solver-order equivalence checks are separate. This is a computational count, never a sample size.

Across those 461 integrations, occupancy stayed between 0.790754 and 0.795036. The largest of the five native checks was 4.44 × 10⁻¹⁵, the independent local face residual reached 3.55 × 10⁻¹⁸ in solver units, the scaled source residual reached 1.52 × 10⁻¹² µA, integrated face mismatch reached 3.55 × 10⁻³⁰ A and the largest rest change in mean filling was 2.11 × 10⁻¹⁵. See `tables/field_solves.csv`. At 242 s the original 25 nm window carried +0.14142 and −0.14142 fA on different port faces despite zero net current. Local relaxation can continue at fixed inventory.

| 50 vs 25 nm | Event, s | Histories | Vector, angle, coverage and loaded tail pass | Median vector error | Median z error | Full component pass |
|---|---:|---:|---:|---:|---:|---:|
| Site 5, four windows | 240 | 8 | 8 | 2.14% | 27.58% | 0 |
| Site 5 | 242 | 8 | 8 | 2.68% | 27.56% | 0 |
| Power training | 240 | 48 | 44 | 3.13% | 29.74% | 0 |
| Power training | 242 | 48 | 42 | 3.55% | 29.48% | 0 |
| Power blind | 240 | 16 | 16 | 3.08% | 31.51% | 0 |
| Power blind | 242 | 16 | 16 | 3.45% | 32.48% | 0 |
| Uniform shift | 240 | 16 | 8 | 4.95% | 32.06% | 0 |
| Uniform shift | 242 | 16 | 6 | 5.11% | 32.48% | 0 |

All 16 blind x components met the screen at each time. Only 5 and 4 blind y components did. At load two blind z components had small absolute impact but remained unresolved in relative terms. Blind angular coverage was 100% at 240 s, with a median angle of 0.97°. The median share of squared discrepancy from z alone was 38.3%. The primary vector statistic weights the strong x component heavily. Independent checks are necessary.

### Resolution and localization

All 80 synthetic panel histories and 8 measured-window histories passed the native 50 nm half-step screen at both 240 and 242 s. Refining time had its larger impact after interruption. On the 25 nm grid, the 242 s native vector difference decreased from 2.013% to 1.045% for the triple and from 1.247% to 0.648% for power 240700 when the pairs of steps changed from 0.5/0.25 s to 0.25/0.125 s. In the homogeneous analytic slab the 25 nm x-flux RMS discrepancy at 242 s decreased from 0.00357 to 0.00179 to 0.000877 µmol m⁻² s⁻¹ with successive halvings. Halving space alone at 0.5 s increased this discrepancy from 0.00303 to 0.00357. Opposing biases can conceal errors.

At 25 versus 16.67 nm on common 50 nm support the predetermined triple A vector discrepancies were 0.708% and 0.914% at load and at 242 s, with z discrepancies 5.67% and 5.57%. Power 240700 A gave 1.214% and 1.406% with z discrepancies 8.37% and 7.69%. All four comparisons met the component and aggregate screens. This establishes narrower agreement of restricted averages. Subcell peaks and full-domain convergence remain open.

**Exploratory extension.** Nine additional blind histories finished before the second RAM hold. Six met every field screen at 240 s and seven at 242 s on the finer pair. Median z discrepancies were 8.79% and 8.57%, with maxima 10.86% and 10.43%. The incomplete nonrandom subset contains just four complete pairs plus one A history. No further shift parent was resolved at 16.67 nm. Of the 50 nm cells, a median 28.1% touched a grain interface. They contributed median shares of 90.5% and 91.0% of the remaining squared z discrepancy. The corresponding reacting-skin shares were 24.9% and 6.4%. The masks overlap and both native depth layers touch an insulating cap. These values prioritize interface resolution. They cannot establish physical grain-boundary resistance. See `tables/post_local.csv`.

### Physical assumptions at fixed drive

The original Site 5 window used the full 16 × 16 map. Each number below is a 25 nm, 0.5 s history A diagnostic at 240 s. Lag is in mol m⁻³, current density in A m⁻², potential in mV and RMS z flux in µmol m⁻² s⁻¹. The signed error checks remain attached to these cases.

| Input | Lag | Top 5% | Rise | RMS z |
|---|---:|---:|---:|---:|
| Isotropic, 48 nm | 20.807 | .03004 | 3.0347 | numerical zero |
| Isotropic, 240 nm | 21.361 | .03013 | 3.0435 | numerical zero |
| Rotated r = 8, 48 nm | 29.074 | .03748 | 3.1655 | .00604 |
| Rotated r = 8, 240 nm | 29.553 | .03732 | 3.1731 | .00326 |
| Half D₀, 24 nm | 53.932 | .03998 | 3.5588 | .00658 |
| Double D₀, 96 nm | 15.346 | .03481 | 2.9483 | .00499 |
| Diagonal tensor | 23.428 | .03024 | 3.0762 | numerical zero |
| Nearest axis | 22.791 | .03076 | 3.0661 | numerical zero |
| Exchange the two grain rotations | 95.285 | .03714 | 4.2130 | .01268 |

At equal dimensional resistance, bulk diffusivity strongly changes lag. Suppressing off-diagonal coupling eliminates virtually all z transport in this extrusion. A 180° rotation with the port exchanged and a z reflection of the synthetic crop both preserved transformed signed components within 1.6 × 10⁻¹³ µmol m⁻² s⁻¹ for 25 nm views. The original-window 50, 100 and 200 nm depths gave z RMS values 0.00228, 0.00604 and 0.00976. The synthetic comparison increased from 0.01270 to 0.02325 upon doubling layer thickness. Depth and sampling are distinct from numerical refinement.

The ±¼-pixel placement check used the development parent and the first two training seeds, with both histories. The development lag differences were −1.523 and −2.184 mol m⁻³. Its resolved top-current difference changed in magnitude from 388 to 767 µA m⁻². Both training parents' hot-current differences were below the corresponding allowances at both placements. Do not infer a stable sign from those cases. The 24Q demonstration also reproduced its five steady cases, three original results, two physical controls and twelve matched pulses. See `evidence/demo.txt`, `data/diagnostics.json` and `tables/field_tests.csv`.
