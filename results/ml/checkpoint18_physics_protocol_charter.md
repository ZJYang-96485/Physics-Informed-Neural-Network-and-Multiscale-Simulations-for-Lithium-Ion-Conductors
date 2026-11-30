# Checkpoint18: physical target and calculation charter

This is a preparation document. No settings below have been executed in DFT,
and no real-material mobility label has been accepted.

## One target, one carrier normalization

The proposed scalar target is `log10(trace(mu_charge)/3)`, with mobility in
cm²/(V s). The normalization is **all explicitly modeled Li+ ions** at a stated
composition and temperature. Directional diffusion/mobility tensors remain
available; missing graph directions are unknown, rather than physical zeros.

For an equilibrium process, define the collective ion displacement
`S(t)=sum_i[r_i(t)-r_i(0)]`. Then

\[
\mathbf D_\sigma=\lim_{t\to\infty}
\frac{\langle\mathbf S(t)\otimes\mathbf S(t)\rangle}{2N_{Li}t},
\quad\boldsymbol\mu_{Li}=\frac{e\mathbf D_\sigma}{k_BT},
\quad\boldsymbol\sigma_{ion}=n_{Li}e\boldsymbol\mu_{Li}.
\]

Tracer diffusion uses the sum of individual squared displacements and omits
their cross-correlations. A Haven ratio, thermodynamic factor, or carrier density
is used only when independently supported in the matching convention.
Van der Ven et al., [2001](https://doi.org/10.1103/PhysRevB.64.184307), supports
the separation of collective transport and thermodynamic driving forces.

Some experimental defect models instead use
`sigma_ion=n_vacancy*e*mu_vacancy`. The primary
[Amin–Weichert–Maier poster](https://www.fkf.mpg.de/3118099/PosterDefect_final.pdf)
does so in Eq5. For a proven complementary fixed-site vacancy/ion process,
`sum(dr_ion)=-sum(dr_vacancy)` gives

\[
n_{Li}\mathbf D_{\sigma,Li}
=n_v\mathbf D_{\sigma,v},\qquad
\boldsymbol\mu_{Li}=\frac{n_v}{n_{Li}}\boldsymbol\mu_v.
\]

Thus a 31-ion/one-vacancy cell has a factor31 difference between those two
mobility normalizations at the **same conductivity**. This is an algebraic
example, not a material prediction. Unknown experimental vacancy concentration
cannot be inferred from the nominal formula or a reported activation energy.

A separately isolated ionic conductivity can be normalized directly to an
independently known **total Li density** for the per-Li target, without assuming
a vacancy mobility or a Haven ratio. A vacancy concentration is required when
starting from a vacancy-normalized transport coefficient. Phase, composition,
temperature and the current definition must still match in either route.

## DFT cohort decision before target generation

The archived LiTraj cohort uses fixed MP-derived lattice vectors, non-spin PBE,
520 eV, Gamma sampling and no Hubbard U in the inspected source script. This
provides internally traceable endpoints, but does not establish a sufficiently
accurate physical description of a magnetic transition-metal cathode. Exact
PAW release and original convergence logs are still absent.

Two possible calculation branches must remain distinct:

1. Source-compatible diagnostic refinement: inspect the existing source result
   under its documented settings, without treating it as validated experimental
   physics.
2. A newly chosen cathode-appropriate protocol: benchmark spin states, any U,
   PAW release, electronic convergence, k mesh, cutoff and lattice relaxation.
   Recompute associated equilibrium structures, endpoints, saddles and phonons
   consistently. Do not attach old source barriers to new-protocol geometries.

The calculation manifest specifies force/barrier convergence proposals, not
hardware timings. A change of cell, SOC, charge compensation or electronic
branch is recorded as a new calculation cohort. Neutral Li removal also changes
the electron count; its redox localization must be checked rather than inferred
from the removed atom's label.

The original 9,261 image headers contain both named `energy` and `free_energy`
results. Their reconstructed forward barriers differ by a median 2.61 meV and
as much as 236.69 meV; 303 paths differ by more than 10 meV. The preferred cathode's
two differences are approximately −9.16 and −12.88 meV. These are **energy-convention
diagnostics**, not measured uncertainty, proof of an erroneous source, or a
replacement dataset. [VASP's official documentation](https://vasp.at/wiki/index.php/Smearing_technique)
states that forces/stress correspond to the smearing free energy and require
smearing convergence. Gaussian `ISMEAR=0,SIGMA=0.1eV` does not specify a physical
electronic or ionic temperature. The ASE parser variable `energy_zero` concerns
electronic smearing extrapolation, **not nuclear vibrational zero-point energy**.
The added electronic-smearing/k-mesh request makes those choices explicit before
any endpoint/saddle/phonon cohort is accepted.

At a fixed archived cell, the modeled harmonic basin contribution is a
**Helmholtz** free-energy contribution. The code's conventional `G` labels mean
the state free energy of the explicitly chosen ensemble; they do not establish
isobaric thermal expansion or a Gibbs phase diagram. A common external pV term
cancels between states at the same constrained volume. Synthesis/stability
grand potentials require their own thermodynamic conditions and competing
phases. Record the fixed-cell/ensemble choice in the target physical-model ID.

The current rate assembler uses harmonic TST with unit transmission coefficient
(`kappa=1`). It has no material recrossing, tunneling or anharmonic correction.
The optional quantum helper changes the harmonic partition factors; it does
not supply those dynamical corrections. The electronic surface/branch and
its equilibration assumptions must also be stated. Numerical rate consistency
does not establish the accuracy of these material assumptions.

## Full and local phonons

With ordinary frequencies `nu` in Hz,
`nu*=product(nu_IS)/product(nu_TS,stable)` has units s^-1. Angular frequencies
are converted once through `nu=omega/(2*pi)`. The Cartesian Hessian must be mass
weighted before interpreting its eigenvalues. Exactly one physically identified
unstable reaction mode is removed at a first-order saddle; only physically
identified, matched zero modes may be excluded.

The full 127-atom cathode Hessian requires 762 unreduced central-difference force
evaluations per displacement size, or 1,524 for two sizes. The 107-atom methodology
pilot requires 642 and 1,284, respectively. These are force-evaluation counts, not
SCF iterations, GPU-hours, or wall-clock estimates. The
[ASE documentation](https://docs.ase-lib.org/ase/vibrations/modes.html) specifies
the atom subset and plus/minus displacement convention.

The full Cartesian force-grid assembler retains
`H[q,p]=-[Fq(+delta_p)-Fq(-delta_p)]/(2delta)`, its raw antisymmetric part and
every force-record reference. It requires exactly 6N paired force arrays from
one electronic protocol/branch. A symmetrized matrix is exposed only after
explicit review; mode stability and phonon convergence are never inferred.
Central truncation is O(delta²), whereas an independently justified component
force-error bound epsilon_F gives a conditional Hessian-entry bound
epsilon_F/delta. Neither EDIFF nor a residual endpoint force establishes that
bound. Verify branch continuity and electronic force precision at displaced
geometries; numerical translation modes are identified by eigenvectors rather
than an absolute frequency threshold. No material force grid is available here.

The new **classical spectral-error budget** makes the log-product sensitivity
explicit. For independently bounded total errors in the same physically
projected symmetric dynamical matrices, the Rayleigh/min-max inequality gives
`|delta(lambda_i)| <= eta`, where `lambda=omega²`. Each IS/TS retained mode must
stay separated from zero by more than its bound. With positive IS eigenvalues
`lambda_I` and positive TS eigenvalues `lambda_S`, excluding its single unstable
mode, the conditional limits are

\[
\ln\nu^*_{lo}=\tfrac12\left[\sum_I\ln(\lambda_I-\eta_I)
-\sum_S\ln(\lambda_S+\eta_S)\right]-\ln(2\pi),
\]
\[
\ln\nu^*_{hi}=\tfrac12\left[\sum_I\ln(\lambda_I+\eta_I)
-\sum_S\ln(\lambda_S-\eta_S)\right]-\ln(2\pi).
\]

The factor `2*pi` is required here because these eigenvalues are angular
frequency squared; the ordinary-Hz product formula needs no extra factor.
Dense symmetric perturbations and tight diagonal limits verify the derived
bounds. A Cartesian-Hessian operator bound converts conservatively through
`eta <= epsilon_H/min(mass)` with the documented SI conversion. A force-noise
contribution alone is **not** a total bound: displacement truncation, projection
and other numerical corrections still need review. Uncertain mode signs block
the calculation instead of prompting deletion of soft/imaginary modes.
Differences between two displacement sizes or SCF settings can diagnose
convergence, but do not by themselves prove an absolute error bound without an
independently justified error model.

No real spectrum or total error bound is available for any of the 21 conditional
Hessian requests. Their [readiness table](checkpoint18_phonon_error_readiness.csv)
therefore remains false/missing. This classical numerical bound is not quantum
rate uncertainty, DFT systematic error, or a material mobility interval. A full
target uncertainty analysis must also preserve coherent barrier/state energies,
their induced equilibrium weights and the network assumptions.

`checkpoint18_optional_local_phonon_benchmark_plan.csv` records actual atom-index
subsets selected from IS/FS geometry. This can guide a future cost benchmark.
A frozen local Hessian is a principal submatrix: outside modes do not generally
cancel, and freezing host motion can remove the negative reaction mode. A
constrained cluster has no automatic three rigid-translation exclusions. Local
rates require comparison with a full reference, mode-vector review, radius and
displacement convergence, and one consistent state free-energy definition.

Full finite-supercell Gamma spectra are supported by the code; general q-mesh
weighted determinants are explicitly unimplemented. One Gamma calculation is
not a phonon/prefactor convergence result; see
[Koettgen et al.](https://doi.org/10.1039/C6CP04802A), whose primary abstract was
reviewed while its full author PDF remained blocked.

## Network and rate acceptance

Each undirected activated event has one common saddle and explicit reverse
event. Parent symmetry does not prove equivalence between separately relaxed
finite-vacancy configurations. State degeneracy and outgoing event multiplicity
must be counted once; the moving ion and vacancy have opposite directions.

Pairwise barrier algebra is necessary but insufficient. All rate ratios must
be differences of the same global state log weights. Their sum around every
contractible **and periodically winding** cycle must vanish at zero external
field. Path-specific local constraints or inconsistent state spectra can violate
this even if each independently considered pair appears plausible.

`checkpoint18_periodic_corrector.py` implements an independent reversible
periodic master-equation solution using the Poisson relaxation and variational
form in [Trinkle2018, Eqs7–12](https://doi.org/10.1103/PhysRevLett.121.235901).
It handles image-distinct parallel edges and periodic self hops. Its rate
sensitivities are post-rate explanatory quantities and are excluded from the
input features for targets built from those same rates. Solving this equation
does not establish that a material's mechanism list or rates are complete.

The new compensated-clock SSA version preserves short positive waits that can
be lost when added to a very large binary64 accumulated time. It does not floor
the wait or modify a rate. The original implementation and stopped trapping
study are retained for audit. Single-ion vacancy exchange remains the supported
event type; possible concerted source paths require mechanistic review rather
than automatic insertion into this event engine.

The guarded v3 entry also checks positive cumulative-event bins and a conservative
probability-resolution bound before using the preserved v2 sampler. Unsupported
numerical contrasts are rejected instead of deleting rare pathways. All 27
declared synthetic rate ranges satisfy the 1e−8 policy; unknown real-material
rate ranges are not thereby certified. Transport-conversion approvals must also
be actual booleans: CSV strings, integers and NaN cannot approve conversions.

The full source-cell tables retain 32 cathode and 24 nitride ideal vacancy
locations, periodic event images and archived endpoint links. Within the exact
single-vacancy exchange model, all-Li charge diffusion equals vacancy-current
diffusion divided by 31 or 23, respectively. Carrier count is not the number
of nodes minus one in an arbitrary smaller mathematical quotient. No real
state free energies or rates are assigned in these tables.

The event-by-event vacancy/current identity is exact for the supported ideal
single-ion exchange model. Real endpoint relaxations can add a bounded
state-local displacement: `d_ij -> d_ij + u_j-u_i`. Such terms telescope and do
not change asymptotic diffusion when a consistent basin/site mapping exists;
the periodic-corrector gauge test verifies this numerically. Raw uncorrelated
jump variance and finite-time MSD can change. Unmapped ion permutations,
concerted winding or different electronic basins are not automatically bounded
corrections and cannot be discarded by invoking this identity.

The cathode coordinates give one ideal vacancy class at 0.01 Å tolerance but
eight at 0.001 Å. Neither tolerance approves defect-spectrum reuse. New candidate
orbits appear through 6 Å even after geometric rank reaches three; omitted-rate
and mechanism error cannot be bounded by hop length alone. See the
[first-pilot execution brief](checkpoint18_first_pilot_execution_brief.md).

### Conditional kinetic-truncation bound

For fixed microscopic states, equilibrium weights `pi`, and retained rates,
the variational functional for a direction `a` is

\[
a^T D a=\min_\phi\frac12\sum_{i,j}\pi_i k_{ij}
   [a\cdot d_{ij}+\phi_j-\phi_i]^2.
\]

Suppose every omitted image-distinct reversible pair is identified and has an
**independently justified** equilibrium-conductance upper bound
`0 <= pi_i*k_ij = pi_j*k_ji <= cbar_ij`. Nonnegative additions to the
functional give the project-derived directional ordering

\[
D_{retained}\preceq D_{true}\preceq D_{all\ upper}
\preceq D_{retained}+B,\qquad
B=\sum_{missing\ pairs}\bar c_{ij}
 (d_{ij}+\chi_j-\chi_i)\otimes(d_{ij}+\chi_j-\chi_i),
\]

where `chi` is the retained-network corrector and each undirected pair is
counted once. This follows from the reviewed variational principle in
[Trinkle2018, Eq10–12](https://doi.org/10.1103/PhysRevLett.121.235901);
the omitted-edge bound itself is our derivation, not a quoted paper formula.
The new helper independently solves the all-upper envelope and also evaluates
the trial-corrector bound. Analytic and asymmetric synthetic tests verify
normalization, tensor ordering, rotation/scaling and bounded site-gauge
invariance. Evaluation uses floating point rather than interval arithmetic.

This does **not** bound omitted basins, changed state energies/equilibrium
weights, changed retained barriers, concerted mechanisms outside the stated
state space, or unknown event families. Hop distance alone supplies no rate
upper bound. Both pilots currently lack the required inputs, so their
truncation-bound table remains explicitly blocked with no numerical material
bound. These quantities are post-rate convergence diagnostics, excluded from
prediction features for a target constructed from those same rates.

## Experimental and practical scope

The preferred experimental parent is Pmn21 Li2MnSiO4. Its Li1.9375MnSiO4 source
vacancy configuration is not independently established as stable under a
specific operating condition. MP's computed electrode annotations apply to a
different Li1.5-to-Li2 interval and cannot certify this vacancy state's stability.
The Sato parent crystal was obtained by a hydrothermal route reported at 823 K
for 3 days with estimated 12 MPa; phase verification does not prove an inexpensive
ambient-pressure synthesis of the vacancy state.

LiFePO4 is a practical future cathode alternative, outside the strict LiTraj
cohort here. Existing Devi coordinates are a reconstruction with different
supercell concentrations from the original paper. Published single-crystal
transport findings also differ: the primary author poster reports similar b/c
transport, whereas [Li et al.2008](https://doi.org/10.1016/j.ssi.2008.06.028)
reports predominantly b-axis transport in its publisher abstract. Do not average
these into one label, equate Pnma and Pbnm axis names, or infer that a perfect
ordered-crystal path calculation captures specimen defects and processing.

The LiTraj source cohort contains Li pathways, not a balanced Li/Na mobility
dataset. A future Na cohort needs its own exact structures, compositions,
protocols, complete rates and family grouping. No Na mobility observations are
created by changing an ion label.
