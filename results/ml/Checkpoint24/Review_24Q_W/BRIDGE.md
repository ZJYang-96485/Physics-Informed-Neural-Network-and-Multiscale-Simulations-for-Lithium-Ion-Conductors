# Follow one crystal orientation to predicted voltage

[Site 5 plates](ebsd/Site5.pdf) · [Rotated-tensor equations](ebsd/EBSD.md) · [Material evidence](MATERIALS_AND_STRUCTURE.md) · [Material sources and hashes](materials/sources.csv)

## A worked example from the original 24F section

1. **Measure the pole.** In NMC811 Site 5 grain 26712, the 16 × 16 pixel window contains 214 of that grain's 685 registered pixels. A trigonal symmetry-aware mean over its native pixels gives the crystal c axis in specimen coordinates $\mathbf a=(0.325185,-0.945504,-0.016621)$. The axis direction comes from EBSD. The spacing is 50 nm. See [grain means and donors](ebsd/grains.csv). The grain's full measured section extends outside this crop.
2. **Supply a constitutive assumption.** Set $D_0=4\times 10^{-15}$ m²/s and a fast-to-slow ratio of 8. Rotate the transversely isotropic tensor into the specimen frame. For this grain,

$$
\mathbf D_g/D_0=\mathbf I-(1-1/8)\mathbf a\mathbf a^\mathsf T
\approx \begin{pmatrix}
0.90747 & 0.26903 & 0.00473\\
0.26903 & 0.21777 & -0.01375\\
0.00473 & -0.01375 & 0.99976
\end{pmatrix}.
$$

   The positive xy entry means that even a pure x gradient contributes to y flux. Reversing the pole leaves this tensor unchanged. The [crystal reconstruction](ebsd/texture.py) recovers the poles and checks their symmetry. The eigenvalues are assumptions.

3. **Solve the measured section.** Assign the other grain tensors in the same frame. Assume a 0.10 µm extrusion of this 0.80 × 0.80 µm section in the baseline. Impose finite contact resistance, the history A current density per active volume and a reactive +x face. Use $\mathbf J=-C\mathbf D_g\nabla X$ and conservation to update Li fraction. Reconcile the local fluxes and surface states with one shared potential through Butler–Volmer kinetics. The [solver](ebsd/pulse.py) and [controls](ebsd/controls.json) preserve the measured orientation information while changing the numerical representation. The patch model lacks the lateral grain-boundary sheets of the slotted-particle model.
4. **Read out the prediction.** The 240 s extraction is +2.39886 fA. Full rotation gives transverse y flux RMS 0.03754 µmol m⁻² s⁻¹ and a potential rise of 3,168.22 µV. Keeping only diagonal entries gives 0.00645 and 3,077.02. Snapping poles to the nearest Cartesian axis gives 0.01512 and 3,068.68. The full-minus-nearest difference is +99.55 µV and remains +99.43 µV on refinement. This is one patch response, without a paired voltage measurement. The 4 V offset carries no measured equilibrium calibration. See [the numerical table](ebsd/summary.csv).
5. **Move the active area.** With the measured assignment, compare the upper and lower equal halves of the same +x face. History A produces an upper-minus-lower effect of −886.48 ± 24.69 µV in the original window and +161.63 ± 44.80 µV in the balanced window. Each allowance combines discretization, time-step and algebra checks. The isotropic finite-contact versions produce +6.53 ± 9.54 and +6.89 ± 10.52 µV, respectively. The homogeneous mirror contrast vanishes to roundoff. Access can matter through changing the surrounding conduction paths even when the same grain owns both wet halves. These are [computational controls](ebsd/half_effects.csv).

Section depth and 3D contacts have not been measured here. The largest field change relative to the fine-grid vector RMS at 240 s was 3.84% in the extension, with a weak z component differing by as much as 38.61%. Neither the pointwise field nor the extruded geometry has independent validation. The [slot test](RESULTS.md) and the [half-face test](ebsd/EBSD.md) isolate different interventions. Their absolute voltages must not be pooled.

## What was recovered and what can transfer

| Archive | Recovered evidence | Permitted use in this model |
|---|---|---|
| 22N and earlier path records | 1,681 sampled Li paths, 867 parents, 9,261 image energies, membership receipts | Verify structure and ranges. No qualified directional barrier within this sampled table. |
| 23F | Native Site 5 masks, segmentation context and provenance | Check indexing and specimen identity. Historical windows share a specimen. |
| 23S and 23T | Native rotations, labeled field, grain database and sample identity | Measured orientations and 2D statistics. Inferred 3D shapes remain scenarios. |
| 23V | Calculation manifest, phase and migration records, scale-transfer report | Validate a specific ordered Li₀.₇₅CoO₂ path, forward barrier 0.66338 eV. Separate near-stoichiometric LCO tracer tensor at 673.15 K. |
| 24F | Archived section, tensor implementation and five normalized steady fields | Reproduce signed numerical fields using measured orientations. Extend with a separately specified transient boundary law. |
| 24P | Slotted geometry, chemistry assumptions, current histories and controls | Matched computational baseline. The assumptions do not identify actual NMC811 surface rates. |

**What is still missing.** NMC811 is the engineering target. The nominal NCM-831205 Kuhn electrode is related in chemistry but distinct from Site 5. Phase- and Li-state-specific vacancy populations, competing hops, forward and reverse rates, attempt frequencies, connectivity and collective correlations are needed first. An Onsager mobility and a consistent thermodynamic derivative then permit chemical diffusivity. Measure directional transport and interface kinetics independently at matching state and temperature. The NMC811 local jump estimate cannot fill the missing c-axis term. Li₂MnSiO₄ stays exploratory. Its 0.126 eV sampled range belongs to a different polymorph from the two Pmn2₁ paths. No barrier was transferred between compositions, no electronic-structure calculation was launched, and no voltage was fit to these windows.
