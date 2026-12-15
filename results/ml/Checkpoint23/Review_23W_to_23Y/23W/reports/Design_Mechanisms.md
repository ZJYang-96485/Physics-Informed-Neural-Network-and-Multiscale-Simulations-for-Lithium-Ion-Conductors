# Which design features survive a change in geometry or orientation?

**Engineering interpretation.** With favorable alignment, fewer contacts normal to the current help the cap experiment as normal resistance increases. Uptake uses many exposed surfaces. A short path connecting the two caps need not distribute lithium evenly from all of them. V9548 is a compromise on the nominal masks. The experimental orientation draws break that ranking.

## Compare equal conditions before interpreting mechanisms

All numbers are simulations. The nominal case uses $L=4$ µm, $r=8$, $\beta=0.06$, $\tau=0.003$ and $\mathrm{Bi}=1$. Active capacity and closed pore volume below are fractions of $L^3$. Each mask has accessible external area $5.625 L^2$ and zero inaccessible solid. The two nine-grain designs match in axial diffusivity but differ in pore location, size distribution, contact arrangement and transverse texture.

| Mask | Grains | Capacity | Mean diameter (µm) | Diameter CV | $A_x/L^2$ | Closed pore | Mean $D_{xx}/D_0$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| V9430 | 9 | 0.79102 | 2.188 | 0.093 | 0.469 | 0.00586 | 1.000 |
| V9548 | 9 | 0.79492 | 2.157 | 0.162 | 1.141 | 0.00195 | 1.000 |
| U12 | 19 | 0.79688 | 1.650 | 0.222 | 1.969 | 0 | 0.981 |

| Mask | Cap $G^*$, 64³ | Peak $\sigma_c$ | $\sigma_c$ at 80% | $t^*_{80}$ | $I(0.10)$ | $I(t^*_{80})$ |
|---|---:|---:|---:|---:|---:|---:|
| V9430 | 0.607462 | 0.118608 | 0.050324 | 0.304892 | 0.337797 | 0.632812 |
| V9548 | 0.592858 | 0.111950 | 0.043395 | 0.304217 | 0.337720 | 0.635938 |
| U12 | 0.559779 | 0.110133 | 0.041326 | 0.302944 | 0.338881 | 0.637500 |
| U34 | — | 0.121444 | 0.051834 | 0.312062 | 0.335487 | 0.637500 |
| U32 | — | 0.111335 | 0.042270 | 0.301741 | 0.339409 | 0.635938 |

The bath sequence ends at 32³ and $\Delta t^*=0.00125$. Cap fields in Figure 1 use the same spatial resolution as those bath views. The table uses the further 64³ confirmation for the three primary cap results. The standing controls were tested to 32³ for G. U32 gives the smallest observed filling time, but its advantage of 0.001203 over U12 is below the 0.003737 movement. U34 fills later than U12 by 0.009118 against 0.003864 movement. The U34–U12 resistance bracket from 23V applies only to those masks. [Input descriptors](../data/Design_Inputs.csv) · [Inventory and per-step diagnostics](../data/Loading_Outcomes.csv) · [Paired decompositions](../data/Design_Pairs.csv).

At nominal conditions the V9430 lead in G over V9548 rises by just 0.000044 on 32→64. Its final gap 0.014604 clears a summed movement of 0.009819. The V9548 lead over U12 rises by 0.000050 and clears 0.033079 versus 0.009725. V9430 minus V9548 peak spread changes by −0.000063 in space and roughly −0.000002 in time. The conservative sum of individual movements is 0.002514, less than the final gap of 0.006658. V9548 minus U12 peak spread is unresolved at 0.001818 against 0.002620. At matched 80% filling, U12 is more uniform by 0.002069 against 0.000213. Distinguish the peak anywhere in the pulse from the statistic at a specified filling. Lower spread need not imply higher capacity or earlier filling.

## Separate resistance, anisotropy, exchange and sheet conduction

On the original masks, the V9430 minus V9548 cap difference grows from −0.001542 to +0.036966 across 15 sampled β values from 0 to 0.18 at 64³. V9430 first clears at 0.04 on this grid. The physical crossover remains unknown. V9548 beats U12 on all 15 of these tests. Holding β at 0.06 and switching τ from 0 to 0.012 increases the V9430 lead over V9548 from 0.012542 to 0.021801. Both clear the cap test. The respective lower-grid spread gaps 0.006793 and 0.006461 both fall within movement. Changing bath exchange alone leaves the cap problem invariant.

| Single factor changed | Peak spread of V9430 minus V9548 | Movement | Uniformity decision |
|---|---:|---:|---|
| $r=1.5$ | 0.001422 | 0.001689 | Tie |
| $r=4$ | 0.003581 | 0.002032 | V9548 |
| $r=8$ (nominal) | 0.006658 | 0.002514 | V9548 |
| $r=16$ | 0.009838 | 0.003419 | V9548 |
| $\mathrm{Bi}=0.5$ | 0.007375 | 0.001146 | V9548 |
| $\mathrm{Bi}=2$ | 0.005747 | 0.004767 | V9548 |
| $\beta=0$ | 0.006133 | 0.002466 | V9548 |
| $\beta=0.02$ | 0.006257 | 0.002517 | V9548 |
| $\beta=0.18$ | 0.008116 | 0.002430 | V9548 |

These are nine finer bath comparisons on the same three masks. The lower-grid difference falls slightly from $r=1$ to 1.5, so the apparent trend at larger ratios is not a global monotonicity law. A second set of combined variations used four reserved assignments at each ratio with sheet conduction off or quadrupled, or exchange halved or doubled. Of 16 triples per ratio, all 16 at 1.5 and five at 8 met the joint eligibility checks. None cleared both advantages. [Cap tests](../data/G_Spatial_Confirmation.csv) · [Pulse tests](../data/HighRes.csv) · [Combined changes](../data/Interaction.csv).

## Does projected area explain flow?

The [frozen match criteria](Plan_Review_and_Lock.md) require exact solid support, at most 5% mean-size difference, 0.08 CV difference and 0.025 axial-coefficient difference, with at least $0.12 L^2$ added projected area. Testing several interventions separates some sources of variation.

- **Local exchanges.** Six label exchanges per original mask preserved grain volumes, support, pores and frames. Across 18 cases, 1.17–2.15% of raster sites changed. Projected area rose by 0.125–0.156 $L^2$ and total interface area by 0.078–0.234 $L^2$. All 18 met the match criteria. No G change cleared 16→32. Independent scalar calculations on all exchanges gave mean G decreases of 0.003527 at β of 0.06 and 0.006302 at 0.18. All 18 decreases at both settings exceeded 96→128 movements. That is a smaller mesh ratio than doubling. Total area, local shape and connection paths changed together. The result supports a resistance mechanism without isolating a causal coefficient per unit area.
- **Interface reconstruction.** Moving centroids and solving a capacity-constrained reassignment preserved solid support, orientation per label and every grain count. Only six of 18 reconstructions also passed the projected-area intervention target. All were retained for geometry sensitivity. V9548 beat U12 in G in six of six reconstructions at each of 0.06 and 0.18. None of those triples cleared both advantages. The uniformity sign at 0.06 was favorable in three of six. This is an alternative segmentation on the same support, with no new experimental parents.
- **New families.** Each of 12 distinct supports has axial and radial nine-grain siblings and a separate 19-grain control. The original design IDs in these rows denote roles. All 12 sibling pairs met the match criteria. Maximum size and CV differences were 1.17% and 0.0555, respectively. Axial coefficients matched to rounding. Full volume-mean tensor differences reached 0.0947 in Frobenius norm. Projected area rose by 0.188–0.859 $L^2$. With nominal parameters the mean axial-minus-radial G difference was 0.01698 with a descriptive 95% family bootstrap interval of 0.01199–0.02162. The corresponding peak-spread difference was 0.00437 (0.00313–0.00565). The 4,000 bootstrap draws describe the mean across accepted simulation families. They omit numerical bias. Only three G leads and zero peak gaps cleared individual 16→32 cap and 16→24 bath tests. No triple cleared the joint decision.
- **Resistance response.** The axial flow margin rose across β of 0.01, 0.06 and 0.18 in all 12 aligned families. On the original masks with reassigned measured frames it rose in 12/12 at 1.5× and 7/12 at 8×. None of the endpoint sign changes in this comparison cleared both numerical tests.

[Geometry construction](../scripts/matchedw.py) · [Match residuals](../data/Matching.csv) · [All area margins](../data/Area_Margins.csv) · [Family effects](../data/Effects.csv) · [Paired trends](../data/Beta_Trend.csv).

## Why orientation changes the ranking

A permutation on each frozen nominal mask preserves its set of grain frames. The volume-weighted texture can still move when the grains have different volumes. Five of eight permutations clear the joint test. In a separate perturbation, rotating each grain by 3° or 12° about eight independently sampled axes per grain leaves both signs favorable in all 16 triples, but every triple fails at least one required check. None supports a joint claim.

The 12 high-contrast triples draw 444 distinct grain orientations for the three fixed masks. The 64³ V9548−U12 flow margin spans −0.1372 to +0.1276 with six resolved results in each direction. At the same time the V9430−V9548 margin spans −0.1301 to +0.1145 with nine resolved V9430 wins and three losses. These comparisons allow texture and orientation placement to vary together.

For a retrospective check, compute the volume-weighted axial component
$$
\langle D_{xx}/D_0\rangle=\frac{\sum_g V_g[1-(1-1/r)(R_g)_{x3}^2]}{\sum_g V_g}.
$$
The material's third crystal axis is slow in this model. For each comparison its axial-coefficient difference agrees in sign with the G difference for 11 of 12 draws. Spearman correlations are 0.944 for V9548−U12 and 0.825 for V9430−V9548. Omitting each draw in turn gives ranges 0.927–0.955 and 0.773–0.927. These are descriptive diagnostics for one section. They provide no evidence for an experimental prediction interval.

The separate matched-family test uses 336 other grain IDs. The nine-grain siblings share the same frames within a family, with different assignments of voxel volume to each grain. One of these 12 pairs exceeds the axial matching tolerance after the substitution (0.0569 versus 0.025). We retain it for texture sensitivity. The G differences now agree with the axial-coefficient sign in only six of 12, with just three resolved G comparisons at 32³. The narrower range, different masks and coarser test preclude a causal comparison of the correlations. An orientation average helps explain the large reversals, but loses information about connected paths through the particle.

**Decision.** Test the actual registered orientation field, connected surfaces and contact resistances of each shortlisted particle. The orientation draws are assignments from one section to synthetic masks. Grains, simulations and new segmentations are not independent experimental replicates. Withhold uniformity decisions on rejected pulses regardless of their final sign.

[Texture diagnostics](../data/Texture_Association.csv) · [Leave-one-draw ranges](../data/Texture_Association_Summary.csv) · [Computation](../scripts/mechanismw.py) · [Membership and eligibility](../data/Tradeoff.csv) · [Numerical checks](Numerical_Review.md).

## Finer check across all 12 new families

After seeing nine axial-versus-radial ties in each 32³ comparison, we [froze a second numerical audit](../logs/Family64_Lock.json) of every family member at β of 0.06. It includes the two nine-grain siblings and the 19-grain control under both original alignment and reassigned measured frames. All 72 steady fields passed the full 32→64 test, with exact parent-digest checks and overlapping G values matched to within $10^{-9}$. No original resolved sign changed.

| Higher-G candidate versus comparator | Grain frames | Wins | Losses | Ties | Mean gap [95% family bootstrap interval] |
|---|---|---:|---:|---:|---|
| Axial versus radial | Aligned | 10 | 0 | 2 | 0.01692 [0.01215, 0.02152] |
| Axial versus radial | Measured | 7 | 1 | 4 | 0.01403 [0.00406, 0.02483] |
| Radial versus 19-grain control | Aligned | 10 | 0 | 2 | 0.03597 [0.02086, 0.05169] |
| Radial versus 19-grain control | Measured | 9 | 3 | 0 | 0.04129 [−0.00367, 0.08313] |

For measured frames the average radial advantage coexists with three individual reversals against the control and a descriptive interval spanning zero. The axial-minus-radial G sign still agrees with the volume-weighted axial-coefficient sign in just 6/12 at 64³. The simulations share parents across orientation tests. A finer calculation strengthens the conditional geometric result while leaving individual exceptions. It gives no additional evidence about transient filling.

[All 72 checks](../data/Family64.csv) · [Paired movements](../data/Family64_Pairs.csv) · [Summary](../data/Family64_Summary.csv) · [Code](../scripts/family64w.py).

