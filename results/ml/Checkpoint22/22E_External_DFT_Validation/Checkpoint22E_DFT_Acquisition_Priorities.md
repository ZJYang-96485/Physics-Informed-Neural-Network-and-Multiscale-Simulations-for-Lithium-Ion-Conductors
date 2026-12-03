# Checkpoint 22E — Reference calculation priorities

The first data-recovery action is to resolve the 93-path conditional Li shortlist: obtain record-linked endpoint/NEB convergence histories, DFT input provenance and original periodic edge choice; verify the possible parent relationships separately. This requests evidence for already archived calculations and does not launch new calculations or send messages.

The [25-group retrospective queue](retrospective_DFT_revalidation_queue.csv) combines existing CP21 revalidation information with CP22D held-out group errors and calibration diagnostics. It selects one path per coordinate group, orders by maximum existing-family group MAE and uses the original CP21 rank as a tie-break. Observed target errors belong only to this existing-label review queue. Large disagreement is a revalidation lead, not proof that a DFT label is wrong.

The [33-edge prospective queue](prospective_new_calculation_queue.csv) preserves the existing phase/orbit/clearance ordering. It uses no known outer-test error or target label. Missing target-free disagreement/uncertainty for genuinely new edges remains explicitly unavailable. Host-only clearance does not certify Li blocking, stable defects or a low barrier. Do not treat multiple new edges in one parent as new independent frameworks.

The existing stress diagnostics, group error tables, GP intervals and error-complementarity table were all consulted; their counts and reuse are recorded in diagnostic_reuse_summary.json. Calibration exchangeability is not established for FP-DeErr or for new candidate chemistries. Prefer genuinely new verified cathode parents and missing network orbits over extra similar paths in an already well-covered parent.

Li2MnSiO4/mp-559240 retains first position as a preparation candidate, not a predicted optimum. A new barrier reference should have its own versioned spin/SOC/defect protocol, compatible stable endpoints and directional labels. Preserve the old reference unchanged when revalidation differs; do not correct source labels using model residuals.
