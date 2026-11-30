# First physical pilot: staged execution brief

**Preparation only: no DFT, phonon or material KMC job has been launched.** The
first pilot would establish one reproducible physical target. Checkpoint 18
currently has zero accepted mobility labels.

## Material and observation

The preferred parent is experimentally verified **Pmn2₁ Li₂MnSiO₄, mp-559240**.
The archived source parent has 32 atoms and eight Li sites. Its 2×2×1 supercell
has 32 Li sites; removing one neutral Li gives 127 atoms,
Li₃₁Mn₁₆Si₁₆O₆₄ = Li₁.₉₃₇₅MnSiO₄. The proposed temperatures 300/400/500 K are
target-generation conditions, not measured transport observations.

The experimental parent cell has 16 atoms and a different basis. Use the verified
basis crosswalk instead of multiplying that cell by the source supercell matrix.
MP's Li1.5→Li2 average voltage does not describe the exact vacancy composition.

## Execution order

| Order | Smallest useful package | Acceptance and consequence |
| --- | --- | --- |
| 1 | 32-atom parent electronic, magnetic, occupation, k-mesh and cell benchmarks | Choose one documented coherent protocol. Four collinear seed classes are initial trials, not an exhaustive ground-state or finite-temperature magnetic ensemble. Record PAW/VASP releases, electron count, spin/U choices, moments and convergence. |
| 2 | Independently relaxed 127-atom vacancy states, including archived endpoints | Preserve atom/site mappings and inspect redox/polaron localization. Establish identical or distinct stable basins before sharing energies, spectra or rates. Multiple electronic or geometric basins at one vacancy location require additional state nodes. |
| 3 | One existing-path CI-NEB refinement plus one full stable-state/saddle phonon reference | Source path `mp-559240_3_5_0_0_0` is a diagnostic initializer; its discrete forward 0.493027 eV is not an accepted saddle barrier. Verify one unstable reaction mode, matching translations and convergence before expanding a local-phonon approximation. |
| 4 | Missing short and cross-layer mechanisms | The short 0→2(0,0,0) hop is 3.176655 Å. The 0→6(0,−1,0) hop is 4.399257 Å and adds the absent winding direction to the orbit-covered graph. This is topology priority, not a rate prediction. The other two missing 4.5 Å orbits are 0→4(0,0,0) and 0→4(1,0,0), both ≈4.463 Å. |
| 5 | Complete state/saddle spectra, reverse rates and truncation/configuration checks | A six-orbit geometric graph is an initial declared model. Longer edges, alternative mechanisms, defect orderings, finite-cell effects and substates need review. Check a global state free-energy network and all equilibrium cycle affinities. |
| 6 | Exact one-vacancy master equation and guarded KMC cross-check | After accepted complete rates exist, solve the periodic vacancy-current Poisson problem. Compare the charge tensor with independent fixed-physical-time KMC and retain directional and uncertainty information. |

The 36 preferred-cathode entries in the manifest are dependency-aware preparation
requests, not completed calculations or a guaranteed final job count. One-class
phonon reuse remains explicitly unapproved and can expand.

Plan version `CP18_cell_cohort_dependencies_v2` makes the accepted common cell
an ancestor of every downstream calculation/review request. Rebuild source
initializers and verify atom/site/supercell/image mappings after a changed
lattice; re-enumerate the full-site geometry rather than carrying the six
source hop orbits forward automatically. The prior plan is preserved for review.

The conditional variational truncation helper can later test whether bounded
omitted reversible hops would materially alter transport at fixed states and
equilibrium populations. It needs independently justified per-pair bounds on
`pi_i*k_ij`, unchanged retained rates and a defensible mechanism list. Neither
pilot has those inputs now. New basins, altered state energies or unmodeled
concerted mechanisms invalidate that fixed-state bound. A geometric radius is
not itself a kinetic convergence criterion.

Prespecify the target's harmonic approximation and any corrections before
generating a primary label cohort. Classical Vineyard and quantum-harmonic TST
are separate physical approximations; alternate calculations are sensitivity
results, not extra independent material observations. The handoff checks their
explicit model identities as well as the electronic DFT protocol.

## Actual source-cell geometry

The cathode source-cell table has 32 ideal vacancy locations. At 4 Å its graph
has 128 directed events and two components of periodic rank 2; at 4.5 Å it has
320 directed events, one component and rank 3. The two archived paths give only
four exact directional event references. Parent-orbit coverage is separate.

At 0.01 Å symmetry tolerance the source geometry has one ideal vacancy-site
class; at 0.001 Å it has eight. The looser symmetry's maximum full-species
coordinate residual is ≈0.002113 Å. This is numerical tolerance sensitivity,
not a physical phase transition. Relaxation and electronic-state checks must
decide actual equivalence. Geometry resemblance alone cannot approve spectra.

For the supported single-vacancy exchange process,

\[
\Delta\mathbf S_{Li}=-\Delta\mathbf r_v,\qquad
\mathbf D_{\sigma,Li}=\mathbf D_v/31,\qquad
\boldsymbol\mu_{Li}=e\mathbf D_{\sigma,Li}/(k_BT).
\]

The denominator 31 counts modeled Li ions in the 127-atom cell. It is not seven
because the smaller parent has eight Li sites. A justified smaller mathematical
quotient would still require physical source-cell normalization. Unresolved
concerted events or electronic substates must be addressed before applying this
identity to a real target.

## Supported resource information

A full 127-atom Hessian has 381 Cartesian coordinates. Unreduced central finite
differences require 762 displaced-force evaluations per displacement size.
Two sizes require 1,524 for one state, or **3,048 for one IS+TS reference pair**,
before reference/convergence calculations and SCF failures. A stable minimum
should have 378 stable modes plus three identified translations; a first-order
saddle should have 377 stable modes, one unstable reaction mode and those
translations. Different constraints require a fresh mode-counting analysis.

No SCF timing is available, so GPU-hours and completion dates are unknown.
Benchmark the first force/relaxation package before budgeting all requests.

Under the conditional one-IS/six-TS plan, the full cathode campaign's two-size
Hessians alone total **10,668 displaced-force evaluations**. Its state/spectrum
reuse is unapproved; extra basins or mechanisms increase this count. The
[resource accounting](checkpoint18_calculation_resource_accounting.csv) also
records the methodology alternatives and exclusions. This is a conditional
force-grid count, not an approved job budget or completion-time estimate.

The [cell-shape controls](checkpoint18_supercell_shape_input_manifest.csv)
exhaust seven commensurate index-2 shapes per source cell. A tilted cathode
alternative increases same-defect image distance from 10.882910 to 14.845684 Å
at the same 255-atom one-vacancy size; this is a geometric improvement over the
existing diagonal proposal, with no measured SCF saving. It changes SOC to one
vacancy among 64 Li sites. The two-vacancy counterpart is an exact source-pattern
replication control: it preserves concentration and the original nearest
vacancy separation, and does not sample new disorder. Match k-point folding and
check relaxed electronic/structural branches before making convergence claims.

IDPP files are optional geometric initializers; one reduces the minimum
atom-pair separation relative to linear interpolation. Rebuild and inspect paths after
accepted endpoint relaxations. IDPP objectives are not DFT energies.

For scale only, lowering a barrier by 10 meV at unchanged prefactor increases
an activated rate by factors 1.47, 1.34 and 1.26 at 300, 400 and 500 K; raising
the barrier gives their reciprocals. These
are Arrhenius sensitivities, not assigned uncertainty or network predictions.
Keep DFT systematic uncertainty, phonon/model sensitivity and KMC statistical
intervals separate.

## Experimental relevance

The [Sato parent synthesis](https://journals.iucr.org/e/issues/2012/09/00/wm2658/index.html)
used 823 K for three days under estimated 12 MPa hydrothermal conditions and
reported quartz impurity. It does not establish a simple synthesis of the exact
vacancy phase. The [Kalantarian study](https://doi.org/10.1039/C2TA01363K) motivates
checking magnetic and polymorphic changes during delithiation. Its publisher
abstract and indexed SI context were reviewed; no transition threshold is
transferred to Li1.9375.

Stability evaluation needs competing phases, exact composition, temperature and
electrochemical/reservoir conditions under a coherent energy protocol. At fixed
Mn/Si/O content the Li grand potential is \(\Omega=G-N_{Li}\mu_{Li}\);
decomposition involving oxygen or other exchanged species also needs those
reservoirs. This applies the general Legendre construction illustrated for
oxygen in [Ong et al., Section 2.3](https://doi.org/10.1021/cm702327g); no phosphate
stability result or Fe Hubbard U is transferred to the silicate. Parent hull
distance and average electrode voltage do not supply
this analysis. A conditional metastable intrinsic mobility can be studied, but
does not prove synthesizability or cycling stability.

Pa–3 Li₂CaSi₂N₄ is a **non-cathode methodology backup**: 24 Li sites, 23 modeled
Li ions and a 4 Å graph with 96 directed events. It lacks accepted prefactors
and rates. LiFePO₄ is a practical future cathode lead requiring a separate
coherent calculation cohort.

## Before the first ML run

Complete the physical pilot, then generate accepted targets for independent,
phase-verified cathode families. Several temperatures of one phase still give
one family. Fewer than 10 accepted families remains blocked; 10–19 permits only
a fixed exploratory grouped baseline. The preferred initial gate is 30 families,
a planning threshold rather than a performance guarantee. The prepared estimator
branch remains unfitted and empirically unvalidated.
