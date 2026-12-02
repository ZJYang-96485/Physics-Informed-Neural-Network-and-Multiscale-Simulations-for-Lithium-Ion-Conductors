# Cooperative design

Model A uses explicitly defined geometry/composition. Model B independently maps two periodic structures through the frozen published encoder, mover-local/global pooling, fold-local PCA and a Ridge readout. Fusion and ensemble are optional separate routes. See [dimensions and equations](IonPath_ALIGNN/architecture_design.md) and [published-code audit](IonPath_ALIGNN/published_model_audit.md).

Physical-only fixed X2, embedding-only XGB and physical19+PCA XGB use identical outer partitions and fixed tree complexity. PCA standardizes1024 endpoint features in each training partition and retains at most8 components. The optional44-path sensitivity concatenates five ordered512-component snapshot vectors before the same training-only reduction. No target NEB image is used. This is physics-informed representation, not a hard-constrained PINN.

For ensemble Ê=(1−a)Ê_X2+aÊ_probe, a∈{0,.25,.5,.75,1}, inner grouped OOF equal-group MAE selects a using outer-training labels only. Its final all-training value0 is retained; neural weight is not forced. Standalone all-training-selected X1 is distinct from the ensemble's fixed-X2 physical component.

XGBoost diagnostics suggest local chemistry/path topology and high-barrier context are missing. They motivate testing migration-local graph pooling and better verified endpoint/network information; they do not justify teaching the neural model to reproduce tabular errors. Any future distillation requires inner/outer cross-fitted teachers, DFT labels remain primary, and pseudo-labels must be separately flagged.

Both tabular and neural routes reject missing independent final endpoints, wrong units and target information. Tabular inference rejects missing required features; raw negative barriers are flagged rather than clipped. No automatic Materials Project composition-only prediction or materials shortlist is generated.
