# Checkpoint 22F — First Li2MnSiO4 reference specification

**Pmn21 Li2MnSiO4/mp-559240 remains the selected minimum reference; first directional NEB is not ready.** The [nine-stage manifest](Li2MnSiO4_first_pilot_calculation_manifest.csv) maps to the existing 14-step CP22E queue. Inputs are referenced by exact path/hash in the [input manifest](pilot_input_manifest.csv), without duplicating source structures or rewriting the framework.

The [Sato2012 experimental parent](https://doi.org/10.1107/S1600536812035040) has a 16-atom experimental basis; the cached MP parent has 32 atoms/eight Li sites. CP18's full-species, scaled prototype correspondence and explicit basis crosswalk are retained. The volume-per-atom difference is about 4.05%, so this is a phase/prototype correspondence, not identical coordinates. Apply 2×2×1 to the 32-atom MP basis, not blindly to the 16-atom experimental basis. Independent endpoint preparation must use a newly accepted common cell and rebuild site/image mappings after relaxation.

The 127-atom Li31Mn16Si16O64 model removes one neutral Li from 128 atoms/32 Li sites. Nominal vacancy fraction 1/32 gives Li1.9375MnSiO4; it does not establish experimentally stable SOC. Formal charge accounting leaves one oxidation hole relative to the all-Mn(II) reference, but its localization on Mn/O or mixed polaron character must be calculated. NELECT requires actual chosen PAW valences. Existing parent hull data or average insertion voltage do not establish finite-SOC phase stability, cycling stability or synthesizability. Treat any eventual intrinsic mobility as conditional on a justified phase/ensemble.

Reuse the four CP18 collinear magnetic seed classes at native Mn indices 8–11: FM, ferrimagnetic, and two AFM trials. They are initializations, not measured ground states or a room-temperature ensemble. MAGNDATA1.78 concerns **P21/n**, not this Pmn21 polymorph; its order must not be transferred. Protocol choice must record XC, possible U, PAW identities, spin/occupation settings, cutoff, k mesh, smearing, energies, forces and local moments. Do not silently combine a new magnetic/+U cohort with old benchmark barriers.

| Stage | Required first-reference evidence |
|---|---|
| Phase/parent | Exact basis/permutation, chemical state and conditional stability scope |
| Electronic/defect | Coherent 32-atom benchmark, charge count, magnetic/polaron states |
| Stable basins | Independent 127-atom IS/FS relaxations and electronic-state checks |
| One pathway | Native Li3→5, image(0, 0, 0); vacancy travels 5→3; new coherent directional CI-NEB |
| Reverse check | Common saddle and compatible endpoint energies/path/state |
| Spectra | Full compatible IS/FS/TS Hessians, translations and reaction mode |
| Prefactor | Explicit classical Vineyard or harmonic-TST convention, not a guessed frequency |
| Balance | State free energies/degeneracies and directional rates consistent |
| Network decision | Mechanism closure and state splitting before future KMC |

Both archived five-image references were re-read from the already cached DFT ZIP and their member hashes verified. Path 3→5 has sampled forward 0.49302689 eV, reverse 0.49726921 eV; path 4→6 has forward 0.75049143 eV, reverse 0.75053472 eV. These are archived profile diagnostics, not accepted new saddle barriers. Existing endpoint Cartesian force maxima around 0.0756–0.0971 eV/Å do not meet the proposed CP18 stable-basin force target 0.005 eV/Å. Retain the tighter CP18 endpoint and final CI force targets 0.005 eV/Å and proposed barrier-sensitivity target 0.01 eV, rather than silently weakening to CP22E's general planning examples. Numerical SCF/mesh/cutoff choices still require a benchmark; none is invented here. The source image count is not a convergence test.

At 4.5 Å there are six geometric orbits/320 directed candidate events; two have archived references and four are missing:0→2(0, 0, 0), 0→4(0, 0, 0), 0→4(1, 0, 0), 0→6(0,−1, 0). The short hop is 3.176655 Å; the cross-layer hop is 4.399257 Å; the two other hops are about 4.463 Å. These are topology priorities, not assigned rates. The exact-reference graph's winding rank remains 0. Re-enumerate after accepted relaxation; ideal geometric equivalence does not approve energetic, magnetic, polaron or spectrum reuse.

For a common saddle,

\[
E_a^{i\to j}=E^\ddagger-E_i,\quad E_a^{j\to i}=E^\ddagger-E_j,\quad
E_a^{i\to j}-E_a^{j\to i}=E_j-E_i.
\]

Classical harmonic Vineyard TST requires consistent stable frequencies and units:

\[
\nu^*_{i\to j}=\frac{\prod_{n=1}^{378}\nu_{i,n}}{\prod_{n=1}^{377}\nu^\ddagger_n},\qquad
k_{i\to j}=\nu^*_{i\to j}\exp[-(E^\ddagger-E_i)/(k_BT)].
\]

Three common translations and the saddle's one unstable reaction mode are handled explicitly. Compatible reverse rates require the final minimum spectrum as well, unless equivalence is physically established. Alternatively use free-energy TST with a defined dividing-surface convention; do not double-count vibrational contributions. Detailed balance requires \(\pi_i k_{ij}=\pi_j k_{ji}\); degeneracy must use the same state convention. No frequencies, prefactors or rates were calculated.

**Resource basis:** 127×3=381 Cartesian degrees of freedom; central differences require 762 displaced-force evaluations per displacement size and state. Two sizes 0.01/0.02 Å give 1524 per Hessian;0.03 Å is conditional on sensitivity. IS+saddle costs 3048;**IS+FS+saddle costs 4572** without unapproved endpoint reuse. Stable minima require 378 stable modes plus three translations; a first-order saddle 377 stable, one unstable, three translations. Reference forces, relaxations, NEB iterations, SCF failures and additional states are extra. The old 10668-force six-saddle campaign assumes unapproved state reuse and is not an approved budget. Hardware hours cannot be estimated without timing.

Expected outputs include original input identities, relaxation/SCF/NEB histories, per-image energies and forces, endpoint/site mappings, Hessians, eigenvectors, mode classifications and convergence analyses. Acceptance dependencies are explicit in the manifest; no launch-ready INCAR/POTCAR/job scripts were created. Highest-value next calculation is the small electronic benchmark followed by independent vacancy endpoint relaxations, not a full phonon/network campaign.
