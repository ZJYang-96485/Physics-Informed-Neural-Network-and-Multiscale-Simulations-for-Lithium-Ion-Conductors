# Checkpoint 22G — Phase and literature constraints

**Pmn21 Li2MnSiO4 is a justified structural development candidate, but no dilute-vacancy electronic state or stable experimental SOC is established.** [Sato2012](https://doi.org/10.1107/S1600536812035040) supports the experimental parent used in the preserved 16-atom reconstruction. CP18's integer basis crosswalk and the new full-species mapping link it to the 32-atom MP prototype with about 4.05% volume-per-atom difference. Preserve the MP basis for the source migration network. A parent prototype or average electrode voltage is not a finite-SOC stability certificate.

[Bini et al.2013](https://doi.org/10.1038/srep03452) investigates phase mixtures, impurities and magnetic behavior. Antiferromagnetic transitions near 12 K and high-spin Mn(II) context motivate spin-polarized seeds; they do not determine one Pmn21 microscopic ordering or a room-temperature magnetic ensemble. The P21/n MAGNDATA1.78 structure is explicitly excluded as direct Pmn21 evidence.

[Kalantarian et al.2013](https://doi.org/10.1039/C2TA01363K) flags magnetic-state switching and delithiation-induced polymorphic changes. Its accessible abstract does not establish a numerical U. [Saracibar et al.2015](https://doi.org/10.1039/C4TA03367A), whose primary methods were downloaded and visually inspected, describes a Pmn21 host, many vacancy arrangements and coordination changes at deeper extraction. Its wording reports an effective U of 4 eV and J of 1 eV; the registry retains that wording rather than guessing an implementation or subtracting J again. Those high-extraction results are not observations of this Li1.9375 cell.

The [2017 bulk-strain/migration paper](https://doi.org/10.1039/C7RA03528D) explicitly reports Ueff = U−J = 5 eV. The [2021 bulk/surface paper](https://doi.org/10.1039/D1RA00642H) reports U = 3 eV selected through band-gap sensitivity. These support a bounded PBE control and 3/5 eV sensitivity proposal, not a single preferred U or numerical transfer across projector definitions. Full 2017/2021 PDFs were blocked on retrieval; primary indexed method text and its access limits are recorded. No missing run settings were inferred. [Fisher et al.2013](https://doi.org/10.1039/C3TA00111C) supplies classical defect-chemistry context, not DFT evidence of a localized Mn/O hole in the present supercell.

In simplified rotationally invariant DFT+U,

\[
E_U=\frac{U_{\rm eff}}{2}\sum_{I,\sigma}\mathrm{Tr}[n^{I\sigma}(1-n^{I\sigma})].
\]

The occupation matrices depend on the correlated orbitals/projectors and pseudopotentials. A VASP U number is therefore a sensitivity starting point, not an automatically equivalent QE parameter. No absolute total energy may be ranked across different U or PP cohorts. Retain within-cohort magnetic rankings and physical trend sensitivity; future linear-response U would need its own protocol and resource review. See [literature registry](literature_phase_protocol_registry.csv), [U registry](U_sensitivity_registry.csv) and version-pinned QE documentation under `sources/`.
