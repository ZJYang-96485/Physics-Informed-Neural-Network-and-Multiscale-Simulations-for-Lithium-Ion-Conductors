# Checkpoint22B — Li2MnSiO4 atomic mobility feasibility

**Decision: no real-material KMC or charge-mobility target.** Existing CP17–18 TST,KMC,periodic graph and detailed-balance implementations are reused unchanged. Parent phase identity is useful preparation evidence,but it does not qualify a finite-vacancy physical system.

## Verified source identity and carrier basis

The [Pmn21 Li2MnSiO4 parent](https://doi.org/10.1107/S1600536812035040) retains its existing full-coordinate phase match. The exact archived source supercell is2×2×1 relative to the stored32-atom parent:128 pristine atoms,32Li sites. Removing oneLi gives127 atoms,31 modeledLi and nominalLi31Mn16Si16O64. The vacancy fraction is1/32. An experimental SOC or stable finite-SOC phase is **not** inferred from that nominal defect count.

Two original DFT source paths were read independently from the existing archive. Atom identities/order,PBC,127-atom composition and source member SHA256s agree;original max−min range labels reproduce without alteration. Source path ranges are approximately0.4973 and0.7505eV. Endpoint max forces span0.0756–0.0971eV/Å. These residuals and missing stable-mode evidence prevent promotion to independently verified equilibrium basins. The sampled highest-energy image is not certified as a converged transition state.

## Network completeness: geometry versus kinetics

Current source-cell events were re-audited using CP18's existing periodic-edge/topology implementation,retaining explicit reverse edges and winding vectors.

| cutoff_A | candidate_directed_events | candidate_components | candidate_winding_dimension | exact_archived_directed_references | geometric_undirected_orbits | missing_geometric_orbits | accepted_rates |
|---|---|---|---|---|---|---|---|
| 4.0 | 128 | 2 | 2 | 4 | 3 | 1 | 0 |
| 4.5 | 320 | 1 | 3 | 4 | 6 | 4 | 0 |

At4Å,one of3 geometric undirected orbits lacks an archived reference;at4.5Å,four of6 lack one. Only4 directed source references exist:3.125% of128 candidate events at4Å and1.25% of320 at4.5Å. Those percentages describe **exact source geometry references**,not accepted rates. Parent-symmetry-expanded coverage must not become actual finite-defect event evidence. The exact-reference subgraph has periodic winding rank0,although the larger proposed graph has rank2/3 at the two cutoffs.

All32 ideal vacancy states have no accepted G,no accepted stable-mode spectrum and unresolved relaxed/electronic basin identity. Accepted physical rates remain zero. Adding a geometric edge can restore dimensional connectivity but does not establish a physically accessible route;distance cutoff saturation cannot bound omitted rates.

## Required calculations and unresolved physics

1. Resolve a common electronic/magnetic/polaron protocol,charge state,smearing/k-point treatment and finite-SOC phase stability. The source nonspin PBE reference is not proof of an appropriate Mn ground-state network. VASP smearing free energy is not automatically an ionic node Gibbs energy.
2. Independently relax and verify compatible vacancy endpoints;identify distinct relaxed/electronic basins before applying symmetry reuse. At0.01Å geometric tolerance the ideal source cell has1vacancy class/6event orbits at4.5Å;at0.001Å it has8classes/40geometric orbits. This is tolerance sensitivity,not proof that forty physical saddles exist.
3. Refine the2 archived mechanisms and establish the4 missing4.5Å orbit mechanisms under the accepted protocol. Preserve forward/reverse direction and common-state energies. Verify kinetic closure or physically justified omission bounds,not only geometric reachability.
4. Calculate compatible initial-state and saddle spectra,explicitly handling masses,constraints,zero modes,eigenvectors and exactly one saddle unstable mode. Check displacement size,supercell/q sampling and phonon uncertainty. No arbitrary10^13s^-1 prefactor is assigned.
5. Enforce detailed balance from common free energies/prefactors and an explicit configuration ensemble;then reuse the periodic corrector and guarded KMC with finite-time/replica checks. Only after all physical gates pass can a charge-mobility target be accepted.

The existing conditional plan contains1initial-state plus6saddle full Hessians for this127-atom candidate,two displacement sizes and10,668 unreduced displaced-force evaluations. One IS+TS two-size reference alone requires3,048. These are conditional accounting floors assuming later-validated state/saddle reuse;they exclude relaxations,NEB steps,reference forces,electronic/cell convergence,restarts and additional basins. Hardware time is unknown. Zero jobs or force evaluations were launched here.

`atomic_network_completeness.csv`,`atomic_orbit_requirements.csv`,`atomic_source_path_audit.csv`,`atomic_input_gates.csv`,`atomic_calculation_requirements.csv` and `atomic_symmetry_tolerance_audit.csv` preserve exact identifiers and evidence. The original CP18 calculation manifest remains untouched.

## Reuse conclusion

The synthetic TST/detailed-balance,KMC,periodic corrector,unit/carrier conversion and geometric topology tests pass in the existing environment. This validates those numerical invariants,not the candidate's rates. A future single-vacancy exact corrector can cross-check KMC after input qualification. Material mobility remains unavailable;no zero or guessed diffusivity is substituted for missing physics.
