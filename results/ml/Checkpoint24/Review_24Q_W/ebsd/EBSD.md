# Site 5 · measured orientations under a prescribed surface current

[Figure plates](Site5.pdf) · [Crystallography](grains.csv) · [Numerical checks](quality.json) · [Offline replay](#reproduce-offline)

**The assignment of measured grain orientations can reverse the voltage ranking when access changes.** On the balanced pair, moving the wet face across the patch reversed the ranking under both histories. Under history B the gap widened. The 24F crop and its neighbor gave a different result. They exchanged equal-count grain orientations across crops. That preserves the combined orientation distribution and changes the local texture of each crop. These tests concern where an assumed exterior surface reacts. Neither contains the 24P particle slot.

## From the archived section to voltage

The five complete archived steady fields, including all signed components, replayed within 1.29 × 10⁻¹³ in normalized units. At the original mesh and finite resistance, normalized x conductance was 0.70806 with the full tensor and 0.80067 after deleting its mixed entries. Refining the full mesh gave 0.71499.

All 11 × 3 pulse settings reproduced their supplied event voltages to within 2.57 × 10⁻¹⁰ µV. A second time integrator using the forward kinetic law agreed with the supplied solver within 2.31 × 10⁻¹⁰ µV. Their 240 s fields differed at most 1.12 × 10⁻¹⁶ in occupancy and 7.09 × 10⁻¹⁴ µmol m⁻² s⁻¹ in flux. This verifies implementation on the assumed patch.

| History A, 240 s | Full tensor | Diagonal only | Nearest axis |
|---|---:|---:|---:|
| Voltage above 4 V (µV) | 3168.22 | 3077.02 | 3068.68 |
| RMS of y flux (µmol m⁻² s⁻¹) | 0.03754 | 0.00645 | 0.01512 |

The original full solve had 3.20349 × 10⁻¹⁵ mol remaining, mean occupancy 0.79320724 and wet-surface lag 29.24 mol/m³ at 240 s. The +2.39886 fA extraction then switched to +0.14528 and −0.14528 fA opposing exchange at unchanged inventory. Voltage fell immediately by 984.64 µV and declined another 319.89 µV from +2 to +120 s.

Full minus nearest was +99.55 µV. Halving the step gave +99.56 µV and halving the voxel side gave +99.43 µV. History B yielded +124.99 µV. Under isotropy the contrast vanished. At ratio 1.5 it was +12.07 µV. Halving or doubling fast diffusivity at fixed ratio gave +155.80 or +56.86 µV. The measurement supplies orientation. The eigenvalues remain assumed.

## Moving access from +x to −x

Each entry is ordered minus permuted voltage in µV at 240 s, at 25 nm and 0.5 s with depth 0.10 µm. Reduction means the magnitude on +x minus the magnitude on −x. A positive value means a smaller gap on −x. The last column is a deterministic numerical range from [per-arm movement](effects.csv).

| Window | History | +x | −x | Reduction | Numerical range |
|---|---|---:|---:|---:|---:|
| Original | A | −460.17 | −89.29 | +370.87 | +347.68 to +394.07 |
| Original | B | −603.54 | −172.78 | +430.76 | +402.41 to +459.11 |
| Nearby | A | +481.36 | +249.16 | +232.20 | +207.05 to +257.36 |
| Nearby | B | +636.63 | +332.62 | +304.01 | +273.98 to +334.05 |
| Balanced | A | −35.77 | +38.32 | −2.55 | −22.64 to +17.54 |
| Balanced | B | −23.02 | +50.62 | −27.60 | −51.42 to −3.77 |
| Three grains | A | +1.01 | +0.80 | +0.21 | −11.51 to +11.93 |
| Three grains | B | +1.13 | +1.00 | +0.13 | −11.71 to +11.97 |

The two signs are individually resolved for the first three windows. Neither sign is resolved in the three-grain example. For each contrast, sum the absolute mesh change, half-step change and 0.001 µV per participating arm. Require the fine value to exceed this allowance in magnitude and retain the same sign in all three numerical settings. The range applies only to those perturbations. All windows are related observations.

## Limits on spatial interpretation

- [Combined audit](quality.json) across 33 forward reference cases and 256 extensions found mean inventory error ≤3.34 × 10⁻¹⁵ in occupancy, maximum inverse kinetic error ≤2.00 × 10⁻¹⁵ V, normalized local face or balance error ≤5.48 × 10⁻¹⁸, and global occupancy between 0.79069 and 0.79502. Net rest exchange in the extensions stayed below 9.59 × 10⁻¹⁵ fA.
- At 240 s the largest RMS vector difference divided by fine-field RMS was 3.84%. The **z component moved by up to 38.61%**, with maximum absolute RMS change 0.00568 µmol m⁻² s⁻¹ across the cases. At +2 s the vector change reached 4.35%. Half-step vector changes were at most 0.069% and 1.89% respectively. The maps illustrate possible local patterns. Individual z values remain especially sensitive.
- Replacing grain means with pixel rotations moved 240 s voltage by up to 4.20 µV. Across depths from 0.05 to 0.40 µm the balanced B reduction ranged from −27.61 to −21.58 µV at 50 nm. A midplane seam retaining the same rotations moved voltage by +0.24 to +2.77 µV. Opposite inclinations gave differences from −9.08 to +52.36 µV. The last two are exploratory topology tests at 50 nm.
- [Physical controls](controls.json) give unit normalized conductance in a homogeneous slab and a voltage mismatch below 3.53 × 10⁻¹¹ µV under a rigid 180° rotation with matched loading. The solver does not establish the missing 3D microstructure, surface accessibility, kinetics or experimental voltage. Testing transfer requires independently mapped specimens paired with their own reference-electrode traces.

## Relocating the wet patch on the same +x face

The [supplement](halves.json) kept the normal, total current, inventory and wet area fixed. It exposed either y below the midpoint or y above it. All other faces were inert. The original masks were 0.040 µm² each, both wholly on grain 26712. The balanced masks were 0.035 µm² each. The lower patch covered only grain 30803. The upper patch split 4/7 on 30803 and 3/7 on 36205.

| Upper minus lower at 240 s (µV) | Full, finite resistance | Full, zero resistance | Isotropic, finite resistance |
|---|---:|---:|---:|
| Original A | −886.48 ± 24.69 | −889.98 ± 25.34 | +6.53 ± 9.54 |
| Original B | −1159.85 ± 28.54 | −1168.48 ± 29.48 | +7.03 ± 10.06 |
| Balanced A | +161.63 ± 44.80 | +124.59 ± 51.82 | +6.89 ± 10.52 |
| Balanced B | +185.34 ± 55.92 | +142.28 ± 66.12 | +6.65 ± 10.77 |

Values use the same numerical screen as the opposite-face test. In the original window the shift survives even when both wet patches touch the same grain. A full tensor couples extraction along x to transport along y. The asymmetric remote grain also affects redistribution. The sign reverses in the balanced window. The homogeneous isotropic control matched under reflection to within 3 × 10⁻¹¹ µV. With finite interface resistance the isotropic differences remained unresolved. Subtracting that isotropic signal left the sign unchanged in every full case. The additional interaction of resistance and anisotropy was unresolved.

In the balanced window the full ordered minus permuted gap **grew** from +165.10 to +295.21 µV for A and from +269.85 to +456.67 µV for B. Magnitude reductions were −130.11 ± 89.25 and −186.82 ± 106.60 µV. The response to relocation under the permutation alone was unresolved under both histories. Pixel-wise rotations changed individual arm voltages by at most 4.27 µV relative to grain means. Mean inventory error was at most 3.45 × 10⁻¹⁵ across all 132 arms. See [arm values](half_arms.csv.gz), [924 events](half_events.csv.gz), [contrasts](half_effects.csv) and [signed slices](half_views.npz). Each result is a model prediction on one measured section.

## What came from the microscope

Gott et al., [Battery Imaging Library, raw NMC811 EBSD](https://doi.org/10.5281/zenodo.18037709), CC BY 4.0. The packaged [site data](site.npz) contain derived Site 5 crops and excerpts of measured Euler angles and angular deviations. The associated [processed record](https://doi.org/10.5281/zenodo.18037703) and the raw record represent one specimen. The 23S processing used 5° neighbor segmentation and a minimum of 12 pixels per grain in the whole section. A small intercepted area inside a crop can have fewer than 12 pixels.

The 449 by 599 raster contains unknown pixels. We required complete indexed squares with no hole filling. [Source checks](sources.py) use native zero-based row and column, then transpose so the simulation has x along columns, y along rows. [Census](sources.json) counts include overlapping windows. Among 196 multigrain 16² crops, none of the 128 excluding the first four grain IDs has a pair occupying at least 51 pixels each with exactly equal areas. The nearby crop minimizes distance from the original among nonoverlapping 16² positions with at least eight pixels per included grain. The balanced crop is the largest such equal-pair example with distinct IDs among 14² through 16². The three-grain example is the sole 8² candidate after requiring at least five pixels per intercepted grain and an equal pair. These are purposeful geometry examples. They do not estimate prevalence.

| Window | Native row, column | Width (µm) | Pixels per grain | Orientation exchange |
|---|---|---:|---|---|
| Original 24F | 102, 286 | 0.80 | 214, 42 | Equal counts with nearby window |
| Nearby | 143, 264 | 0.80 | 42, 214 | Reciprocal with original |
| Balanced | 129, 511 | 0.70 | 98, 98 | Within window |
| Three grains | 38, 273 | 0.40 | 7, 7, 50 | Exchange the two sevens |

Every permutation preserves geometry and each grain's area. The first two preserve the area-weighted orientation distribution jointly. Individually their textures change. The last two preserve that distribution within each window. There is one deterministic assignment for each challenger. None are independent specimen draws.

[Reconstruction](texture.py) uses active intrinsic ZXZ in radians. It recomputes each grain representative over all its native pixels, taking the lowest angular deviation as the reference, matching one of six proper trigonal symmetry operations per pixel, then projecting the mean onto SO(3) by singular value decomposition. All nine match the archived rotations exactly on this replay. The third column is a c-axis pole a. Its sign can reverse without changing the tensor. [Grains](grains.csv) gives IDs, donors, c axes, angular diagnostics and the six independent normalized tensor entries.

## What was assumed

For each grain use $D_g=D_0 R_g \operatorname{diag}(1,1,1/r) R_g^\top=D_0[I-(1-1/r)aa^\top]$. The diagonal control deletes mixed entries, generally changing eigenvalues. The nearest control snaps the pole to the closest Cartesian axis. The native sensitivity rotates every pixel separately and keeps grain contacts fixed. Set $D_0=4\times10^{-15}$ m²/s, $r=8$, initial occupancy $X_0=0.7949617296261753$, capacity $C=63104$ mol/m³ and temperature 298.15 K. No migration barrier or tracer parameter is transferred here.

[24F assembly](bridge.py) uses unit width, cube side h and a cell plus six face traces. For each coordinate, G takes the difference of opposite traces and P their average minus the cell. With $T=D_g/D_0$, the matrix is $h(G^\top TG + 4P^\top\mathrm{diag}(T)P)$. Each resistive contact adds the two-trace Laplacian weighted by $h^2/\beta$. There is no tangential sheet. Preserve the original $\beta=0.06$ at width L = 0.80 µm and hold $\beta L=48$ nm at smaller widths. This length scales the assumed resistance. It is not a measured film thickness. For the steady diagnostic, fix X = 0.55 on the left and 0.45 on the right, insulate other faces, and divide normalized x throughput by area times 0.10 to obtain G.

The [pulse solve](pulse.py) uses $J=-C D_g\nabla X$, positive along each indicated axis, and $j=F J\cdot n$, positive outward. Enforce $C\partial_t X=-\nabla\cdot J$ by backward Euler. Only the indicated x face reacts. At that face the uniform bath voltage obeys

$$
j=4 i_0\sqrt{X_f(1-X_f)}\sinh[(V_s-U)/B],\qquad
U=4\,\mathrm V+(1\,\mathrm V)(X_0-X_f),\quad B=2RT/F,\qquad
\sum A_f j_f=I\,V_p/V_a .
$$

Here $i_0=1$ A/m², $F=96485.33212$ C/mol, $R=8.31446261815324$ J/(mol K), and $V_a=\pi(0.009)^2(74\times10^{-6})(0.77)(0.92)$ m³. $V_p$ is patch volume. The mA values describe the reference electrode. Patch currents are femtoamperes. A applies 1, 0.25 and 0.5 mA for 90, 90 and 60 s. B swaps the first two currents. Each removes 0.1425 C at electrode scale. The first interruption solve fixes the bulk bits and updates massless faces only, followed by 120 s evolution. Surface currents can have both signs at net zero. Cell vector components are reconstructed from opposite trace differences. Conservation uses native face derivatives including stabilization.

The independent time integrator shares the assembly and physical constants. For a trial surface it eliminates the single potential analytically by writing mean current as $a\sinh v+b\cosh v$ with $v=(V_s-4\,\mathrm V)/B$, then applies Newton updates to surface occupations. The supplied integrator instead solves the inverse kinetic law for currents and potential. The shared assembly limits what this cross-check establishes. Separate controls rotate both map and tensor by 180° around z while exchanging wet faces, and test an isotropic homogeneous slab with zero interfacial resistance.

Thickness sweeps use constant grain columns. The [23S stereology scenarios](stereology.csv) put the 1,605 interior grains' observed median section diameter at 0.370 µm. Different shape models give median volume-equivalent diameters of 0.300 to 0.393 µm. These set a scale for a 0.40 µm challenge. A diameter cannot identify column height or inclination. At fixed 0.40 µm, [extra topologies](volume.py) add a midplane resistive seam without rotating either side, or translate the footprint toward ±y by a nominal half pixel per z layer, about 26.6° from vertical. Centered offsets are rounded to whole pixels, extending edge labels where needed. Opposite tilts reverse the layer sequence with matched label counts. Relative to vertical columns, the shear can alter grain fractions and staircase contact area. The [prior tilt scenarios](tilt_priors.csv) motivate a stress test only. A single 2D section supplies no estimate of true inclination or 3D connectivity.

## Reproduce offline

Follow the enclosing review's resource guard, thread, cache and deadline rules. Commands below are relative to this directory in a guarded environment with Python 3.10+, NumPy and SciPy. Matplotlib is optional for the figure. All output paths must be new. There is no network access.

~~~powershell
python -B verify.py
python -B verify_halves.py
python -B demo.py
python -B halves.py --paired
python -B campaign.py --out $Fresh
python -B halves.py --out $Fresh
python -B verify.py --against $Fresh
python -B verify_halves.py --against $Fresh
python -B reduce.py
python -B figures.py $NewPdf
~~~

The short verifier checks the frozen solver inputs, recomputes the nine crystal means, checks the design, mean occupancy and signed currents, and recomputes effects from the stored arms. The demo re-solves the five steady configurations, the three A pulse controls using both kinetic formulations, two physical invariances and twelve paired A arms from the balanced crop. The paired half-face check re-solves the twelve balanced A assignment arms under both masks. The two full commands share a fresh directory and write distinct files. Without external data, steady checks compare the archived summaries. To repeat the original pixel-by-pixel comparisons, supply a local archive repository holding the pinned 24F commit or the exact 06_Section.npz bytes as the archive argument.

~~~powershell
python -B sources.py $ArchiveRepo
python -B demo.py --archive $ArchiveRepo
python -B campaign.py --archive $ArchiveRepo --out $FreshWithFields
python -B verify.py --against $FreshWithFields
~~~

[Source receipt](sources.json) identifies the 24F commit, member and 23S files. The optional first command checks against the 23S compact channels and the Git object in place. This solver uses the compact 23S channels. The separate [materials audit](../materials/native.py) checks them against the native H5OINA file. The supplement's unmodified [bridge](bridge.py), [summary](summary.csv) and [targets](targets.json.gz) are included. The targets are a compact JSON object containing the complete cases and steady replay arrays of records, with no rounding. The original file hashes and operator sources are pinned in the [plan](plan.json). Reconstruct the exact input arrays with the optional archive check. The five complete spatial reference fields remain in the original archive.

The first attempt to create the lock stopped on a missing local import path, before any simulation. After lock, the initial reference run stopped at thin/full after 27 settings. The independent face diagnostic took a maximum over an empty set of internal z faces in a one-layer slab. The [registered correction](repair.json) initializes the nonnegative residual maximum to zero. Exterior checks still apply. All 33 reference settings were then rerun. The five steady rows and grain table matched the retained first output byte for byte. The separate same-face lock was recorded after this reference replay and before any same-face solve.

### Evidence guide

- [Steady](steady.csv) gives normalized G, transverse flux RMS and maximum errors by component. [Pulses](pulses.csv) and [reference events](pulse_events.csv.gz) give the 33 complete cases. The original 198 event records were compared to their targets. Each forward replay also includes an instantaneous zero.
- [Arms](arms.csv.gz) gives the 256 conditions. G comes from a separate steady solution along x. The settings base, half_step and fine are 50 nm at 0.5 s, 50 nm at 0.25 s and 25 nm at 0.5 s. All use 0.10 µm depth. The tags d05, d20 and d40 denote 0.05, 0.20 and 0.40 µm depths at base resolution. The remaining topology tests use 0.40 µm. gb_z_um2 counts contact area normal to z. right means +x. left means −x.
- [Events](events.csv.gz) includes loaded 90, 180 and 240 s, the algebraic zero at 240 s, then 242, 250 and 360 s. The jump is load minus zero. rest2 and rest10 subtract 360 s from 242 and 250 s respectively. The uniform comparator uses mean occupancy and uniform wet current. Surface lag is mean bulk minus mean wet concentration. Signed current totals cover the full wet area. Flux means and RMS are in µmol m⁻² s⁻¹. Voltage is relative to 4 V. The prior 24P lateral sheet model is absent.
- [Effects](effects.csv) reports ordered minus permuted voltage differences on each face and the change in magnitude. [Mesh](mesh.csv.gz) compares coarse fields with the mean of eight matching subcells or a half-step solution at 240 and 242 s. X is fractional occupancy. J uses the vector RMS over cells. Relative errors divide by comparator RMS with a 10⁻¹² arithmetic floor. Inspect absolute error for weak components.
- [Original slices](section.npz) and [comparison slices](views.npz) store arrays with x first, y second. The last index contains X, Jx, Jy, Jz. Single sections are the first layer center at z = 0.025 µm. The four deep examples retain z indices 0, 3, 4 and 7, in that order. Wet-face arrays ending in _j are outward A/m² indexed y, z. Traces give time in seconds, reference current in mA and voltage in µV every 2 s from 2 s onward with both 240 s records.

