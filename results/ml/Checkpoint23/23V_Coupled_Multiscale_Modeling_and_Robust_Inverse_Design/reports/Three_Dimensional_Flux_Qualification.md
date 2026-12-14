# Which fields can support a design decision?

**GO on the admitted fixed geometries. NO-GO for general oblique extrapolation.** The 23U statement about 60 parents concerns steady 16³ to 32³ refinement of discrete masks with axis-aligned principal coefficients. All 60 pass scalar and vector gates. Five also have an independent 64³ scalar comparison. On the original transient screen 56 of 60 times and all 60 peak spreads passed. Current conservation alone cannot certify a pointwise map.

## Gates and controls

The existing hybrid cell and trace solver uses integrated outward currents, two half-resistances and a joined sheet network. Surface currents can enter or leave a facet. Bulk currents on opposite sides of a conducting boundary need not cancel independently of its tangential divergence. The independent check reconstructs wall values and the local constitutive matrix, including the signs of half-face drops. Conservation uses local cell and free-face residuals plus total imbalance. Concentrations, common traces and reconstructed wall values must lie in [0,1] within 10⁻⁷. The constitutive residual must be below 10⁻⁶. See [equations 1–12](Physics_Equations_and_Sources.pdf), fields/hybrid.py and design/reference.py.

Accepted steady scalars require strict checks on both levels, a positive reference and relative G difference below 5%. Fields additionally require relative L² errors below 10% for concentration and the flux vector, upper and lower decile Jaccard overlap of at least 0.5, and regional magnitude difference below 10% on the fine-grid hot region. Fine vectors are averaged before taking their magnitude. These engineering gates do not imply a proof of convergence. Local maxima and instantaneous streamlines are explanatory views only.

[All prior comparisons](../data/Historical_Qualifications.csv) retain the old labels. [Directional qualification](../data/Directional_Qualification.csv) independently repeats U34 and U12 under x, y and z drive. Both also pass 32³ to 64³ vector checks along x. The [two-point control](../data/Independent_Refinement.csv) assembles its own aligned bulk matrix and explicit sheet nodes. It shares the voxel incidence convention. It probes discretization and coding errors, while the physical error of approximating a real curved grain remains open.

## Exchange and storage

The time solver integrates backward Euler storage with zero initial filling. All connected accessible surfaces see the same bath. At t* = 0.6 the two matched particles switch to release. The primary pair separates timestep halving at 16³ from spatial refinement to 24³ at Δt* = 0.005. Maximum normalized imbalance across these runs is below 5 × 10⁻¹². For the wider campaign the joint 8³/0.02 versus 16³/0.01 time screen admits a 10% change. It couples two errors. Peak spreads in that screen remain diagnostic until separately refined. Slit exposure changes bath exchange only. An internal sealed pore is inactive.

## Where the method fails

Of 32 fresh oblique channel parents only three pass both steady gates. Many reconstructed wall values exceed the prescribed range, even with small residuals. The independent axis-aligned channel cohort passes 32 of 32. In a second challenge using a single measured orientation bank, all 80 low-contrast assignments pass, while only two of 80 high-contrast assignments pass. These exclusions are part of the finding. Rejecting cases makes accuracy on surviving members conditional. Future numerical work should target a bounded oblique discretization at edges and corners with a manufactured interface solution.

[Qualification table](../data/Field_Qualification_Table.csv) · [Specimen sensitivity](../data/Site5_Assignment.csv) · [Field data guide](Field_Data_Guide.md)
