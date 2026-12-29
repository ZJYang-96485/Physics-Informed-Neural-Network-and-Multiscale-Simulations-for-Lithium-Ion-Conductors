# Senior design | One poster, one scientific question

**Working title**  
**Which features of cathode microstructure matter for fast charging?**

**Question for the audience**  
Can a model of lithium transport inside the cathode tell us when a real cell will start taking less current?

**The result we can defend today**  
Wetting an internal surface changes how strongly grain orientation affects the simulated surface lithium concentration. A model can improve the overall curve while losing accuracy on this design effect. We have measured the charging behavior we want to explain. The link to a particular particle structure requires a matched experiment.

## The story to tell at the poster

**1 · Start with the engineering problem.** We want to charge from 10% to 80% SOC in 15 minutes. What keeps us from using the full commanded current for the whole interval? In four MJ1 cells, the 3C curve reached the voltage-limit proxy after about ten minutes. Current then declined. The early taper is an observable we can try to predict. The complete cell has several sources of polarization.

**2 · Move inside the cathode.** As lithium leaves the cathode, the concentration at a reacting surface can fall below the average inside the particle. This difference is the surface lag. It affects equilibrium voltage and reaction kinetics. Grain orientation changes the paths through the solid. Electrolyte access changes which surfaces can exchange lithium. Compare two orientations of exactly the same simulated solid, then change which internal walls are wet. How much does the orientation effect change?

**3 · Ask what a useful predictor must preserve.** If we are choosing a microstructure, the difference between two candidates is what matters. At a 16³ calibration resolution, ridge reduced mean error across simulated lag curves from 5.71% to 3.47%. Its error in the orientation effect at 900 s increased from 3.26 to 4.83 mol/m³. The 24³ calibration gave 2.99% and 2.30 mol/m³. This is why we test the design comparison itself.

**4 · Return to the cell.** Can the surface response explain a measurable difference in voltage, taper or charge after accounting for wetted area, loading, temperature, initial lithium and the other electrode? The existing grain networks and measured cells are separate populations. The decisive comparison needs a matched interface and a genuine held measurement. Until then, our result is a criterion for a useful predictor. It does not establish a fast-charging geometry.

## What goes on the wall

Use one visual sequence, left to right. Put the measured curves first, the microstructure mechanism at the center and the paired model comparison last. Keep the 15-minute objective in the opening line. Close with a sentence answering the question. No checkpoint chronology, compute statistics, model catalog or standing methods gallery. DFT, MD and phase-field outputs earn space only if a defensible parameter or measured change materially affects this sequence. The five-design ranking remains off the poster.

| Story role | Owner | Use now | Replace only when the evidence changes |
| --- | --- | --- | --- |
| The observable | Mac | Panels a–b of the supplied figure. Four measured MJ1 cells, three rates. | A matched forecast with the same measured axes, controls and uncertainty can replace the opening example. |
| The mechanism | Windows | Panel c. Simulated change in the texture effect when access changes, including unresolved cases. | One registered 3D comparison may replace or clarify c if the specific displayed quantities pass the local spatial, conservation and uncertainty tests. Use a common scale, cut plane, clock and physical scale bar. No unqualified vectors or decorative renderings. |
| The design decision | Windows with Mac review | Panels d–e. How the same models perform on a full curve and on an orientation difference. | A better validated comparison must preserve whole-network grouping and show the design effect as well as average fit. |
| The connection | Both after handoff | Use the closing sentence above. Leave this as text. | One joint panel may replace an existing panel if a predeclared, supported comparison changes our conclusion beyond uncertainty. A credible null result can be decisive. Never place an unmatched simulation on a measured curve. |

### Shared instructions to both agents for this and later assignments

**No figure quota. Default to keeping the current poster unchanged.** Carry this brief, the existing evidence figure, caption and a common claim register into future work. Spend most of the night on the research. A new task, completed run, successful replay or attractive plot does not by itself earn poster space.

1. At the beginning, identify which sentence of the story your work could change. If none, perform the technical work and retain tables and code. At the end write one short editorial decision in POSTER_DECISION.md. Choose KEEP, REPLACE, REMOVE or DEFER. Include the affected panel, one claim in plain language, evidence and denominator, critical limitation, and the sentence linking it to the next panel.
2. Promote a result only if the endpoint is complete, the comparison is fair, the uncertainty and exclusions are visible, the conclusion is important to the question, and a clean replay reproduces it. Specify whether it is a measurement, simulated mechanism or independent prediction. A failed numerical test belongs in the audit. A completed, well-controlled negative scientific result can belong on the poster.
3. Make a new poster graphic only for REPLACE, and only when it improves the whole story. Supply the old and proposed captions, the panel it displaces, a source table and a runnable plotting script. If a joint panel depends on the other device, mark it DEFER and return compact inputs. No parallel competing layouts. Neither machine edits the other's original.
4. For a real coupling claim require traceable material, physical drive and initial state, temperature, volume, chemistry, measured observable and an unchanged controller. Hold area, sphere and empirical controls to the same standard. A forecast with an unassigned particle cannot establish the causal effect of that texture. For spatial attribution require a crystallographically indexed specimen, independent wetting evidence and registered concentration imaging. Reserve experimental signoff for a joint review.
5. Keep technical diagnostics and excluded candidates out of the poster folder. Reuse existing visuals when sufficient. Store an evolving claim register with columns story_role, owner, version, claim, population, effect, uncertainty, source, replay, status, displaces and reason. Merge decisions only after both handoffs are available.

## Caption for the supplied evidence figure

**The charging measurement and the simulated mechanism.** **a,b** Terminal voltage and current for four LG MJ1 cells tested at each of three charge rates. Lines are means and bands span the four cells. The first 2 s export samples reaching 4.1995 V occurred at 584–602 s at 3C and 786–804 s at 2.5C. No 2C trace reached this threshold within 900 s. **c** In a separate numerical experiment, the difference in surface lag between grain-axis assignments F and R was evaluated at 900 s for six simulated networks, two load histories and two access conditions. A blocked slot and a wetted slot share the same solid geometry. Horizontal intervals show the archived numerical bounds. Open markers denote unresolved signs. Each line links one matched pair. **d,e** Six network means and the mean across networks for three calibration methods against the 64³ numerical reference. Panel d summarizes time-weighted normalized root mean square error in surface lag over 48 conditions per method, each checked at two placements. Panel e summarizes absolute errors of 24 texture contrasts per method, averaging placement-specific absolute errors first. The grid labels describe calibration resolution. The 3D simulations have no specimen assignment to the four cells.

**Provenance.** The measured series come from the [24E export](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/4b856e8d9058ccc9d4c4c560007df656586cfbae/results/ml/Checkpoint24) associated with [Dain Kim et al.](https://doi.org/10.17632/75dyz5mt6d.1). The two simulation tables are in the [24M-W review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/1755a13b3e46833e2b02b70e9df20db31e96c8a4/results/ml/Checkpoint24/Review_24M_W). The input ledger lists the exact files and hashes. To reproduce the existing figure when needed, restore the pinned data, then use `python -B poster.py --out proof_new` with pandas, NumPy and Matplotlib. The included PDF is an evidence figure for layout planning. It is not the final poster.

## Visual standard

Follow the [Nature guide to preparing figures](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/) and [panel sizing and export](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/). Use white space, plain sans serif type, aligned axes, concise lowercase panel letters, SI units, visible uncertainty and color plus a second visual cue. Use matched scales in spatial comparisons. Avoid rainbow maps, color-only encoding, excessive perspective, fake gradients, dual axes and decorative icons.

Keep a vector journal master with editable text at 89 or 183 mm width and ≤170 mm height, then scale or recompose for the actual approved poster size. Use at least 18–22 pt axis text as a starting point on the poster and check legibility at the intended viewing distance. Do not paste a journal-size panel unchanged onto a large board. Export PDF, editable SVG, source data and plotting code for approved replacements only.

**One-sentence answer for a visitor.** “Our simulations show that electrolyte access changes the effect of grain orientation, so we need to test whether the model predicts that difference before we use it to design a faster-charging cathode.”
