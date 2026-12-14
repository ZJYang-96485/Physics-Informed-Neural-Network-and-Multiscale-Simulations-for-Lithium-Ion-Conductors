# Checkpoint 23T | Three-dimensional lithium transport
14 December 2026 · Scientific review

**Use the conservative solver for controlled 3D field experiments. Keep local design predictions and the transformer out of deployment.** The strongest result is that small changes in total flow can conceal substantial changes in the location and direction of lithium current.

[Figure overview](../figures/Contact_Sheets.pdf) · [Flagship](../figures/3D_Microstructures/Fig96_From_Grains_to_Flux.pdf) · [Surface pulse](../figures/Animations/Surface_Pulse.gif) · [Executed notebook](../notebooks/Checkpoint23T_Review.ipynb)

## What changed

The new fields package adds registered volumes, full rotated tensor diffusion, normal interface resistance, planar boundary transport, conservative surface exchange, time-dependent storage and spatial field recovery. The common NPZ schema retains c, scaled μ, the three components and magnitude of J, integrated face flows, geometry, solver residuals and provenance. The flagship traces 97 instantaneous streamlines through a 3D particle conditioned on one NMC811 section. Its internal geometry is inferred.

- **222 primary steady cases** cover 36 synthetic parents, six EBSD-conditioned draws and two related measured NMC532 phase masks. **208** passed the cell and conservation checks. Eleven violated cell bounds and three lacked a spanning path. In the admitted set 156 had at least one auxiliary face overshoot. Only **52** also passed strict face bounds. Seven additional 36³ illustrations passed the cell checks. None of these counts is an experimental sample size.
- **Spatial accuracy remains unresolved.** All 44 controlled checks passed. On a manufactured anisotropic solution the finest vector error was 0.48%. On 12 complex parents rerasterized from 24³ to 48³, median changes were 2.97% for conductance and 14.60% for vector flux. Ten met the 5% conductance threshold and zero met 10% for the field. Conclusions about individual hotspots require refinement.
- **Topology changes the physical interpretation.** At fixed weighted texture, arranging the fast grains in a connected band increased normalized conductance by a factor of 12.5 over a transverse barrier. A slit reduced steady conductance by 31% on average across six pairs. In one reservoir experiment it increased reversal mean concentration from 0.492 to 0.588 by exposing more area. Real cracks also affect mechanics, electrolyte and interphase chemistry.
- **Exact lifting preserved flux.** All 14 held cases recovered the complete discrete solution, with maximum vector error below 1.8 × 10⁻¹¹. Median online time was 11.7 ms compared with 6.6 ms for a full solve. Pooling by grain pair produced 85% median vector error. The exact reduction currently helps interpretation, without a speed advantage.
- **The physical baseline remains stronger.** Across five new in-family parents, the direct transformer had 72.3% mean vector error, the solver-assisted transformer 22.6%, and its 12-iteration input 22.8%. With conservative projection the assisted error was 13.4%. A projected 24-iteration numerical baseline reached 5.4% and passed the joint gates on 21 of 24 cases. Projection changes constitutive consistency. Seed spread underestimated error.
- **Time prediction remains experimental.** A one-step residual model reached 6.1% vector error from the exact preceding state, with 1.36% mean mass imbalance. Ten numerical iterations gave 1.74% vector error. Keep the fully solved implicit reference for uptake and release. No autonomous long-time forecast is qualified.

## Scope and decision

Retain NMC811, LiCoO₂, LiFePO₄, LiMn₂O₄ and LNMO. The figures compare mechanisms and separate evidence levels. No common calibrated set of chemical diffusivities or grain-boundary data exists here. The NMC532 masks are measured three-dimensional phase occupancy. No measured 3D crystal-resolved lithium field was available. Li₂MnSiO₄ remains an exploratory polymorph benchmark. EBSD is optional.

**Next decision** — Test bound-preserving, geometry-conforming fields and connected sheet transport against independent meshes before expanding the attention model. Acquire registered orientations and interface data on independent specimens with matched state, tracer and chemical measurements. Keep absolute kinetic claims, electrochemical charging, moving phase boundaries and experimental validation at NO-GO.

## Execution and review

The primary production stage took 13.34 s. The focused refinement stage took 61.42 s. Seven model fits ran on the RTX 5080 Laptop GPU across two recorded training stages totaling 61.87 s of wall time. The main CUDA run logged 394,750,976 peak allocated bytes. The measured scientific processes used about 169 CPU-seconds across the recorded passes. These exclude exploratory retries and packaging. [Campaign clock](../logs/Campaign_Expenditure.json) records elapsed review and execution time to packaging. [Release verification](../bundle/Release_Verification.json) records the local archive and replay costs.

All 7,246 historically protected hashes and both Friday PDFs were verified. An additional inventory covers 5,294 historical paths with overlap. Historical workflows, data, trained models and bundles remain in place. The original campaign ended with a local release. This branch contains the subsequent review selection.

[Architecture](Architecture_Audit.md) · [Field equations and qualification](Three_Dimensional_Transport_Report.md) · [Transformer and uncertainty](Transformer_Design_and_Assessment.md) · [Experimental inputs](Experimental_Data_Assessment.md) · [Physical limitations](Physical_Limitations.md) · [Reproduction](../REPRODUCE.md)
