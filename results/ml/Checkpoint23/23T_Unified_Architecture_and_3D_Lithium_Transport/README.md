# Checkpoint 23T · Where lithium flows in a cathode particle

**Total flow can appear stable while local flux is still changing.** On 12 geometries, refining the grid from 24³ to 48³ changed conductance by a median **2.97%** and the vector flux field by **14.60%**. Ten geometries passed the 5% conductance target. None passed the 10% vector target. This limits the use of individual hotspots for design.

[Executive report](reports/Executive_Report.md) · [All figures as a PDF](figures/Contact_Sheets.pdf) · [Uptake and release animation](figures/Animations/Surface_Pulse.gif) · [Executed notebook](notebooks/Checkpoint23T_Review.ipynb) · [Numerical checks](REPRODUCE.md)

[![NMC811 simulated grain structure, crystal orientation, diffusivity, concentration, flux and instantaneous streamlines](figures/3D_Microstructures/Fig96_From_Grains_to_Flux.png)](figures/3D_Microstructures/Fig96_From_Grains_to_Flux.pdf)

*The crystal orientations come from one NMC811 EBSD section. The 3D grain arrangement is stochastic. All transport fields are normalized simulations. The streamlines trace the steady bulk field.*

## Three results worth reviewing

1. **Connectivity matters at fixed texture.** The [equal-volume comparison](data/Isotexture.csv) gave 12.5 times greater conductance with a connected fast band than with a transverse slow layer.
2. **The boundary condition changes what a slit does.** Steady conductance fell by an average of 31.0% across [six matched pairs](data/Matched_Contrasts.csv). In [one surface-exchange simulation](data/Transient_Balance.csv), the slit exposed additional area and raised mean concentration at reversal from 0.492 to 0.588.
3. **Model accuracy depends on the numerical baseline.** On five unseen parents, a residual transformer improved only slightly on its 12-iteration input. With conservative projection, the longer numerical solve was more accurate. Projection enforces balance but changes the relation between predicted potential and flow.

| Method | Mean vector error | Cases passing all discrete checks |
|---|---:|---:|
| Direct transformer | 72.3% | 0/24 |
| 12 solver iterations | 22.8% | 0/24 |
| Residual transformer | 22.6% | 0/24 |
| Projected residual transformer | 13.4% | 12/24 |
| Projected 24-iteration solver | 5.4% | 21/24 |

[Per-case results](data/Model_Comparison_Table.csv) · [Parent-weighted means](data/Model_Group_Means.csv) · [Paired intervals](data/Paired_Group_Bootstrap.csv) · [Transient predictions](data/Time_Comparison.csv)

## What the checks establish

All [44 controlled tests](data/Verification.csv) passed. Of 222 primary steady cases, [208 passed the cell and conservation tests](data/Field_Qualification_Table.csv). Only [52 also respected the bounds at every auxiliary face](data/Trace_Admissibility.csv). Exact port recovery reproduced all [14 full-grid comparisons](data/Port_Recovery.csv), but took longer on these grids. These checks concern the numerical solution on a chosen grid. The [refinement tests](data/Focused_Refinement.csv) address a different question, whether that solution is stable as the geometry is resolved more finely.

The study covers 36 synthetic parents, six reconstructions informed by one EBSD specimen and two related NMC532 tomography crops. The CT masks measure phase occupancy. No independent 3D lithium flux measurements were available. The [material registry](data/Material_Registry.csv) separates the evidence for NMC811, LiCoO₂, LiFePO₄, LiMn₂O₄ and LNMO. The models are research tools for conditional comparisons.

## Suggested Checkpoint 23U

**Start with the 12 refinement cases.** Refine the mesh on a fixed shape, then rebuild the geometry separately. Use a mesh that follows grain boundaries as an independent comparison. Track overshoots, mass balance, contact area, vector error and hotspot overlap together. Give priority to the narrow necks. Repeat the matched slit test under both drives on the same parents.

Then test the transformer as an initial guess for the conservative solver. Compare elapsed time to the same residual and accuracy thresholds, including projection and input preparation. Seek independent registered grain volumes and state-matched transport measurements before making material-specific design claims.

## Figures and reports

| Figures | Topic |
|---|---|
| [96](figures/3D_Microstructures/Fig96_From_Grains_to_Flux.pdf) · [105](figures/Flux_Fields/Fig105_Vector_Transport.pdf) | Crystal frames, vector glyphs and streamlines |
| [97](figures/Flux_Fields/Fig97_Matched_Radial.pdf) · [98](figures/Transport_Bottlenecks/Fig98_Interface_and_Neck.pdf) · [99](figures/Concentration_Fields/Fig99_Transport_and_Surface_Access.pdf) | Radial alignment, constriction and cracks |
| [100](figures/Model_Comparisons/Fig100_Field_Predictions.pdf) · [101](figures/Model_Comparisons/Fig101_Spatial_Verification.pdf) · [104](figures/Model_Comparisons/Fig104_Uncertainty.pdf) | Field errors, numerical verification and uncertainty |
| [102](figures/3D_Microstructures/Fig102_Material_Evidence.pdf) · [103](figures/3D_Microstructures/Fig103_Tomography.pdf) | Evidence across cathodes and measured phase geometry |

[Figure captions](figures/Figure_Captions.md) · [Transport equations](reports/Three_Dimensional_Transport_Report.md) · [Transformer assessment](reports/Transformer_Design_and_Assessment.md) · [Experimental inputs](reports/Experimental_Data_Assessment.md) · [Limitations](reports/Physical_Limitations.md) · [Architecture](reports/Architecture_Audit.md)

This branch is a review edition. It includes numerical tables, rendered outputs and a small [results checker](check_results.py). Raw datasets, simulation arrays, fitted weights and the 237 MB reproduction bundle remain in the research archive.
