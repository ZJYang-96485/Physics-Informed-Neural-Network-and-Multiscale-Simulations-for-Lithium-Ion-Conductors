# Checkpoint 22I — Conditional screening; physical execution remains no-go

| Question | Decision |
|---|---|
| Four exact pathway mappings resolved? | Yes; user-approved parent/supercell convention documented for 0→18. |
| Same ordered 127-atom single-vacancy inputs? | Yes; source-only unrelaxed endpoints and opposite Li/vacancy displacements verified. |
| Parent-held-out model lineage? | Yes for migration-target fitting; bulk-pretraining structural exposure not excluded. |
| Required features and frozen graph encoding? | Complete for all four; no imputation or replacement. |
| Numerical training-domain support? | All registered distances inside training-only q95 envelopes; not an accuracy guarantee. |
| Exploratory predictions? | Conditional only: 24 original fold-model outputs, no clipping, no negative outputs. |
| Meaningful help for acquisition? | Relative range hypotheses and model disagreement are useful; network topology and its assumptions control information value. |
| Broad/external predictive validation? | No. Two archived paths in one known parent are insufficient. |
| Directional barriers, rates or mobility? | No-go from these scalar outputs. |
| Physical electronic/NEB/phonon execution? | No-go here. CP22H WSL/build evidence and subsequent explicit approval remain pending. |

The first missing DFT choice is assumption-sensitive: 0→18/0→16 form the top tier under literal exact-reference coverage; 0→25 leads under ideal archived-orbit closure. The notebook and queue preserve both cases. The two longer 4.463 Å candidates cannot be meaningfully separated by tiny mean/disagreement differences.

All earlier checkpoints and Git HEAD remain unchanged. No models were trained, backbone unfrozen, hyperparameters searched, BVSE borrowed, synthetic labels generated, unmatched microstructure merged, packages installed, or physical calculations/commits/pushes performed. [Execution](execution_summary.json), [tests](verification_tests.json), [preservation](preservation_verification.json) and [artifact hashes](artifact_provenance_manifest.csv) record the verification scope and incomplete physical evidence. Stop for review.
