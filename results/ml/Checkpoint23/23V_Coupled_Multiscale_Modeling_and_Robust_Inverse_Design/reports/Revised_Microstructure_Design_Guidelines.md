# A shortlist for the next design decision

**Prioritize V9430 for directional conductance and compare V9548 with U12 for uniformity.** Use U34 to test normal resistance and U32 as a fast-filling control. All are simulated designs inspired by NMC811. A 4 μm bounding cube fixes length, while solid amount and grain architecture can differ.

| Design | Grains | Active fraction | Nominal G | Triple-resistance G | Scaled time to 80% | Peak spread |
|---|---:|---:|---:|---:|---:|---:|
| V9430 | 9 | 0.7910 | 0.60746 | 0.57753 | 0.30489 | 0.11861 |
| V9548 | 9 | 0.7949 | 0.59286 | 0.54056 | 0.30422 | 0.11195 |
| U12 | 19 | 0.7969 | 0.55978 | 0.48284 | 0.30294 | 0.11013 |
| U34 | 24 | 0.7969 | 0.56630 | 0.53371 | 0.31206 | 0.12144 |
| U32 | 19 | 0.7949 | 0.55331 | 0.48064 | 0.30174 | 0.11134 |

The [independent two-cap calculation](../data/Independent_Selection.csv) uses 64³. The [bath calculation](../data/Uptake_Audit.csv) uses 32³ and Δt* = 0.00125. A change of loading can change the ranking. The 0.00120 time difference between U32 and U12 is smaller than the combined mesh and time changes. The joint uptake study similarly finds no robustly fastest candidate.

## Read the geometry before choosing

- **V9430** has elongated axial grains and x-normal boundary area 0.469 L². Its volume-mean axial coefficient is 1. V9548 also has mean axial coefficient 1 and the same number of grains, yet has 1.141 L² of x-normal contact. This makes contact crossings a useful screening feature. The two shapes also differ in pore positions and orientation assignments. The comparison alone does not establish causality.
- **V9548** retains relatively high G with radial morphology, aligned orientations and less spatial variation than V9430. Its lead over V9430 in one low-resistance scenario remains below the mesh-change check. The finer matched study divides the lowest-spread count 34 to 30 between U12 and V9548.
- **U12 and U34** preserve the original matched volume and area. Which has higher G depends on normal resistance. U12 maintains better uniformity and faster nominal filling. U34 provides a high-resistance control.
- **U32** has a low nominal uptake time. Keep its original radial geometry and one-voxel pore when comparing it to the equiaxed U12. Adjusting only the labels after refinement would change the question.

## Disposition of the other candidates

U13 has an 8 μm bounding edge and a native slit. U10 has a 6 μm edge and internal voids. Keep them as size and access tests. A normalized time alone cannot rank them against a 4 μm particle. V9313 and V9618 also passed independent checks. V9313 has G = 0.60150, t*₈₀ = 0.30927 and spread 0.11721. V9618 has G = 0.58141, t*₈₀ = 0.30812 and spread 0.11839. They remain in the confirmation data. The five above were chosen to cover distinct engineering questions. The [observed five-objective front](../data/Candidate_Pareto_Front.csv) concerns the prospective search only.

Keep a connected fast direction, reduce unnecessary crossings normal to the drive, and measure how accessible the surfaces are under the intended load. Evaluate filling uniformity independently of through-flow. Do not prescribe a manufacturing process from the voxel labels. Validate physical property ranges and orientation tolerances before fabricating a preferred architecture.

[Parent descriptors](../data/Candidate_Physical_Descriptors.csv) · [Sensitivity](Microstructure_Robustness_Assessment.md) · [Design figure](../figures/Candidate_Comparisons/18_Flagship_Design.pdf)
