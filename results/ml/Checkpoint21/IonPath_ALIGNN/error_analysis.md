# Neural error assessment

| task | model_id | n_paths | n_groups | mae_eV | group_balanced_mae_eV | rmse_eV | r 2 |
|---|---|---|---|---|---|---|---|
| A | Frozen_Linear | 61 | 10 | 0.3146 | 0.2842 | 0.4195 | -0.1224 |
| A | Frozen_Ridge | 61 | 10 | 0.3097 | 0.2805 | 0.4141 | -0.0938 |
| A | Gated_Physics | 61 | 10 | 0.2894 | 0.2628 | 0.4420 | -0.2460 |
| A | Global_Ridge | 61 | 10 | 0.3299 | 0.2733 | 0.5058 | -0.6321 |
| A | Local_Ridge | 61 | 10 | 0.3113 | 0.2894 | 0.4080 | -0.0620 |
| A | MLP | 61 | 10 | 0.3415 | 0.3186 | 0.4881 | -0.5197 |
| A | Positive_MLP | 61 | 10 | 0.3064 | 0.2683 | 0.4089 | -0.0666 |
| A | Regularized_MLP | 61 | 10 | 0.3245 | 0.3013 | 0.4633 | -0.3692 |
| B | Frozen_Linear | 1681 | 826 | 0.5145 | 0.5015 | 0.7552 | 0.0857 |
| B | Frozen_Ridge | 1681 | 826 | 0.5142 | 0.5013 | 0.7548 | 0.0866 |
| B | Gated_Physics | 1681 | 826 | 0.3191 | 0.3049 | 0.5193 | 0.5676 |
| B | Global_Ridge | 1681 | 826 | 0.5132 | 0.4958 | 0.7538 | 0.0891 |
| B | Local_Ridge | 1681 | 826 | 0.5291 | 0.5167 | 0.7620 | 0.0691 |
| B | MLP | 1681 | 826 | 0.4976 | 0.4809 | 0.7500 | 0.0982 |
| B | Midpoint_Ridge | 1681 | 826 | 0.5105 | 0.4954 | 0.7528 | 0.0914 |
| B | Positive_MLP | 1681 | 826 | 0.4974 | 0.4766 | 0.7501 | 0.0980 |
| B | Random_Frozen_Ridge | 1681 | 826 | 0.5018 | 0.4829 | 0.7398 | 0.1226 |
| B | Regularized_MLP | 1681 | 826 | 0.4877 | 0.4742 | 0.7432 | 0.1144 |
| B | Virtual_Attention | 1681 | 826 | 0.3205 | 0.3095 | 0.5085 | 0.5854 |
| C | Frozen_Linear | 1681 | 826 | 0.3042 | 0.2996 | 0.4490 | 0.6768 |
| C | Frozen_Ridge | 1681 | 826 | 0.3047 | 0.3002 | 0.4491 | 0.6767 |
| C | Gated_Physics | 1681 | 826 | 0.2561 | 0.2480 | 0.4003 | 0.7431 |
| C | Global_Ridge | 1681 | 826 | 0.3061 | 0.2996 | 0.4511 | 0.6737 |
| C | Local_Ridge | 1681 | 826 | 0.3080 | 0.3018 | 0.4531 | 0.6708 |
| C | MLP | 1681 | 826 | 0.3084 | 0.3052 | 0.4595 | 0.6614 |
| C | Midpoint_Ridge | 1681 | 826 | 0.3039 | 0.2991 | 0.4500 | 0.6753 |
| C | Positive_MLP | 1681 | 826 | 0.2898 | 0.2889 | 0.4436 | 0.6846 |
| C | Random_Frozen_Ridge | 1681 | 826 | 0.3101 | 0.3020 | 0.4540 | 0.6695 |
| C | Regularized_MLP | 1681 | 826 | 0.2835 | 0.2824 | 0.4318 | 0.7010 |
| C | Virtual_Attention | 1681 | 826 | 0.2558 | 0.2574 | 0.3882 | 0.7584 |

There is no architecture winner imposed in advance. Cathode plain/regularized MLPs underperform the median historical baseline; gated fusion is close but does not establish cross-paper generalization. Inspect all source/framework/conservative protocols in the comparison file. Main B/C results are separate from the negative small parent-view transfer/fine-tuning pilots. Negative raw predictions are flagged rather than clipped; positivity is separately tested. Neural midpoint attention uses real neighbors and training-only node PCA; its finite node bank is a representation choice, not a chemical coordination number. No conductivity or synthesis outcome is predicted.

## Post-hoc graph-input control

| task | model_id | mae_eV | group_balanced_mae_eV | r 2 |
|---|---|---|---|---|
| B | Gated_Physics_graph_zeroed | 0.3292 | 0.3175 | 0.5524 |
| C | Gated_Physics_graph_zeroed | 0.2616 | 0.2563 | 0.7352 |

Zeroing all graph-PC inputs while retaining the same gated head and physical branch changes B MAE from 0.3191 to 0.3292 eV and C from 0.2561 to 0.2616 eV. These modest differences diagnose incremental representation value; the hypothesis was generated after main results and reuses outer tests. It is not an independent confirmation or a model-selection result. The frozen main artifacts remain unchanged.
