# Checkpoint 22K — Multi-material cathode study

**Recommendation: retain a five-system comparative portfolio, while withholding claims of a validated cross-chemistry transport predictor.** Keep LMSO as the structural pilot; add LiFePO₄, LiCoO₂, olivine NaFePO₄ and Na₃V₂(PO₄)₃. The portfolio provides silicate, olivine, layered-oxide and NASICON contrasts, including a controlled Li/Na olivine question. NVP is explicitly a literature/MP data-acquisition member.

| formula     | mobile_ion   |   literature_DFT_paths |   LiTraj_DFT_paths |   current_frozen_TaskA_paths | portfolio_role                   |
|:------------|:-------------|-----------------------:|-------------------:|-----------------------------:|:---------------------------------|
| Li2MnSiO4   | Li           |                      6 |                  4 |                            0 | existing pilot                   |
| LiFePO4     | Li           |                      2 |                  0 |                            0 | comparative member               |
| LiCoO2      | Li           |                      2 |                  0 |                            0 | comparative member               |
| NaFePO4     | Na           |                      1 |                  0 |                            1 | comparative member               |
| Na3V2(PO4)3 | Na           |                      0 |                  0 |                            0 | literature/MP acquisition member |

The counts above describe separate source products, not comparable activation-barrier distributions or a pooled training dataset. LMSO’s four LiTraj paths span three polymorphs; only two belong to the Pmn2₁ pilot.

The raw archive recount verifies 1,681 LiTraj DFT profiles and their unchanged energy-range labels, 12,807 BVEL parent frames, 122,421 optimized BVSE path values, and 1,681 separate original paired preconditioners. The literature source contains 284 Li/Na rows; the additional external source has 154 quarantined Li/Na rows. Their combined provenance inventory has 2,119 DFT records, with different target/protocol/evidence contracts. They are not 2,119 independent qualified cathode examples.

**Material data issue:** all three Na₄MnAl(PO₄)₃ leads have P:O = 0.375 rather than nominal 0.25, with periodic P–P separations near 0.014 Å. This demonstrates a problem in the stored structural representation; it does not invalidate the published compound or prove its original barrier wrong. All three rows remain in the frozen 61-path cohort, so source adjudication must precede a stronger interpretation of its benchmark. No historical row, label or result is changed.

**Validation support remains limited.** The current 61-path cohort has 23 coordinate framework blocks and 12 papers but only four strict framework/paper components; the largest contains 47 paths. Purged Li→Na testing would retain six Li training paths in one component. The 1,681-row B corpus is Li-only and cannot validate Na transfer. LFP/LCO raw endpoints and scalar labels require admission/protocol checks; finite descriptors are not validation.

The investigation adds 33 primary literature references plus one clearly labeled secondary provenance reference, phase-resolved material investigations, a transparent ten-criterion scorecard and cross-material input audits. Published transport observations remain typed evidence, not new training labels. No exact atomic–particle–electrode transport tuple is established. The previous NMC532 RVE **NO-GO** remains unchanged.

Read the [executed review notebook](Checkpoint22K_Review.ipynb), [dataset audit](Dataset_and_Provenance_Audit.md), [model readiness](Model_Generalization_Readiness.md), [microstructure assessment](Microstructure_Integration_Assessment.md) and [roadmap](Future_Research_Roadmap.md). Each selected material has a report in [materials/](materials/). All scripts, tables, captions, hashes and test results are reviewable.

**Scientific answer:** a common computational description can organize structures, elementary paths, carrier/electronic states and oriented particle transport. The present data do not yet demonstrate accurate prediction of effective cathode transport across these chemistries. Stop for review; no fitting, physical calculations, new dataset downloads, installation, commit or push occurred.
