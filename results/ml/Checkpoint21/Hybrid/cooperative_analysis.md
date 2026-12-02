# Cooperative model analysis

| task | model_id | n_paths | n_groups | mae_eV | group_balanced_mae_eV | rmse_eV | r 2 |
|---|---|---|---|---|---|---|---|
| A | embedding | 61 | 10 | 0.3045 | 0.2784 | 0.4412 | -0.2415 |
| A | inner_selected_ensemble | 61 | 10 | 0.2865 | 0.2539 | 0.3968 | -0.0042 |
| A | neural_Ridge | 61 | 10 | 0.3097 | 0.2805 | 0.4141 | -0.0938 |
| A | physics | 61 | 10 | 0.2892 | 0.2485 | 0.4009 | -0.0253 |
| A | physics_embedding | 61 | 10 | 0.2974 | 0.2627 | 0.4139 | -0.0927 |
| B | embedding | 1681 | 826 | 0.4949 | 0.4830 | 0.7399 | 0.1223 |
| B | inner_selected_ensemble | 1681 | 826 | 0.2785 | 0.2735 | 0.4209 | 0.7160 |
| B | neural_Ridge | 1681 | 826 | 0.5142 | 0.5013 | 0.7548 | 0.0866 |
| B | physics | 1681 | 826 | 0.2785 | 0.2735 | 0.4209 | 0.7160 |
| B | physics_embedding | 1681 | 826 | 0.2798 | 0.2731 | 0.4250 | 0.7104 |
| C | embedding | 1681 | 826 | 0.4949 | 0.4830 | 0.7399 | 0.1223 |
| C | inner_selected_ensemble | 1681 | 826 | 0.2554 | 0.2544 | 0.3878 | 0.7588 |
| C | neural_Ridge | 1681 | 826 | 0.3047 | 0.3002 | 0.4491 | 0.6767 |
| C | physics | 1681 | 826 | 0.2785 | 0.2735 | 0.4209 | 0.7160 |
| C | physics_BVSE | 1681 | 826 | 0.2560 | 0.2535 | 0.3890 | 0.7574 |
| C | physics_embedding | 1681 | 826 | 0.2798 | 0.2731 | 0.4250 | 0.7104 |
| C | physics_embedding_BVSE | 1681 | 826 | 0.2537 | 0.2481 | 0.3885 | 0.7580 |

Each row uses identical outer records. Graph PCA is refitted inside every training partition. The ensemble neural member is frozen ALIGNN+Ridge(alpha 10), distinct from the standalone regularized MLP inference artifact. Alpha in{0,.25,.5,.75,1}is selected from inner 3 fold group OOF predictions only, with 0.005 eV tie preference for smaller neural weight. Zero neural weight remains a valid outcome. Descriptive outer rankings do not modify weights or family choices.

Signed/absolute error correlations and the fraction of records where each model is better are saved per population. Disagreement is an acquisition signal, not a calibrated uncertainty interval. XGB local feature findings motivated the prespecified local/midpoint hypotheses; no network was trained on uncrossfitted XGB residuals or outer errors.

Prospective missing-edge acquisition and retrospective DFT revalidation are separate CSVs. Existing-label BVSE/DFT discrepancies can prioritize recalculation but cannot be presented as prospective candidate performance. Phase-verified cathode parents receive first review priority, with missing symmetry-orbit coverage and feasible geometry used next. Low predicted barrier does not establish cathode voltage, stability, synthesizability or useful electrode performance.
