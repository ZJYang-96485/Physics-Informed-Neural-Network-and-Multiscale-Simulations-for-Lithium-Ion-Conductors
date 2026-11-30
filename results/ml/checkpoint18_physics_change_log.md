# Checkpoint 18 physics implementation changes

Checkpoint 17 code and its tests remain unchanged. New `checkpoint18_*.py` modules make assumptions and unsupported cases explicit.

| Area | Checkpoint 18 change | Scientific scope |
|---|---|---|
| Periodic geometry | Reduced-lattice minimum images plus independent singular-value-bounded image enumeration | Fractional rounding is not used as a general triclinic distance algorithm. |
| Neighbor counts | Enumerate periodic neighbor images within each distance sphere | Distinct periodic neighbors can share an atom index; an eight-neighbor shell must not collapse to one atom. |
| Point Voronoi volumes | LLL basis, omitted-image distance bound and cell-volume partition check | A point-atom Voronoi cell is not ionic free space. |
| Network topology | Explicit reverse edges; cycle winding rank per connected component | Two disconnected one-dimensional chains are not one two-dimensional network. |
| Vineyard frequencies | Convert ordinary Hz, THz, wavenumber and angular frequency explicitly | No extra `2*pi` for ordinary frequencies; angular conversion supplies the required factor. |
| Mass weighting | Cartesian Hessian to mass-weighted dynamical matrix, then signed ordinary frequencies | Hessian sign is `d²E/dx²`, not `dF/dx`. |
| Zero modes | Explicitly identified, matched exclusions and translation-subspace overlaps | Soft or extra imaginary modes are not silently removed. |
| Phonon scope | Full finite-defect-supercell Gamma spectrum only in the current numerical helper | General-q weighted determinants are explicitly unsupported; supercell/frequency convergence still required. |
| Quantum harmonic option | Harmonic partition-function rate, with zero-point energy counted once | Classical high-temperature limit and quantum detailed balance tested; no tunneling or anharmonic correction assumed. |
| Detailed balance | Log-rate residuals using matching harmonic free energies | Unequal Vineyard prefactors require vibrational free-energy differences, not electronic energy alone. |
| Degeneracy | Separate explicit microscopic edges from lumped state multiplicities | Check `g_i m_ij = g_j m_ji`; degeneracy is not an extra multiplier on an already explicit orbit-expanded edge. |
| KMC clock | Prespecified physical observation times and a censored terminal waiting interval | Event-count stopping is a different finite-time protocol; no fictitious final event is executed. |
| Occupancy | Explicit labeled ions, vacancies and unwrapped displacement | Absorbing full occupancy is recorded honestly. Vacancy direction is opposite the moving-ion event. |
| Uncertainty | Independent-seed Student-t intervals and block-duration/size sensitivity | Within-run blocks need correlation/convergence review; they are not automatically independent. |
| Independent solver | Exact finite-state Poisson corrector for small synthetic exclusion systems | Checks charge and tagged-particle diffusion without reusing the stochastic estimator. |
| Interacting synthetic rates | Explicit pair Hamiltonian with common KRA, reverse-pair checks and positive saddle barriers | Configuration-dependent rates satisfy equilibrium detailed balance; hypothetical parameters are restricted to synthetic validation. |
| Translation-reduced vacancy solver | Vacancy coordinate relative to a tagged ion; periodic exchange and Poisson corrector | Independently checks finite-size tracer correlations and the large-cell simple-cubic limit without sampling or material labels. |
| Segment geometry | Analytic projection onto periodic host images with a singular-value completeness bound | Quantifies sampling error in straight-line point clearance; does not establish a relaxed kinetic bottleneck. |
| Transport conversions | Phase, SOC, T, quantity and carrier conventions required; thermodynamic/electronic conditions explicit | No GITT-to-charge or tracer-to-charge conversion without justified factors. |
| Tensor units | Symmetry/positive-semidefiniteness checks at diffusion-scale tolerances, explicit m² to cm² conversion | No automatic projection, guessed mobility floor or missing-direction zero filling. |
| Global equilibrium cycles | Rate-ratio integrability over contractible and periodically winding loops | Different path-local spectra/constraints cannot silently define inconsistent node free energies. |
| Local phonon counterexamples | Explicit principal-Hessian and spectator-frequency tests | Freezing host motion can remove the unstable reaction mode; outside modes do not automatically cancel. |
| Carrier normalization | Proven-current conversion between per-vacancy and per-Li mobility | Carrier densities must be independently known; a31-ion/one-vacancy normalization differs by31 at the same conductivity. |
| Periodic variational solver | Independent finite-quotient Poisson solution with parallel image-distinct edges and periodic self hops | Supplies no missing rates; pair rate sensitivities are post-target explanatory quantities, not prediction features. |
| Synthetic field response | Stationary drift derivative under local-detailed-balance forcing | Independently checks the Einstein relation without fitting response curves or applying fields to materials. |
| Finite-time moments | Exact spectral tracer MSD/(2t), checked against a closed-form ring and independent moment ODE | Separates finite-block bias from sampling noise; does not count an asymptotic reference as an observation. |
| Spectrum integrity | Reject complex ASE mode arrays and noninteger exclusion indices | Imaginary modes cannot silently disappear during float conversion. |
| Compensated SSA clock v2 | Normalized high/low clock pair, fixed-boundary comparisons and Kahan residence accumulation | Retains positive waits below the accumulated binary64 ULP; no event skipping, minimum-time floor or rate clipping. |
| Invariant angular shape v2 | Average all equivalent fourth-neighbor subsets using exact pair-inclusion probabilities; atan2 bond angles | Original arbitrary selection changes under atom ordering at equal distances. Preserve the old values as audit-only; do not interpret the replacement as proof of tetrahedral coordination. |
| Nonuniform finite-time moments | Stationary-weighted reversible generator and exact spectral equilibrium MSD/(2t) | Checked independently against a moment-equation matrix exponential; separates heterogeneous trapping finite-time effects from stochastic error. |
| Exhaustive synthetic rate table | Cache every canonical global-Hamiltonian rate and retain periodic configuration-current winding | No interpolation or learned rates; intended only for small finite-concentration verification against independent configuration-Poisson solutions. |
| Physical target handoff | Identity/SOC/T/current normalization, tensor-unit recomputation, evidence hashes and independent-family gates | Hashes prove file identity, not scientific correctness. Synthetic and missing targets cannot be silently promoted to material labels. |
| Prepared future model interface | Lazy estimator imports behind an explicit disabled flag and physical target contract | Only the disabled branch and metric calculations are executed in CP18; fitted-estimator behavior is untested and reserved for a later authorized checkpoint. |
| Event probability guard v3 | Positive CDF bins and 53-bit probability-resolution audit around unchanged v2 sampling | Unsupported contrasts are rejected, never clipped; this numerical policy supplies no physical rate cutoff. |
| Conversion evidence integrity | Strict boolean approval flags and real transport tensors | Strings such as `False`, integers, NaN and truncated complex arrays cannot approve a physical conversion. |
| Actual source-cell graph | Ideal vacancy configurations, periodic events and archived endpoint correspondence | Parent geometric orbits do not establish defect rates; carrier normalization uses 31 or 23 modeled Li ions. |
| Symmetry and cutoff sensitivity | Full-species source-cell operations, site/event orbits and 3–6 Å candidate spheres | Tolerance sensitivity and topology saturation do not prove basin equivalence or kinetic closure. |
| Harmonic graph assembly | Explicit state spectra, one common saddle per image-distinct event, global classical/quantum free-energy balance and vacancy-to-ion adapter | Missing records, incompatible protocols/modes and reduced-quotient carrier assumptions are rejected; no material rate is fabricated. |
| Exact winding lattice | Integer Smith determinantal divisors distinguish periodic rank from connected infinite lifts | Three-dimensional graphs can contain interleaved disconnected sublattices; finite periodic boxes can alias them. Tests compare exact predictions with explicit finite graph enumeration. |
| Full Cartesian force grid | Complete central force differences, preserved raw antisymmetry, explicit symmetrization review and same electronic branch | No Hessian from a handful of NEB forces; force noise and displacement truncation have different scaling, and no physical error bound is assumed. |
| Target physics identity | Separate electronic protocol, target physical-model ID and classical/quantum approximation | All planned target-model fields remain unselected; incompatible physical target definitions cannot silently enter one training population. |
| Commensurate supercell shapes | Complete index-2 row-Hermite enumeration and SVD-certified shortest nonzero translations, independently checked against ASE Minkowski reduction | Better self-image separation at fixed atom count does not change the concentration requirement or remove interactions between distinct vacancies; four new inputs remain unrelaxed. |

For the symmetric finite canonical exclusion process, the exact charge coefficient is `Gamma_a a² (M-N)/(M-1)`. On a finite one-vacancy ring, ion-order conservation gives the asymptotic Haven ratio `1/N`. These are synthetic mathematical benchmarks; their coefficients are never inserted into the material dataset.

All real candidates still lack accepted state/saddle phonons and a validated kinetic network. Software correctness therefore does not establish material-level mobility readiness.

A separate classical spectral-error budget propagates independently justified
projected-matrix operator bounds into log-Vineyard limits. It checks mode-sign
separation and the angular-to-ordinary frequency factor; it does not infer force
errors from residual forces or EDIFF. All 21 real Hessian requests retain missing
spectra/error bounds. Quantum and full mobility uncertainty remain separate.

A conditional network-truncation helper adds a rate-based convergence tool:
at fixed states/equilibrium weights and unchanged retained rates, independently
bounded omitted reversible conductances give a directional lower/upper bracket
and a trial-corrector omission budget. Synthetic tests verify its variational
ordering. Both real pilots remain blocked because their accepted rates and
independent upper bounds are absent. No bound is inferred from distance and no
post-rate quantity enters the feature table.

The original heterogeneous study stopped at the first unresolved clock event
(ring12,trap depth6kBT,seed1802005). Its53 completed trajectories and source code
remain intact. A separate v2 engineering reproduction completed the same
5million-expected-event physical horizon, preserving the problematic positive
wait; a fresh, uniformly prespecified192-seed cohort validates the corrected
clock. A change of time units alone cannot cure a relative clock-resolution
problem. The original homogeneous runs and their unfavorable intervals are also
preserved; deterministic replay is not additional independent evidence.

The exact finite-time tracer check finds a maximum0.1404% theoretical bias at
the primary50s block length in the three checked3D single-vacancy cells.
Direct tracer estimates agree with the finite-time reference within0.3607%.
Larger visible Haven-ratio differences can reflect collective-denominator
sampling uncertainty. Both finite-time and asymptotic comparisons are retained.

The current event engine supports single-ion vacancy exchanges. A path with
possible concerted motion or a reconstructed intermediate basin still needs
mechanistic review and, if appropriate, a different explicit event model.

The angular-shape correction affects28 of867 archived representative structures.
The replacement is invariant across all867 structures under atom reversal,
unimodular shear, exact periodic replication, and rigid rotation/translation.
All104,280 feature comparisons are retained; proposed primary predictors have
zero tolerance failures. Raw lattice metrics are deliberately excluded, and
six legacy-shape comparisons expose the original representation dependence.
Original CP18 feature/registry snapshots are preserved under
`checkpoint18_sources/descriptor_v1_before_tie_audit/`.
