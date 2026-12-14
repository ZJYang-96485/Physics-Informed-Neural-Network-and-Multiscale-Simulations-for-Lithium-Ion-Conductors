# A resistance-dependent trade-off at fixed particle size

**CONDITIONAL for design. GO for the fixed-geometry calculations.** U34 carries more x-directed current at the nominal resistance. U12 fills and empties faster, has less variation during uptake and carries more z-directed current. These are distinct loads on the same 4 μm bounding cube.

## What was held fixed

Restoring the original parent digests recovers 408 of 512 active voxels, or 79.6875%, and accessible area 5.625 L² for both designs. The box edge is neither a fitted diameter nor a grain size. The support is faceted. Refinement subdivides each voxel while preserving material identity. Both tests use an eightfold basal contrast, normal resistance β = 0.06 and sheet coefficient τ = 0.003. Bath exchange Bi = 1. All four values are design scenarios.

| Quantity | U34 | U12 |
|---|---:|---:|
| Shape, texture | Axial, mixed | Equiaxed, aligned |
| Active grains | 24 | 19 |
| Total grain boundary area / L² | 6.672 | 5.531 |
| Boundary area normal to x / L² | 0.938 | 1.969 |
| Volume mean D*xx | 0.916 | 0.981 |
| Through-flow x at 64³ | 0.56630 | 0.55978 |
| Through-flow y at 32³ | 0.36646 | 0.36522 |
| Through-flow z at 32³ | 0.19554 | 0.25307 |
| Diagonal of affine tensor at 24³ | 0.705, 0.459, 0.286 | 0.697, 0.451, 0.341 |
| Top-decile flux share at 32³ | 18.27% | 17.60% |
| Flux coefficient of variation at 32³ | 0.505 | 0.416 |
| Scaled time to 80% at 24³ | 0.31602 | 0.30676 |
| Scaled time to release 80% at 24³ | 0.31528 | 0.30636 |
| Peak spatial standard deviation at 24³ | 0.11916 | 0.10760 |

The full symmetric apparent tensor is in [Apparent_Dirichlet_Tensor.csv](../data/Apparent_Dirichlet_Tensor.csv). External affine values constrain every surface in that calculation. Two driven caps with insulated side walls measure a different finite-domain response. Positive eigenvalues and reciprocity were checked. Small y differences remain unresolved against the mesh changes.

## What explains the reversal

Both masks contain a connected high-D*xx path. U12 has the higher mean axial coefficient yet presents more grain-boundary area normal to the drive. At 32³, removing the normal resistance gives U12 a 0.0271 lead. Tripling it gives U34 a 0.0512 lead. The sign switch lies between 0.75 and 0.80 times nominal on four independent finite-volume meshes. Local interpolation at 80³ gives 0.7785, or β ≈ 0.0467. The bracket is the defensible resolution. A change in sheet connectivity, terminations, material state or exterior access would require a new sweep.

Shape and texture are separate interventions within each parent seed. U12 with aligned texture improves from 0.555 to 0.577 upon switching to axial grains. In U34 with axial grains, changing mixed to aligned texture reduces G from 0.562 to 0.542. The geometry change rebuilds contacts. It cannot isolate a single contact. Reassigning the exact orientation list within each mask gives ranges 0.509–0.603 for U34 and 0.513–0.566 for U12, including the original. The unweighted orientation distribution survives permutation, while volume weights can change. Thus neither grain count nor a texture average explains the full ranking.

At scaled time 0.10, the 16³ screen places 2.45% of U34 and none of U12 below 0.2 filling. Both are connected to the external load. The transient test represents a linear reservoir perturbation. Absolute chemical mobility, exchange and cycle life remain unknown.

[Directional and local checks](../data/Directional_Qualification.csv) · [Resistance bracket](../data/Switch_Bracket.csv) · [Controlled shapes](../data/Matched_Interventions.csv) · [Assignments](../data/Permutation_Controls.csv) · [Exchange](../data/Release_Qualification.csv) · [Equations 1–12](Physics_Equations_and_Sources.pdf)
