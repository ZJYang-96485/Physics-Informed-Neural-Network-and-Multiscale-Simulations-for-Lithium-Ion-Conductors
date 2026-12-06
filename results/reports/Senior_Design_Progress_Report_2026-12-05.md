# Senior Design Progress Report
## Multi-Material Cathode Transport Modeling and Machine Learning

**As of December 5, 2026**

### 1. Project overview

This project aims to connect cathode composition, atomic-scale ion migration, and particle microstructure to support materials selection for fast charging, capacity retention, and structural stability. Current work focuses on data qualification and machine learning; subsequent DFT, molecular dynamics, and phase-field investigations will require independently qualified physical inputs.

### 2. Dataset development

The current training benchmark contains **1,681 lithium-only DFT sampled-profile records**, each paired with an original BVSE preconditioner. A separate audit covers **14,525 BVSE source-input frames**; these are not 14,525 complete migration pathways or additional DFT labels.

The broader investigation includes lithium and sodium materials and a portfolio of **15 research systems: 11 Li and four Na**, supported by 66 verified references, including 32 newly added primary papers. The training records form 826 coordinate groups and 594 conservative host-chemistry components; these grouping units are not counts of independently synthesized materials. Unresolved structures remain excluded from new training.

### 3. Machine-learning progress

Reproducible XGBoost, Gaussian Process (GP), and AIGINN pipelines have been trained and evaluated using nested grouped validation. GP posteriors are retained for reproducible inference. AIGINN trains neural readouts over frozen pretrained structural representations and physical descriptors, with three random seeds; the structural encoder is not fine-tuned.

For the **BVSE-assisted task under host-chemistry holdout**, all models use the same 1,681 records and 594 host components:

| Model | Group-average MAE (eV) |
|---|---:|
| Training-fold median baseline | 0.508 |
| XGBoost | 0.264 |
| Gaussian Process | 0.251 |
| AIGINN, three-seed mean | 0.244 |

AIGINN improves substantially over the median baseline, but its advantage over GP is unresolved by paired group-bootstrap comparisons. Adding original paired BVSE information improves all three model classes within this source. The tested residual and two-stage approaches do not establish a consistent advantage over direct BVSE-assisted prediction.

### 4. Scientific limitations

The modeled quantity is the **maximum-minus-minimum energy of a sampled DFT profile**, not a verified directional migration barrier, diffusion coefficient, or ionic conductivity. Physical descriptors and nonnegative direct neural outputs do not yet establish a fully physics-constrained transport model.

Validation tests held-out frameworks and host chemistries within one computational source. Independent-publication validation, verified structural-family transfer, and Li/Na transfer remain unestablished. GP intervals remain broad, limiting confidence in fine material rankings. The existing representative-volume-element **NO-GO** decision also remains unchanged; effective electrode transport has not been validated.

### 5. Next research stage

The immediate priorities are to:

1. Recover independent cathode records with matched phase, defect, pathway, computational protocol, and target definitions, then reserve them before further tuning.
2. Expand qualified Na and structural-family coverage and extend the completed grouped learning-curve and uncertainty analyses to assess data efficiency.
3. Use controlled feature and representation comparisons to guide refinement; evaluate active-learning strategies once a credible validation population exists.
4. Establish a specimen-linked particle study with directional transport, carrier populations, interfaces, and microstructure evidence before coupling atomic predictions to MD or phase-field models.

### 6. Conclusion

The project has advanced to reproducible multi-material profile prediction, with clear gains over simple baselines and useful evidence for BVSE-assisted learning. The next milestone is independent verification and a defensible connection to particle-scale transport before claiming reliable cathode optimization.

---

**Supporting project records:** [dataset and compatibility audit](../ml/Checkpoint22/22M_Multi_Material_Model_Development/Data_Interchangeability.md), [model comparison](../ml/Checkpoint22/22M_Multi_Material_Model_Development/Model_Comparison.md), [paired-fidelity comparisons](../ml/Checkpoint22/22M_Multi_Material_Model_Development/multi_fidelity_paired_comparisons.csv), and [validation limitations](../ml/Checkpoint22/22M_Multi_Material_Model_Development/Validation_and_Generalization.md).
