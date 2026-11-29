# Checkpoint 14 - XGBoost Data Readiness Audit

## Executive decision

**Overall: CONDITIONAL for an exploratory known-path migration-barrier baseline; NO-GO for a new cathode-specific or composition-screening claim.** The numerical table and grouped validation are usable, and exact upstream endpoint structures are now recovered for all 71 JIDs. However, two Ca-paper/Na-path records remain role-ambiguous, ten review/K-screening records are only candidate cathode examples, detailed DFT protocol metadata are absent, and the existing model did not generalize beyond the grouped median baseline.

No model was trained or tuned in this checkpoint. The target remains a literature DFT migration barrier, not ionic conductivity.

## 1. Provenance and endpoint recovery

The authoritative upstream JSON was matched by JID for **71/71** records. Formula, system name, target, crystal class, and BibTeX key all match for **71/71** records. Both endpoint structures are populated and parseable for **71/71** records. The frozen hop is reproduced for **71/71** records under its original component-rounding convention, while a robust triclinic minimum-image search agrees for **69/71**; JIDs 151 and 338 require corrected-hop sensitivity analysis.

This corrects the earlier local-only conclusion of zero exact endpoints. The recovered objects include lattice matrices, fractional coordinates, ordered species, and an identifiable Li/Na mover; 11 endpoint pairs also contain relaxation/lattice changes that are recorded explicitly. They do **not** include intermediate NEB images or a transition-state structure; therefore transition-state coordination and bottleneck descriptors remain unavailable.

Upstream file: `https://raw.githubusercontent.com/sai-mat-group/migration-barrier-dataset/main/EM-COMPLETE-DATASET.json`  
SHA-256: `fe8347abbbdb6d941805f645b7d5651eb919ecd3649c12f44535b948a737d8cd`  
Upstream README: `https://github.com/sai-mat-group/migration-barrier-dataset/blob/main/README.md`

## 2. Source-paper and cathode-role audit

The 14 papers resolve to 59 confirmed-cathode paths, 10 candidate-cathode paths, and 2 ambiguous paths. All 71 upstream endpoint pairs move the recorded Li or Na species and reproduce the canonical hop length, but endpoint identity alone does not prove that every record supports a Li/Na cathode-specific claim.

The seven Canepa-review paths and three Li-bearing records from the K-ion screening paper are retained as candidate cathode records, not silently promoted to confirmed examples. JIDs 110 and 488 come from a Ca-cathode paper yet move Na in beta-NaVP2O7 endpoints; they remain ambiguous until the exact table/supplement path assignment is verified. A sensitivity population restricted to the 59 confirmed records should be prespecified before any cathode-specific follow-up model.

## 3. DFT protocol comparability

The upstream `XC` field is populated ({'GGA': 38, 'GGA+U': 33}), but `calc_metadata` is absent from all 619 current JSON entries despite being documented in the README. Consequently Hubbard U values, software/version, pseudopotentials, cutoffs, k-point density, relaxation/NEB convergence, image counts, magnetism, supercell construction, and the precise barrier convention cannot be audited consistently.

The labels should therefore be treated as heterogeneous literature DFT barriers. Source-paper/connected-group effects may encode protocol as well as chemistry; no cross-paper correction is justified from the available metadata.

## 4. Duplicate and feature-collision audit

Exact feature-vector pair counts are {'CP11_18': 1, 'CP12_27': 1, 'CP4_17': 1}. Devi2025:110 and Devi2025:488 have identical canonical descriptors and the same 4.265967 Å hop length, but their initial and final structure hashes differ, their system names differ, and their targets are 0.25 and 0.17 eV. They are therefore distinct endpoint/path records that the current bulk/composition feature representation cannot distinguish—not evidence-based duplicates. Both are retained.

Feature collisions demonstrate missing path-local environment information. They do not justify averaging targets or deleting observations.

## 5. Feature readiness

All 27 canonical descriptors have complete coverage. The matrix rank/condition-number observation from Checkpoint 13 is not an automatic problem for XGBoost, but exact/near-exact constructions split importance: density versus spacing proxy, volume versus cell-length scale, and volume/count-derived ratios should be interpreted as physical blocks. Sparse elemental fractions also obey compositional closure.

For **Task A (known enumerated path)**, the CP11 18-feature set is a defensible prespecified baseline: ion identity, endpoint hop, nominal occupied-ion density, 14 host fractions, and volume per atom. For **Task B (composition-only screening)**, hop length, cell geometry, density, and all endpoint-derived quantities are unavailable; only ion identity, host fractions, and stoichiometric ion fraction are genuinely composition-time features. The current path-level model must not be described as arbitrary composition screening.

Nominal occupied-ion density is not a vacancy concentration, mobile-carrier density, diffusivity, or ionic conductivity.

## 6. Validation readiness

The original 11 framework/paper connected groups and three-fold assignments are preserved. A-C01 contains 32/71 paths; six groups contain fewer than four paths. Any next experiment must retain grouped three-fold comparison and LOGO sensitivity, report path-weighted and group-level errors, and avoid tuning on the same small grouped results used for final reporting.

The reference result remains weak: grouped three-fold MAE 0.273 eV versus 0.275 eV for the median baseline; LOGO MAE 0.278 versus 0.273 eV. Excluding A-C01, XGBoost MAE was 0.240 eV versus 0.226 eV for the baseline. This is not evidence of useful generalization.

## 7. Target and outlier integrity

All five IQR flags were re-matched to identical upstream JID targets: Devi2025:18, Devi2025:153, Devi2025:252, Devi2025:476, Devi2025:485. The two robust-z flags are Devi2025:153 and Devi2025:476. No target was removed or altered. A later, prespecified robust-loss sensitivity experiment may be reasonable, but it must not be selected after inspecting test-fold performance.

## 8. Readiness matrix

| Dimension | Decision | Basis |
|---|---|---|
| Numerical data integrity | CONDITIONAL | 71/71 JID/identity/target checks pass; robust MIC changes two hop values. |
| Source and target provenance | GO | Exact upstream JID and BibTeX lineage are recovered. |
| Cathode-role validity | CONDITIONAL | 59 confirmed, 10 candidate, 2 ambiguous records. |
| Exact endpoint/path availability | CONDITIONAL | Exact endpoints recovered; no NEB images or transition state. |
| DFT protocol comparability | NO-GO for strong cross-paper claim | XC only; `calc_metadata` absent. |
| Feature availability at inference | CONDITIONAL | Suitable for known paths; not composition-only screening. |
| Group-aware validation | GO with restrictions | Original 11 groups/folds preserved; high imbalance and tiny groups remain. |
| Generalization to unseen frameworks | NO-GO | Existing grouped performance does not beat the median consistently. |

## Required resolution before another training checkpoint

1. Prespecify the modeling population: 71-path battery-material exploratory set versus 59 confirmed-cathode sensitivity set.
2. Freeze a robust triclinic minimum-image hop definition and run a prespecified two-record corrected-hop sensitivity analysis without overwriting the canonical dataset.
3. Use recovered endpoints to compute leakage-safe initial/final local coordination and endpoint-environment descriptors; do not claim transition-state geometry.
4. Manually verify JIDs 110 and 488 against the Torres paper/supplement and verify the ten candidate records at table/path level.
5. Attempt protocol recovery from original methods/supplements for the 14 papers, recording missingness rather than imputing settings.
6. Freeze a grouped evaluation plan and feature set before retraining; retain the Checkpoint 4 median and XGBoost results as references.

## Generated-output hashes

- `results/ml/xgboost_source_structure_recovery_audit.csv`: `16d92309f61302b2f57ffc68c2f250b5c589f3f5ab231946bf8365d4540b1a26`
- `results/ml/xgboost_source_paper_review.csv`: `466ce4b15f7377533be23e95e98f980059a5a72d6886ca04bb7d03c61ecabed9`
- `results/ml/xgboost_record_role_review.csv`: `1118079fe2f23e8baa3a2fb65164ab630c215344fcfb5616d602fe121b862081`
- `results/ml/xgboost_dft_protocol_audit.csv`: `bc959e216f4d005b5c821f0a0acfe3e023b7cfe5ac47f934498ba881c02ffc15`
- `results/ml/xgboost_feature_collision_audit.csv`: `94f03f4cc252960ec9cbd3af6e4806c4ce2f262b3dca5142d7d608555d44075a`
- `results/ml/xgboost_feature_readiness.csv`: `4879e49ff7f17ebf6df2b10593607f5336ccf1f7ea7ed4bbab1f5d2df1364c52`
- `results/ml/xgboost_group_coverage.csv`: `a680099ecb31a281cf3c67d60fcfa24638df4a777c3a572f469bc293c04b7dea`
- `results/ml/checkpoint14_xgboost_readiness_audit.py`: `1876dbc2bcbdd30b1da48ee6cf241e93c58a2a571b116ce8481c02ed4c3c3bb5`

## Reproducibility

```bash
python results/ml/checkpoint14_xgboost_readiness_audit.py --upstream-json /path/to/EM-COMPLETE-DATASET.json
```

Outputs were generated without modifying frozen Checkpoint 12/13/13B files and without model training.
