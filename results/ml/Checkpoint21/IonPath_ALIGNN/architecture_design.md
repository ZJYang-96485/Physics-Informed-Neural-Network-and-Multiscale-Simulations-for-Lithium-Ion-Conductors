# IonPath-ALIGNN 1 architecture and actual scope

The published bulk MPT encoder has 4 ALIGNN blocks,4 gated GCN blocks,256-dimensional atom/crystal representations and approximately 4.37 million parameters. Strict state loading and the original tensor SHA are preserved. The seven bulk property heads have unverified property ordering/scaling and are never interpreted as barriers.

Real crystal graph bonds encode distances; line-graph bonds encode angles. N1 is `z=[(gi+gf)/2,delta_g,(hi+hf)/2,delta_h]`. A preserves CP20B signed deltas; B/C use absolute deltas for endpoint-reversal invariance of the range target. This N1 view cannot distinguish every periodic winding sharing wrapped endpoints. N2 adds specified edge length and a separate learned virtual query over real node embeddings with distance RBFs; no dummy species enters the pretrained vocabulary. Fixed Gaussian midpoint pooling and trainable attention are separate comparisons.

Fold-local PCA retains 8 components for A and 32 for B/C, capped by training size. Ridge alpha 10, linear,16/32-hidden MLP, dropout 0.1/L 2 regularized MLP, Softplus nonnegative MLP, and gated physics fusion follow the frozen protocol. All MLP epoch selection is inner-group-only; all-data interfaces use the fixed regularized head, not an architecture chosen from outer tests. Physical representation and optional positivity do not make this a hard-constrained PINN.

## Ordered synthetic paths

| model_id | n_paths | mae_eV | group_balanced_mae_eV | r 2 |
|---|---|---|---|---|
| five_snapshot_GRU | 44 | 0.3043 | 0.2485 | -0.2662 |
| five_snapshot_flatten_Ridge | 44 | 0.3071 | 0.2617 | -0.3883 |
| matched_endpoint_Ridge | 44 | 0.3238 | 0.2685 | -0.2089 |

The 44-path five-snapshot GRU sensitivity uses CP20B collision/geometry-admitted synthetic interpolation. It is not a real NEB trajectory, has matched endpoint/flatten controls, and does not imply coverage of all 61 paths.

## BVSE supervised readout-transfer pilot

| model_id | n_paths | n_groups | mae_eV | group_balanced_mae_eV | r 2 |
|---|---|---|---|---|---|
| N_A_bulk_frozen_DFT | 56 | 24 | 0.6145 | 0.5883 | -0.0309 |
| N_B_bulk_frozen_BVSEreadout_DFT | 56 | 24 | 0.6143 | 0.5920 | -0.1599 |
| N_C_random_frozen_BVSEreadout_DFT | 56 | 24 | 0.5897 | 0.5352 | -0.1166 |
| N_D_bulk_frozen_BVSEreadout_correction | 56 | 24 | 0.5403 | 0.5812 | -0.3001 |

The expanded pilot uses 1024 verified BVSE 122 k inputs from 95 training coordinate groups,195 DFT train paths,58 validation paths and 56 test paths across 24 groups. No validation/test structure receives BVSE supervision. The preliminary 95-record/7-group pilot is preserved separately; expanding to the prespecified 1024 cap follows a coordinate-only supercell proof, with the same test reused as a paired coverage sensitivity rather than independent confirmation. Frozen bulk versus frozen random controls differ in initialization, not trainable backbone scope. Only the readout is pretrained here; full GNN BVSE pretraining was not executed. Negative R² and unstable/negative predictions do not support scaling to the full 122 k on this CPU system.

## Partial backbone feasibility

| model_id | n_paths | n_groups | mae_eV | group_balanced_mae_eV | r 2 |
|---|---|---|---|---|---|
| frozen_backbone_matched_head_steps | 56 | 24 | 0.7611 | 0.7617 | -1.0197 |
| last_ALIGNN_layer_24steps | 56 | 24 | 0.7453 | 0.7611 | -0.8120 |

The actual 24-step last-ALIGNN-layer pilot keeps all backbone batch-normalization running statistics fixed, inherits a matched 100-step head warmup, and uses lower backbone LR1e-5 versus head1e-3. It changes actual last-layer tensors while preserving the published weight file. This is a full-parent-edge pilot, not the endpoint benchmark. Its small pooled improvement and strongly negative R² are not evidence for production promotion. Full-backbone unfreezing and trained-from-scratch GNN comparisons are NO-GO pending representative data and accelerator resources.
