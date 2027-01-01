# Materials and structure

**The wetting experiment changes the reacting surface of one synthetic particle.** NMC811 supplies a layered crystal model and an independent section of measured orientations. Kuhn 2327 supplies an electrode potential and metadata for a related composition. Kim supplies full-cell traces. None identifies the grains or wetted faces of the simulated particle. The 5.1532 Ah engineering design is a fourth reference, with its own charge constraint.

[Source paths, exact revisions and SHA-256](materials/sources.csv) · [Values, selected source fields and uncertainties](materials/register.json) · [Per-grain geometry](simulation/grains.csv) · [Measured directions and tensors](ebsd/grains.csv) · [Reproduction](#offline-audit)

A value described as **measured** comes from an instrument or its processed readings. **Reported** means experimental metadata with no independent measurement check here. **Literature** identifies an external measurement or parameter set. **Calibrated** denotes a fit, **assumed** a chosen physical law or scale and **synthetic** a generated object or intervention. Derived numbers inherit the limitations of their inputs. Unless a range or error is specified, physical uncertainty is unreported. Exact settings, grid differences, sample spreads and alternative scenarios do not provide experimental confidence intervals. Fractions, counts, axis labels and crystal indices are dimensionless.

## 1. Simulated grain network

The declared design family is layered LiₓNi₀.₈Mn₀.₁Co₀.₁O₂, nominally NMC811 with O3-type layers and a trigonal R-3m reference frame (space group 166). Only a slow axis per grain represents crystal anisotropy in the nine-grain calculation. It has no atom sites, cation disorder, evolving lattice, phase change or explicit Ni, Mn or Co fields. Its filling X is a fraction of model sites. Translating X into a specimen's x requires an independent stoichiometry calibration.

| Quantity | Value and units | Origin and uncertainty |
|---|---|---|
| Particle envelope | L = 4 µm along x, maximum spans 3.88 µm along y and z. Cross section has exponent 2.4 and half-width 1.94 µm. | Synthetic [24P shape](simulation/shape.py). Represents one secondary-particle analogue. |
| Open slot | In µm, −1.5 < x < 1.5, y > −0.25 and −0.125 < z < 0.125 within the solid envelope. Width 0.25 µm, central depth 2.19 µm from +y surface. | Synthetic removal in every arm. Blocking changes only access. No fracture growth or measured crack statistics. |
| Solid | 48.66523463 µm³. Volume-equivalent sphere diameter 4.529741 µm. | Derived from clipped geometry. Equivalent diameter can exceed a single Cartesian span. |
| Grain size | Nine domains per parent. Across 144 records on both 64³ placements, sphere-equivalent diameters 1.123425–2.994326 µm, median 2.109261 µm. | Synthetic geometric proxies for primaries. Computed as (6V/π)^(1/3). [Grains](simulation/grains.csv) lists sites, volumes, fractions, axes and surface contacts. The same grains recur across placements. No independent primary particles are resolved inside grains. |
| Orientation model | F and R each assign one slow x, y or z axis to every domain. The two perpendicular axes are equivalent. | Synthetic discrete texture. No measured in-plane rotation or crystallographic boundary-plane distribution. |
| Solid capacity and starting state | C = 63,104 mol m⁻³. X₀ = 0.7949617296261753, c₀ = 50,165.265 mol m⁻³, initially uniform. | Assumed [24P constants](simulation/fv.py). Values match the Chen2020 positive solid and its 10% engineering SOC initialization below. No 2327 or EBSD lithiation assay. |
| Single-grain transport | D = D₀[I − (1 − 1/r)aaᵀ], a the slow unit pole. D₀ = 4 × 10⁻¹⁵ m² s⁻¹, r = 8, Dslow = 5 × 10⁻¹⁶ m² s⁻¹. Characteristic L²/D₀ = 4,000 s. | Assumed chemical diffusion law. The fast value equals the literature cell model's scalar coefficient. Splitting it into eigenvalues is an assumption. No atomistic fit. |
| Grain boundaries | Zero storage. Resistance 0.03 per side, 0.06 across, normalized by L/D₀. Equivalent nominal normal resistance 6 × 10⁷ s m⁻¹. Incident lateral weight 0.006 ℓ/b. | Assumed [link construction](simulation/shape.py). No measured width, segregation, normal transfer, sheet coefficient or misorientation dependence. |
| Bath and reaction | Uniform electrolyte reference 0 V by convention, equipotential solid, 298.15 K isothermal. Reference 4 V, slope 1 V per filling fraction, exchange scale 1 A m⁻² and symmetric transfer factors 0.5. | Assumed [coupled law](simulation/solver.py). No thermal evolution, electrolyte gradients, separator, explicit carbon-binder network, electronic drop, double layer or negative electrode. |

**Geometry and F/R.** In coordinates divided by L, retain −0.5 ≤ x ≤ 0.5 and $|y|^{2.4}+|z|^{2.4}<0.485^{2.4}$, then remove the slot. For parent p, NumPy default_rng(24160000 + p) selects nine distinct points from the 16³ cell centers inside the uncut envelope and adds independent uniform offsets in [−0.09, 0.09] µm per coordinate. Each cut-cell centroid goes to its closest site after multiplying x by 0.45. F takes the site coordinate closest to zero in absolute value as the slow direction, using x, y, z order for ties. This favors radial access through the fast plane. R draws nine independent Cartesian indices from 0 through 2 with default_rng(24170000 + p). Geometry is shared. F carries no guarantee of a preferred voltage sign.

**Flux, boundaries and kinetics.** For molar flux J = −C D ∇X the outward current density is j = ℱ J·n, with ℱ = 96,485.33212 C mol⁻¹ and gas constant Rg = 8.31446261815324 J mol⁻¹ K⁻¹, fixed numerical constants. A grain-boundary face connects each owner to the sheet with normalized weight A/(rᵢ + 0.03), where rᵢ is center-to-face distance divided by relative normal diffusivity. At a common edge hᵢ = 0.006 ℓᵢ/bᵢ uses incident length and full host tangential width. Two sheets couple through hᵢhⱼ/Σhₖ. Lateral redistribution permits unequal normal inflows.

For surface filling Xf extrapolated from the owner along the local diffusive resistance, U = 4 V + (1 V)(X₀ − Xf). With g = 2√[Xf(1 − Xf)], the law is j = 2 i₀ g sinh[ℱ(Vs − U)/(2 Rg T)]. Each step solves for one Vs with Σ Aᵢjᵢ = I(t) Vparticle/Vactive using SI areas. Inert faces carry zero flux. At interruption bulk X stays fixed while Vs adjusts to zero net current. Local signed exchange may continue. These are positive-electrode potentials relative to a model bath.

### Access at fixed inventory

| [Mask](simulation/location.py) | Exterior reactive area (µm²) | Slot reactive area (µm²) | Total (µm²) |
|---|---:|---:|---:|
| B, blocked | 74.84315843 | 0 | 74.84315843 |
| O, fully wetted | 74.84315843 | 14.97810885 | 89.82126728 |
| S, distributed equal-area swap | 59.86504958 | 14.97810885 | 74.84315843 |
| P or N, localized equal-area swap | 59.86504958 | 14.97810885 | 74.84315843 |
| H, L or Y, exterior-only shams | 59.86504958 | 0 | 59.86504958 |

These are synthetic binary patch assignments. S keeps 1 − Aslot/Aouter = 0.7998733730 of every exterior facet reactive. Both pieces stay in the area ledger. P masks from largest x and N from smallest x, splitting all tied threshold facets in the same proportion to remove exactly one slot area. The equivalent continuous boundaries are ±1.809574727 µm. [Threshold rings](simulation/caps.csv) retain the actual centroid, split and support per mesh. H, L and Y use the P, N and S exterior masks respectively with no slot access. Test controls I, X and Z split an inert slot, split an unchanged active exterior or reblock all slot patches. S changes exterior access as well as interior access. The blocked and swap area totals match even though they expose different grain surfaces.

The [plan](plan.json) applies **history A** at 1, 0.25 and 0.50 mA for 90, 90 and 60 s. **History B** exchanges only the first two currents. Positive extraction is 0.1425 C in 240 s, followed by 120 s at zero applied current. The 240 s loaded F minus R contrast Δ is in µV. The primary reduction is |ΔB| − |ΔS|, where subscripts identify masks. It is separate from the signed interaction ΔS − ΔB. Currents and timing are imposed exactly, and these letter codes are independent of channel assignment.


## 2. Kuhn 2327 and the loading convention

**The metadata say 73 µm. The continuum input says 74 µm.** The archived 24I metadata for the [raw CSV](https://doi.org/10.5281/zenodo.15536952), [structured data](https://doi.org/10.5281/zenodo.15537295) and [overpotential](https://doi.org/10.5281/zenodo.15544458) each name 2327 and report the harvested MJ1 working electrode as NCM-831205, LiNi₀.₈₃Co₀.₁₂Mn₀.₀₅O₂, thickness 73 µm. These are linked records of one measurement chain. The [parameter collection](https://doi.org/10.5281/zenodo.15496570) labels it **NMC-830512** in lg_mj1.py line 1347. Reordering Ni/Co/Mn to Ni/Mn/Co reconciles the names exactly, giving 83/05/12. It differs from the 80/10/10 design. The formula is a nominal host description. Neither a measured pulse-by-pulse Li fraction nor specimen-specific crystal refinement is available here. Layered order is a plausible analogy.

| Property | Reported value or parameter | Source, classification and uncertainty |
|---|---|---|
| Working electrode | R2032 three-electrode coin cell, 12 mAh nominal. Positive potential against Li metal. 76 command groups at recorded 25.08856–25.91935 °C. | Kuhn et al. raw and overpotential metadata, measured T range from 24P groups. No reference-drift or instrument certificate. |
| Counter | Graphite and Si oxide, active fractions 0.965 and 0.035, composite saturation 29.254 mol L⁻¹, 87 µm. | Reported in raw and overpotential records. No counter voltage in the simulated observable. |
| Working layer | 73 µm reported. Model prior 74 µm. Single 18 mm diameter disk assumed from the source comment. The full parameter code scales this area for cell use. | lg_mj1.py lines 1275–1276 and 1350. No common measurement protocol or precision explains the 1 µm difference. Neither a rounding correction nor a measured error bar can be inferred. |
| Porosity and solids | Porosity 0.23, solids 0.77, active fraction of solids 0.92. Total active fraction 0.7084. Residual inactive solid volume fraction 0.0616. | Literature/model priors from lines 91, 1351–1352. Porosity is a range mean with no limits given there. The residual is a possible lumped carbon-binder allowance. Carbon and binder split, density, topology and coverage are unknown. |
| Particle scale | Effective positive sphere radius 2.375 µm, diameter 4.75 µm. Primary grain dimensions and orientations unknown. | Line 1353, model prior. No linkage to a Site 5 particle or to the nine synthetic grains. |
| Transport priors | Positive tortuosity squared 2.5 ± 0.1 as labeled in code, conductivity 0.25 S m⁻¹, reference T = 298.46 K. | Lines 1292, 1364–1366. The ± value comes from a code comment citing a lab report, convention unspecified. No resolved chemical tensor or fitted grain kinetics in this review. |
| Separator | Whatman GF/A, 260 µm, porosity 0.93. | Reported in raw and overpotential metadata, also model lines 1370–1374. Replacement separator for harvested-electrode work. |
| Electrolyte | 1 mol L⁻¹ LiPF₆ in EC, EMC and DMC in a 1:1:1 ratio. Model comment specifies volume ratio and 2 wt% vinylene carbonate. | Reported recipe. Additive comes only from the model comment here. Lines 1379–1386 assume t₊ = 0.226, Dₑ = 2.5 × 10⁻¹⁰ m² s⁻¹ and κ = 1.026 S m⁻¹. These coefficients do not enter the particle bath. |

### Thickness sensitivity, held apart from the benchmark

Use Vactive = π(0.009 m)² h × 0.77 × 0.92. At fixed 24P C and starting filling, q = 0.1425 C/(ℱ C Vactive) is the mean filling decrement, with coulombs in the numerator. Each row scales the applied current by the same particle volume divided by its own Vactive.

| h | Vactive (m³) | Particle current at 1 mA (pA) | q | Mean X at interruption |
|---|---:|---:|---:|---:|
| 74 µm, benchmark | 1.33396724 × 10⁻⁸ | 3.648158 | 0.0017544925 | 0.7932072371 |
| 73 µm, sensitivity only | 1.31594065 × 10⁻⁸ | 3.698133 | 0.0017785266 | 0.7931832030 |

The thinner convention lowers active volume by 1.351% and raises both current per solid volume and filling change by 1.370%. Only the loading changes in [setting 73](simulation/location.py). A nonlinear voltage requires a new forward solve. These ratios do not rescale the voltage. The metadata do not resolve which thickness best describes the active layer of the particular disk.

The 74 µm model holds 22.56113 mAh per **unit filling**. That is a normalization. The reported coin capacity spans only part of a filling interval. The source function using 5.26 mAh cm⁻² instead implies a capacity-equivalent swing of 37,438.35 mol m⁻³ at 74 µm and has a half-filled initialization placeholder. Neither replaces C or X₀. The 2327-derived OCP in that parameter set overlaps the exposed data. The [experimental analysis](experiment/README.md) keeps its calibrated voltage and electrical terms separate from the imposed particle law. No parameter was fitted here on the evaluation pulses.

## 3. Indexed NMC811 section

Gott et al., Battery Imaging Library [raw record](https://doi.org/10.5281/zenodo.18037709) and [processed record](https://doi.org/10.5281/zenodo.18037703), identify one specimen, Site 5. The raw H5OINA phase header gives space group 166. The exact Li state, acquisition temperature as a transport condition, particle-size distribution in 3D, electrode porosity and connected electrolyte are unknown. Unindexed pixels have no assigned phase here.

| Evidence | Numerical result | Interpretation and uncertainty |
|---|---|---|
| 23C registration and 23S channels | 449 rows × 599 columns, nominal 50 nm pitch, 22.45 × 29.95 µm. Indexed 175,805 of 268,951 pixels. Native contrast correlation 0.99727. | Measured 2D EBSD. Registration only within this site. Unindexed area cannot identify porosity. |
| 23S segmentation and 23T database | 5° neighbor threshold, ≥12 pixels, 146,026 retained pixels, 1,705 grains, 1,605 interior. Interior equivalent-circle diameters Q10/Q50/Q90 = 0.21851/0.36996/0.70693 µm and median moment aspect 1.64435. | Derived from one specimen. Across 3°, 5°, 10° and native or ≤1° mean angular deviation screening, median spans 0.36564–0.37424 µm. |
| 23S contact network | 1,463 grain pairs, 319.30 µm total raster contact, median full disorientation 62.30°, median axial separation 49.10°. | Section measurements, with raster bias. They supply no flux, normal resistance or diffusivity. |
| 23T stereology | Median volume-equivalent diameter 0.39254 µm for random spherical sections or 0.29986 µm under an oblate normal-axis assumption, axis ratio 0.55. | Conditional inferences from the same section. Neither establishes an actual 3D size. |
| 23F historical masks | D001, D011 and D021, each 72 × 72, with 12 historical orientation responses in total. | Measured section masks and simulated responses. Three earlier windows do not supply three specimens. |
| 24F section | Zero-based rows 102–117 and columns 286–301. 16 × 16 pixels, 0.8 × 0.8 µm. Patch contains 214 and 42 pixels of IDs 26712 and 30428. | Exact transpose from 23S row-column order into 24F x-y storage. All five steady fields share this map. |

The intrinsic ZXZ Bunge rotation R maps crystal to specimen. Column three a = R e₃ gives the axial tensor direction. These are the measured grain representatives, with size and spread measured over each full retained grain.

| Grain | Full section diameter (µm) | a in specimen x, y, z | Median / 90th percentile orientation spread (°) |
|---|---:|---|---:|
| 26712 | 1.47663 | (0.325185, −0.945504, −0.016621) | 0.353 / 0.708 |
| 30428 | 2.03968 | (0.778971, −0.086883, −0.621011) | 0.260 / 0.627 |

Both stored upper-hemisphere poles in the 23T database reverse the signs of these columns. The dyads aaᵀ agree. The acute pole angle is 69.7706°, distinct from the full crystallographic disorientation of 89.4102°. The full pair's 4.90 µm raster contact extends beyond the small crop. Neither within-grain spread nor mean angular deviation is an independent error bar on a 3D boundary normal.

The [24Q section plan](ebsd/plan.json) uses the [24F hybrid operator](ebsd/bridge.py) with full mixed tensor terms, the same assumed eigenvalues, reaction law, starting state and 74 µm scaling as the synthetic benchmark. The original conductance check fixes x ends at 0.55 and 0.45 filling. Pulses instead expose only one x face and insulate the rest. Base thickness 0.10 µm is two identical layers. A 0.06 normalized resistance at 0.8 µm implies βL = 48 nm, held fixed across windows. There is no lateral sheet. The nine-grain βL is 240 nm, so equal dimensionless numbers do not imply equal dimensional contacts.

The [four related crops](ebsd/grains.csv) span 16, 16, 14 and 8 pixels per side. Equal-area orientation exchanges, nearest-axis rounding, removal of mixed terms and native pixel orientations are distinct controls. Depth alternatives 0.05, 0.20 and 0.40 µm, an added seam and shifted layers are synthetic. No independent depth measurement, wetting label or voltage belongs to these maps.


## 4. Full cells and the separate engineering reference

| System | Values | Source, classification and uncertainty |
|---|---|---|
| Kim MJ1 | Eight LG INR18650-MJ1 cells, 3.5 Ah nominal. 2.5C and 3C command 8.75 A and 10.5 A. 4.2 V ceiling, 0.175 A cutoff, 1 h limit. | [Kim et al.](https://doi.org/10.17632/75dyz5mt6d.1), 24D README and 24P MJ1 protocol. Reported commands and measured I, terminal V and T1. One shared run, cell and channel confounded. |
| Kim temperature and state | Room near 25 °C. Surface T1 at mid-cell by type K thermocouple, 25.12–65.13 °C over the complete initial workbooks. Nominal 1 s reporting. High-rate starts follow 1.75 A discharge to 2.5 V and 30 min rest. | [Initial index](materials/register.json) under kim_initial. The range includes other steps. No inferred interior temperature or positive stoichiometry. |
| Kim model | Cells 1–4 development, 5–8 evaluation. Measured prefix to 240 s, forecasts through 900 s. | Calibrated full-cell prediction, [fit and scoring evidence](experiment/README.md). Package identity alone cannot assign 2327 composition, thickness, electrolyte, EBSD orientation, grain sizes, diffusion tensor or exchange rates to a Kim cell. These quantities remain unknown per cell. |
| Engineering reference | LG M50 Chen2020 model, 5 Ah nominal, 5.153198326 Ah usable, ambient 298.15 K, heat transfer 10 W m⁻² K⁻¹. | [Chen et al.](https://doi.org/10.1149/1945-7111/ab9050), local 24C PyBaMM parameter source and archived model.json. Literature and fitted inputs. No manufacturing tolerances given here. |
| Engineering geometry | Single effective sheet 0.065 × 1.58 m. Positive / negative thicknesses 75.6 / 85.2 µm, porosities 0.335 / 0.25, active fractions 0.665 / 0.75, sphere radii 5.22 / 5.86 µm. Separator 12 µm, porosity 0.47. | Baseline parameter set. Porosity plus active fraction exhausts each model layer. No separate carbon-binder volume or grain map is resolved. |
| Engineering solids | Positive NMC / negative effective graphite-based solid. Cmax = 63,104 / 33,133 mol m⁻³. Scalar D = 4 × 10⁻¹⁵ / 3.3 × 10⁻¹⁴ m² s⁻¹. Conductivity = 0.18 / 215 S m⁻¹. | Literature continuum coefficients. Particle extensions and electrolyte variants in historical work do not change the reference window. |
| Engineering kinetics | Symmetric transfer, i₀ = k exp[(E/Rg)(1/298.15 − 1/T)] √[cₑ cₛ(Cmax − cₛ)]. Positive / negative k = 3.42 × 10⁻⁶ / 6.48 × 10⁻⁷ A m⁻² (m³ mol⁻¹)^(3/2), E = 17,800 / 35,000 J mol⁻¹. | Chen2020 parameter functions, concentrations in mol m⁻³. Separate fitted law from the 1 A m⁻² particle scenario. |
| Engineering electrolyte | Initial 1 mol L⁻¹ LiPF₆, EC/EMC 3:7 transport correlation, t₊ = 0.2594, thermodynamic factor 1. Dₑ at 1 M = 1.7694 × 10⁻¹⁰ m² s⁻¹, κ = 0.9487 S m⁻¹. | Local Chen2020 Nyman functions evaluated at 1 M. Parameterization of the baseline model only. |

The archived 24C equilibrium solver gives negative filling 0.02634579 → 0.91061805 and positive filling 0.85397467 → 0.26384522 from zero to full model SOC. Linear interpolation of the positive endpoints at 10% gives **0.79496173**, explaining the numerical correspondence with the particle initialization. Both electrodes separately give 5.153198326 Ah by multiplying ℱ, active volume, Cmax and absolute filling span, then dividing by 3,600.

The imposed **10 A** limit in 24P POSTER_DECISION and the 24Q brief applies only to the engineering target. Even ideal delivery for 900 s adds 2.5 Ah, reaching at most 58.51% from 10%. The 80% target would require 3.60724 Ah or 14.429 A mean. This is an infeasibility bound. A measured 10.5 A MJ1 command supplies no exception.

## 5. Which atomistic quantities transfer?

**None of the recovered atomistic records supplies an NMC chemical diffusion tensor.** No new DFT was run. The archived data support numerical and structural checks at the following levels.

### Sampled LiTraj profiles

The 22N Git blob matches the supplement's SHA-256. The local archive checkout differs solely by line endings. [The reconstruction](materials/reconcile.py) joined all 1,681 Li paths on 867 parents to the 21 path manifest and 9,261 named image energies from the checkpoint 18 archive. Member digests match the 22N path registry. These checks start from archived numerical values and member receipts. They do not re-evaluate electronic energies or independently hash every original XYZ trajectory.

For each path, ΔEᵢ = Eᵢ − E₀ uses the archived energy field in eV. The [compact profiles](materials/profiles.csv.gz) retain those differences. Recomputing max E − min E and the two sampled maxima relative to the endpoints agreed with registered values within 2.21 × 10⁻¹³ eV. **262** paths have a sampled energy below both endpoints. A range need not equal either directional rise. The non-spin PBE table has **zero** qualified directional barriers. Electronic and path-convergence uncertainties are unquantified. The arithmetic discrepancy is only a consistency check.

The exact [supplement audit](materials/register.json) under bridge and a separate calculation found ten profiles with all Ni, Mn and Co present. Normalizing just these three species in Ni/Mn/Co order yields 25/25/50% (3), 40/40/20% (6) or equal thirds (1). Neither 80/10/10 nor 83/05/12 occurs, even at the level of six-decimal normalized ratios. Coverage refers to this table only.

| System | Result | Meaning and uncertainty |
|---|---|---|
| NMC811 | 23V material register cites pristine-powder local μSR activation 0.048 ± 0.002 eV and local jump-model D ≈ 1.5–1.7 × 10⁻¹⁵ m² s⁻¹ at 300 K. | [Literature](https://doi.org/10.1039/D3CP02662K). Local, direction unresolved. No matching vacancy order, collective correlations or chemical factor. |
| NMC811 lattice | 23T readout gives c about 14.2 Å initially and about 14.5 Å near 4.1 V, a about 2.87 Å initially and 2.81 Å at 4.4 V. | [Märker et al.](https://doi.org/10.1021/acs.chemmater.9b00140), approximate literature values at different states. No specimen-specific lattice parameters or error bars for Site 5. |
| LiCoO₂ framework | mp-1306886, Li(CoO₂)₄, nominal x = 0.25, P-1, range 0.51403821 eV. | Sole framework hit in 23V Composition_Hits. Different phase and state from the ordered x = 0.75 path. |
| Li₂MnSiO₄ pilot | mp-559240, Pmn2₁, 0.49726921 and 0.75053472 eV. mp-759726, P-1, 0.38638543 eV. mp-850798, P2₁/c, 0.12589790 eV. | Four tagged ranges. The small value belongs to a different polymorph. Both endpoints of each recovered 22K path have 31 Li, 16 Mn, 16 Si and 64 O, hence Li₁.₉₃₇₅MnSiO₄ for the vacancy cell. The full-Li label describes the parent. |
| Extra framework match | mp-850949, LiMnSiO₄, P2₁, 0.20083128 eV. | This partially lithiated parent explains the fifth framework entry in 23V versus four full-parent records in the bridge. |
| Orthosilicate structure | Pmn2₁ at 295 K, a = 6.3133 ± 0.0016 Å, b = 5.3677 ± 0.0014 Å and c = 4.9685 ± 0.0012 Å. | [Single-crystal study](https://doi.org/10.1107/S1600536812035040), measured crystal and reported standard uncertainties, 23T S16. Structural prior only. |

### Ordered Li₀.₇₅CoO₂ and separate tracer data

The 23V Quantum ESPRESSO calculation represents an O3 periodic cell with 3 Li, 4 Co and 8 O, one vacancy in four sites. Parent a = 2.815 Å and c = 14.05 Å from [Orman and Wiseman](https://doi.org/10.1107/S0108270184002833) were fixed on delithiation. One Li exchanges along (2.815, 0, 0) Å. The model used non-spin PBE without U, smearing 0.010 Ry, cutoffs 90/1,080 Ry, unshifted 2 × 2 × 2 k mesh and electronic threshold 2 × 10⁻⁸ Ry. These are numerical assumptions. The original band input and output digests, energy records and three pseudopotentials matched the local registries.

| Evidence | Numerical value | Permitted use |
|---|---|---|
| Five-image NEB then climbing image | Initial band rise 0.66438316 eV. Climbing maximum at image 3, forward 0.6633777543 eV, reverse 0.6633776795 eV. Largest final path residual 0.02363 eV Å⁻¹, threshold 0.025. | Computed saddle for the stated motif. Fixed-coordinate electronic scenarios span 0.66335–0.68118 eV, excluding uncertainty in lattice, mechanism, functional and vacancy order. |
| Rate and motion | Hypothetical prefactors 10¹²–10¹⁴ s⁻¹. CHGNet trajectories total 80 ps with zero persistent hops, mean temperatures about 321.61 and 373.03 K. | Assumed rate envelope and finite simulation diagnostic. No validated long-time D. Zero observed events cannot establish zero diffusivity. |
| Near-stoichiometric O3 LiCoO₂, 673.15 K | SIMS tracer Dxx = Dyy = (1.7 ± 0.7) × 10⁻¹⁵ and Dzz = (6.0 ± 2.4) × 10⁻²⁰ m² s⁻¹, z parallel c. | [Uxa et al., Table 2](https://doi.org/10.1021/acs.chemmater.3c00359), measured directions, reported errors, basal equality assumed. Only this temperature supplies both directions. Other components stay blank in the [tensor registry](materials/register.json). Use for the historical tracer control. |

### Smallest useful next evidence

For one **specified** composition, first verify phase, Li fraction near the intended X, temperature near 298.15 K, cation ordering and defect populations. A directional chemical relaxation experiment on matched oriented crystals, along both basal and c directions with independently constrained exchange and equilibrium slope, would test the most consequential missing inputs directly. A c-axis detection limit should be retained as a bound. Boundary-normal transfer, tangential transport and surface kinetics need their own bicrystal and surface measurements.

If pursuing atomistics, start with relaxed basal vacancy and competing vacancy-assisted paths plus a physically admissible interlayer path in the same state. Test local Ni/Mn/Co environments, charge and spin treatment, cell and image convergence, endpoints and saddle forces. Obtain consistent forward and reverse rates with prefactors, defect statistics and detailed balance. Build a connected rate network, estimate collective motion with correlation and sampling checks, then combine mobility with the independently established chemical-potential derivative in consistent units. Compare that tensor to held directional measurements before assigning it to grains. Repeat qualification separately for 83/05/12. Until then keep D₀ and r as sensitivity inputs.


## Offline audit

Run the portable check from the review root with Python 3.10 or later.

```powershell
python -B materials/verify.py
```

This standard-library check uses the compact profile differences, registry and simulation geometry. It checks the energy and composition audit, migration and tracer distinctions, pole signs, diameter and cap identities, thickness sensitivity and both electrode capacity calculations. It does not require the old repositories.

For an optional direct-source audit, use an existing [historical project](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors) archive with the recorded Git objects **and** local checkpoint workspaces, the original 24P review, and the EBSD supplement. Set the three variables to their existing root directories. These read-only commands require NumPy, local Git and, for the last check, h5py and the previously extracted native H5OINA. No download or archive extraction is needed.

```powershell
python -B materials/reconcile.py --archive "$Archive" --p24 "$P24" --bridge "$Bridge"
python -B materials/native.py "$Archive"
```

[Reconciliation](materials/reconcile.py) reads Git blobs at the listed commits, local files under the same archive root and the verified 24F zip member scripts/tensor.py. It reruns the hash-pinned check_dft.py on the original Git table in memory and compares all compact outputs. The supplied script also ran directly against the identical local ML table. The 23T manifest hashes match both local copies of the grain database. The 24F archive and Git section are byte-identical. A Git-only checkout omits some local workspace files, including the native EBSD and calculation directories.

[Direct native validation](materials/native.py) checked all 5,407,426,170 H5OINA bytes by SHA-256 against the 23S receipt and compared Euler, phase and mean angular deviation arrays bitwise. The native SHA-256 is `8f671cfb663f57e7649ccb96fcf2c5fa9a4c664196d9937a52ea1b8360871afd`. The 268,951 × 3 float32 Euler angles, 268,951 uint8 phase values and 268,951 float32 deviation values match. This checks the raw-to-compact transfer. No reindexing of diffraction patterns was performed.

**Credits and changes.** [LiTraj](https://doi.org/10.1038/s41524-025-01571-z), AI Research and Skoltech, [archived MIT notice](materials/LICENSE.LiTraj). Derived relative energy profiles and composition counts use the project's archived tables. The cited Battery Imaging Library, Kuhn and Kim records use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This review selects and aggregates measurements and metadata, derives dimensions, rotates tensors and applies synthetic model laws. All citations refer to archived evidence or its credited source. No fresh web retrieval, model fitting or electronic-structure calculation was used for this register.
