# How well is the LiCoO₂ migration path established?

**GO for a force-converged path within one electronic model. CONDITIONAL for mechanism interpretation. NO-GO for an absolute rate or chemical transport coefficient.** The climbing-image maximum is 0.66338 eV for a basal vacancy exchange in ordered Li₀.₇₅CoO₂. The fixed lattice is a major source of physical uncertainty.

## Recovered baseline

The [Orman and Wiseman neutron refinement](https://doi.org/10.1107/S0108270184002833) supplies a = 2.815 Å, c = 14.05 Å and the oxygen coordinate used in the archived [structure record](../sources/Candidate_Path.json). These are reference values for the parent structure. Retaining them after delithiation imposes a strain assumption. The three 23U SCFs on stoichiometric LiCoO₂ concern a fixed reference and 0.04 Å displacements along a and c. They do not have a vacancy.

The 23V work finished the 105 Ry series with a charge cutoff 12 times the wavefunction cutoff. At 4 × 4 × 2, changing 90 to 105 Ry changes each displacement energy by about 0.0012 meV. At 105 Ry, increasing basal sampling to 6 × 6 × 2 changes the c displacement from 4.8695 to 4.9590 meV and the basal displacement from 1.0286 to 1.0305 meV. The corresponding stiffness estimates at the denser setting are 6.195 and 1.291 eV Å⁻². Opposite signs at the intermediate grid agree in energy. A half displacement costs roughly one quarter as much. Local anisotropy is resolved to this accuracy. The c response still changes by about 1.8% under k refinement.

## Ordered-vacancy path

A primitive O3 stacking translation and two basal repeats in each direction give four Li sites per cell. Removing one Li leaves 3 Li, 4 Co and 8 O. The mobile Li moves by (2.815, 0, 0) Å in laboratory Cartesian axes. Periodic translation of the relaxed site by the basal vector gives the new vacancy arrangement. Reassignment by element and periodic proximity preserves the identity of the mobile ion. A separate calculation at the translated endpoint and the band endpoint energies check the symmetry. The last image lies 7.48 × 10⁻⁸ eV above the first.

The path uses Quantum ESPRESSO, PBE, no Hubbard term, non-spin-polarized occupations with Marzari–Vanderbilt smearing 0.010 Ry, 90/1080 Ry and a 2 × 2 × 2 unshifted grid. The Li and Co pseudopotentials are ultrasoft and O uses PAW. See [verified filenames and digests](../sources/Pseudopotential_Registry.csv). The SCF threshold is 2 × 10⁻⁸ Ry per cell. Fixed-cell BFGS uses 2 × 10⁻⁵ Ry and 5 × 10⁻⁴ Ry/bohr for each free force component. The reported maximum vector norm can exceed a component threshold. [PWscf input definitions](https://www.quantum-espresso.org/Doc/INPUT_PW.html) and [path settings](https://www.quantum-espresso.org/Doc/INPUT_NEB.html) give the solver conventions.

| Stage | Maximum relative energy, eV | Criterion or residual |
|---|---:|---|
| Unrelaxed straight midpoint | 1.10124 | Largest atomic force about 2.23 eV Å⁻¹ |
| Five-image band, 16 iterations | 0.66438 | Largest path residual 0.05357 eV Å⁻¹, threshold 0.060 |
| Five-image climbing band, 10 iterations | 0.66338 | Largest path residual 0.02363 eV Å⁻¹, threshold 0.025 |
| Independent static SCF at the climbing coordinates | 0.66338 | Difference from the band below 10⁻⁶ eV |
| Reoptimized 4 × 4 × 2 minimum and pinned bridge | 0.67207 | Conditional check at the symmetry point |

The climbing image has a path residual of 0.00982 eV Å⁻¹. Endpoint maximum force norms are about 0.014 eV Å⁻¹. Oxygen counts within 2.45 Å around the migrating Li follow 6, 4, 2, 4, 6. The shortest Li–O distance falls from 2.0775 to 1.7030 Å. The [archived BVSE scan](../data/BVSE_Basal_Screen.csv) uses x = 1 and fixed formal charges. Its finest 2D threshold of 1.2344 eV and a straight sampled range of 1.9741 eV are geometric context. They have different states and estimands.

## Force and charge warnings

Several stoichiometric iterations print integrated-charge warnings. The recovered final density integrals provide a separate check below. The initial band also warns of a large endpoint displacement. The mobile Li intentionally moves by half of the doubled basal periodic length. The five interpolated and relaxed images preserve its Cartesian progression and atom identity.

Five static jobs report that SCF force corrections are appreciable relative to the residual forces. The [tight-tolerance check](../data/Electronic_Threshold.csv) repeated both nominal structures at 10⁻¹⁰ Ry. Both warnings cleared in these repeats. Their energy difference remained 0.66337768 eV at printed resolution, and the maximum force norm changed by less than 0.00005 eV Å⁻¹ at either structure. The full band was run at the original tolerance.

## Independent checks on a candidate saddle

Along the normalized vector from image 2 to image 4 in all-atom coordinate space, moving ±0.08 Å lowers the energy by 7.95 and 8.01 meV. For a different check, freeze the host and displace the mobile Li by $\pm h$ along each Cartesian basis direction. With $h=0.055$ Å, form

$$
H_{ij}=-\frac{F_i(+h e_j)-F_i(-h e_j)}{2h},\qquad
K=\tfrac12(H+H^T),\qquad
K^{(E)}_{jj}=\frac{E(+h e_j)+E(-h e_j)-2E(0)}{h^2}.
$$

The three site eigenvalues are 1.382, 2.727 and 3.516 eV Å⁻². At the bridge they are −2.207, 0.313 and 21.017 eV Å⁻². The largest off-diagonal disagreement before symmetrization is 0.083 eV Å⁻² at the bridge. Directly probing the soft positive eigenvector at 0.0275 and 0.055 Å gives energy curvatures of 0.341 and 0.348 eV Å⁻² and force curvatures of 0.344 and 0.359. The sign is consistent. Small residual forces and finite step sizes affect the values. This three-coordinate restriction cannot count unstable host modes or supply the [Vineyard prefactor](https://doi.org/10.1016/0022-3697(57)90059-8).

## Dependence on electronic settings and spacing

Keeping both structures fixed, the 105 Ry difference is 0.66335 eV, the denser-grid value is 0.67293, half the smearing gives 0.67400 and constrained total magnetization 1 gives 0.68118. The last three choices leave forces between about 0.11 and 0.17 eV Å⁻¹ on one or both structures. By comparison the denser reoptimization reduces the site maximum to 0.00683 and the free-atom bridge maximum to 0.01004 eV Å⁻¹. The pinned coordinate has no measured free-force residual in that relaxation. The 0.66335–0.68118 span is a scenario range at fixed coordinates. It excludes changes of lattice, exchange-correlation functional, vacancy order and mechanism.

At fixed basal constants and k sampling of 4 × 4 × 2, changing only c by −2%, 0 and +2% gives matched relaxed minimum to pinned-bridge differences of **0.83608, 0.67207 and 0.51772 eV**. The same spacing changes at frozen fractional coordinates give 0.83853 and 0.52028 eV at the two extremes. The unstrained minimum and pinned bridge have cell pressures of 32.03 and 82.28 kbar. These imposed cells are far from a common zero-pressure state. The full bands were not recomputed at the strained settings.

Use tensile strain as positive and read the pressure-positive stress printed by QE. At the nominal cell the fixed-fractional-coordinate differential is

$$
\partial_{\epsilon_c}\Delta E
=-V(\sigma^{\mathrm{bridge}}_{zz}-\sigma^{\mathrm{site}}_{zz})/1602.176634
\approx \frac{\Delta E(+0.02)-\Delta E(-0.02)}{0.04}.
$$

Here the cell volume is in Å³ and the stress is in kbar. One eV Å⁻³ equals 1602.176634 kbar. The first estimate is −7.9558 eV per unit strain and the finite difference gives −7.9562, or roughly −0.080 eV for one percentage point locally. This independently checks sign and scale. The spacing sensitivity is large enough that the electronic-setting range alone is misleading.

## Charge and interpretation

The reciprocal density coefficients are Fourier transformed on the QE dense grid. Each same-state subtraction uses equal valence counts, cell and grid. At x = 1, the half-integrated absolute change for the basal displacement varies from 0.16870 to 0.16875 electrons and the axial value from 0.18355 to 0.18383. For x = 0.75, all four 120 × 120 × 100 grids integrate to 125 electrons. The climbing structure versus translated site gives 10.032 in the same integral with signed difference below 10⁻¹² electron. This difference includes displacements of the host and density associated with the moving Li. It cannot be read as a migrating charge.

[SCF and ionic runs](../data/DFT_Run_Ledger.csv) · [Band history](../data/NEB_Iteration.csv) · [Electronic sensitivity](../data/Static_Sensitivity.csv) · [Curvature](../data/Frozen_Host_Curvature.csv) · [Soft direction](../data/Transverse_Diagnostic.csv) · [Spacing](../data/Layer_Spacing.csv) · [Derivative](../data/Stress_Derivative.csv) · [Charge](../data/Vacancy_Charge.csv) · [Forward and reverse jumps](../data/Migration_Path_Registry.csv)
