# Figure captions and use

All graphics show simulations or tests of numerical predictions. No colored voxel represents a measured lithium concentration. Stars denote dimensionless quantities. The 12 held-out draws and the original Site 5 assignments reuse one section. Numerical movement is separate from a confidence interval. The four figures are available as editable SVG, vector PDF and 420 DPI PNG. [Contact sheet](../figures/Contact_Sheet.pdf) · [Decision and figures](23W_Decision_and_Figures.pdf).

## 1 · Grain orientation, through-flow and filling in three particle designs

**Presentation caption.** The design carrying the most current also fills less uniformly under a different, bath-driven experiment.

**Report caption.** Identically oriented orthographic cutaways of V9430, V9548 and U12 in a 4 µm bounding cube. Each view removes the upper near half of the particle for visibility without changing the computational domain. Panel a colors the normal of the fast basal plane by its unsigned Cartesian axis, with shading for facet orientation, and reports x-normal grain-contact area. Panel b shows $|\mathbf J^*|$ for a unit cap drop and the 32³ conductance. Panel c shows normalized bath filling at the common time 0.10. Panel d shows the field when the particle reaches 80% of its own active capacity. The bath data use 32³ and step 0.00125. The color limits are shared within each load, and the two bath rows use one scale. The small difference between the interpolated field standard deviation and the interpolated time series is due to operation order.

**Takeaway and limit.** V9430 has fewer transverse contacts. U12 has the lowest nominal spread at 80%. The cutaway uses the 32³ field for both loads, while the final cap decision uses 64³. Different grain sizes, active amounts and pore locations preclude a causal interpretation of this image alone. [Figure](../figures/01_Particle_Cutaways.pdf) · [Displayed quantities](../data/Cutaway_Values.csv) · [Code](../scripts/plates.py) · Source arrays under fields/Nominal/nominal_*_cap.npz and nominal_*_bath6.npz.

## 2 · The preferred particle depends on resistance and grain orientation

**Presentation caption.** V9548 is a useful nominal compromise. Realistic orientation assignments reverse its conductance ranking against U12.

**Report caption.** Panel a varies β alone with $\tau=0.003$ and $r=8$. The two directed conductance margins use 32³→64³ comparisons. Panel b varies $r$ at $\beta=0.06$ and Bi = 1. A positive peak-spread gap favors V9548 over V9430. The x-axis is logarithmic. The points are from the 32³ bath at step 0.00125. Panel c zooms into the low-resistance region using an independent scalar finite-volume solution with 128³→160³ movement. Panel d compares two 64³ conductance differences for each of 12 disjoint grain assignments on the same three simulated masks at $r=8$. Movement ranges in b–d sum the two designs’ absolute mesh changes and include step changes for b. A filled marker means a qualified gap exceeded this sum. The polyline joins simulated conditions.

**Takeaway and limit.** Stronger normal resistance favors the axial-grain design at nominal texture. The zero of the low-β curve moves with refinement. In d, both signs occur on each axis. Each point is one computational triple, with no independence at the specimen level. [Figure](../figures/02_Design_Margins.pdf) · [G gaps](../data/G_Spatial_Confirmation.csv) · [Pulse gaps](../data/Design_Pairs.csv) · [Endpoints](../data/Endpoint_Margins.csv) · [Draws](../data/Reserved_Cap_Comparison.csv) · [Code](../scripts/marginfig.py).

## 3 · Concentration bounds fail at the edges of the driven caps

**Presentation caption.** A change in face stabilization restored the steady orientation tests, with remaining failures on oblique channels and transient loads.

**Report caption.** Panel a compares original and revised full-field admission. Bar labels are counts and the denominator follows the contrast in each cohort label. Panel b projects the first failing trace in each of the 78 original high-contrast failures onto the common cap outline. Symbol area represents occurrences. Panel c measures the nearest distances from those points to surface edges, corners and contact patches at 32³ in voxel widths. Panel d compares signed shifts in G relative to the original numerical output, including rejected values solely for failure diagnosis. Within-group horizontal spacing sorts observations for readability and the short line marks the median. Relative shifts are dimensionless percentages.

**Takeaway and limit.** The first failure lies half a voxel from an exterior edge in all 78 cases. The spectral correction retains the constant-gradient flux exactly but changes the response near sharp features. Passing this steady check does not guarantee a bounded bath step. [Figure](../figures/03_Orientation_Qualification.pdf) · [Results](../data/Orientation_Replay.csv) · [Points](../data/Trace_Positions.csv) · [Location audit](../data/Orientation_Replay_Locations.csv) · [Code](../scripts/audit_figs.py).

## 4 · A small prediction error can still leave the design unresolved

**Presentation caption.** Coarse screening recovered the most top designs. Numerical ties limited the value of narrower prediction intervals.

**Report caption.** Total CPU budgets sum a common ceiling within each of four independent candidate pools. Whole refinements cost slightly different amounts. Panel a compares four signed-gap predictors after GP-selected additions, using 48 untouched test pairs. Panel b counts calls on unresolved references among 96 selectable pairs after substituting verified outcomes where available. Panel c counts selected families containing at least one non-dominated sibling in G and projected contact area. Panel d decomposes last-budget decisions using the same GP predictor across policies. No confidently wrong signs occurred on qualified, resolved pairs. A resolved outcome on a selected pair is counted after verification. The equal-cost limit can admit fewer than the full four acquisitions in a pool.

**Takeaway and limit.** The coarse leader rule finds six of eleven observed Pareto families. GP and smallest-margin policies each find none. This objective rewards high G directly. Four pools at four resistance levels cannot establish superiority on another search objective or material. [Figure](../figures/04_Prospective_Decisions.pdf) · [Costs](../data/Equal_CPU.csv) · [Summary](../data/Policy_Summary.csv) · [Code](../scripts/audit_figs.py).
