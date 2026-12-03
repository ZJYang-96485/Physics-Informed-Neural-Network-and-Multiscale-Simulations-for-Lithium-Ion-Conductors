# Checkpoint 22H — Mn correlated orbitals and QE7.6 implementation

**Both Mn UPFs meet static orbital prerequisites; actual QE/GPU behavior is pending.** The [compatibility matrix](Mn_Hubbard_projector_compatibility.csv) confirms 3s/3p reference states, nonzero 3d atomic pseudo-wavefunctions, l=2 beta projectors and augmentation. The exact files differ between PSLibrary PAW and GBRV ultrasoft. No parsing/SCF/force calculation was run with the actual WSL binary.

Version-pinned QE 7.6 documents from CP22G define `atomic` projectors from atomic orbitals and `ortho-atomic` from Löwdin-orthogonalized atomic orbitals. The latter is the primary proposal. Its occupation matrices depend on PP/projector choice; identical numerical U does not make VASP and QE equivalent. `norm-atomic` normalizes rather than orthogonalizes. `wf` and `pseudo` are different constructions; the latter requires additional all-electron wavefunction information, which cannot be assumed from a beta projector alone. QE 7.6 documents forces/stress for atomic, ortho-atomic and pseudo projectors; this is source capability, not verification of the installed GPU executable.

Use collinear spin polarization and the four preserved CP18 seed classes. Different short aliases such as Mn1/Mn2 allow opposite initial moments while retaining one underlying elemental PP hash. Optional localization aliases must receive identical PP, U and projector treatment. Apply the Hubbard correction to **every Mn alias**, not only one label. QE 7.6's absolute starting-moment convention preserves the ±5 μB initial seeds; these do not fix final moments or prove the magnetic ground state.

`starting_ns_eigenvalue` can initialize orbital occupations, while `Hubbard_occ` sets an initial manifold occupation rather than total electron number. Such seeds must be released and inspected for stable electronic solutions. No O-hole assignment is justified before charge/spin/occupation evidence. Neutral defect electron count 781 is conditional on these exact files, not a reason to impose zero final spin.

For simplified rotationally invariant DFT+U,

\[
E_U=\frac{U_{\mathrm{eff}}}{2}\sum_{I\sigma}\operatorname{Tr}[n^{I\sigma}(1-n^{I\sigma})],
\qquad U_{\mathrm{eff}}=U-J.
\]

Retain PBE control, Ueff 3 and 5 eV as sensitivity cases from CP22G literature. Do not add J/J0 again to these Ueff proposals. Different projector definitions need separate calibration; no chosen U or new linear-response calculation is claimed. Within-U magnetic comparisons and bounded sensitivity precede a coherent parent/endpoints cohort. Source documentation references and exact previous-file hashes are in [input provenance](input_provenance_manifest.csv).
