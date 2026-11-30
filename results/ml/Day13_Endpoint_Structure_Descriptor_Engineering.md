# Checkpoint 15 - Endpoint-Structure Descriptor Engineering

## Executive summary

Exact JID-linked endpoint descriptors were generated for **71/71 paths** with certified triclinic periodic searches. Population A retains all 71 exploratory battery-material paths; Population B contains **61 confirmed cathode paths**, while 10 candidate records remain excluded from strict cathode-specific claims.

No model was trained, no target was modified, and no frozen Checkpoint 12-14 file was overwritten. Endpoint descriptors are suitable only for known-path prediction after endpoint generation; they do not enable composition-only screening.

## 1. Source correction for β-NaVP2O7

The original upstream attribution (`torres2021enlisting`, DOI `10.1021/acs.chemmater.0c04741`) is preserved. A separately documented correction links Devi2025:110 and :488 to Drozhzhin et al. (DOI [10.1021/acs.chemmater.9b02124](https://doi.org/10.1021/acs.chemmater.9b02124)). The article identifies β-NaVP2O7 as a Na-ion positive electrode and reports two [001] vacancy hops with barriers 0.25 and 0.17 eV.

The material identity and barrier pair are confirmed, but the paper does not map the two barrier values to the upstream `_1` and `_2` labels. Both records are therefore upgraded to `confirmed_cathode` at material/path-pair level while retaining explicit individual-label uncertainty. The endpoint-derived robust hop is 4.266 Å for both records versus the article's approximate 4.12 Å hop description; this supports the path pair but does not resolve the individual labels. Group A-C10 and the frozen fold assignments are unchanged.

## 2. Descriptor definitions

The recognized anion set is `Br, Cl, F, I, N, O, S`. Each endpoint includes six ordered anion distances, nearest-four/six radial summaries, explicit anion counts at 2.50, 2.75, 3.00, 3.25, 3.50 Å, three framework-cation distances, and all 15 pairwise cosines among the six normalized anion bond vectors.

Final-minus-initial changes are retained for nearest-anion distance, mean nearest-four distance, the 3.00 Å anion count, angular cosine mean/standard deviation, and nearest framework-cation distance. The straight-line path descriptors comprise the robust hop, hop-to-local-anion directional cosines, minimum segment-to-anion clearance, and the fractional position of that minimum.

`straight_line_path_min_anion_clearance_A` is only a geometric proxy. It is not an actual NEB bottleneck, saddle-point distance, or transition-state descriptor. Local Voronoi volume remains deferred.

## 3. Periodic-boundary methodology

All distances use the full triclinic lattice. Image shells expand in integer lattice translations. With the fractional displacement reduced to [-0.5, 0.5] and σmin the smallest singular value of the lattice, every unseen image outside shell R is at least `σmin(R+0.5)` from the site. Searches stop only when this lower bound exceeds the required kth-neighbor/cutoff distance. For the path segment, the certified unseen lower bound is `σmin(R+0.5) - hop_length`.

Initial and final local environments use their own endpoint lattices. The path segment is expressed in the initial lattice using the certified robust minimum-image hop. Raw Cartesian/fractional hop components are retained as diagnostics, not recommended rotationally invariant predictors.

## 4. Geometry integrity and coverage

All 71 records pass JID, parsing, atom-count, species-order, mover-species, finite-value, neighbor-ordering, hop-certificate, and path-clearance-certificate checks. Recognized anions are present for all paths. The robust hop correction remains isolated for JIDs 151 and 338; the original canonical hop column is preserved unchanged.

The new known-path descriptor families contain 40 radial/change features, 40 angular features, and 14 prospective straight-line/path features. Missing descriptors are not imputed; unavailable post-target descriptors remain prohibited in the v2 registry.

## 5. Collision analysis

- `CP11_18`: 1 exact and 1 tolerance-based collision pairs.
- `CP12_27`: 1 exact and 1 tolerance-based collision pairs.
- `CP4_17`: 1 exact and 1 tolerance-based collision pairs.
- `angular`: 0 exact and 21 tolerance-based collision pairs.
- `combined_endpoint`: 0 exact and 3 tolerance-based collision pairs.
- `endpoint_radial`: 0 exact and 13 tolerance-based collision pairs.
- `path_geometry`: 1 exact and 3 tolerance-based collision pairs.

The β-NaVP2O7 pair remains colliding in CP11_18, CP12_27, CP4_17, angular, combined_endpoint, endpoint_radial, path_geometry. Thus endpoint-local radial, angular, hop-direction, and straight-line-clearance geometry cannot explain the 0.08 eV target difference. The records are retained separately; targets are neither averaged nor deleted.

## 6. Population definitions

- **Population A:** all 71 paths with their original roles, connected groups, three-fold assignments, and LOGO assignments.
- **Population B:** 61 confirmed cathode paths after the documented NaVP2O7 correction.
- **Candidate records:** 10 paths remain identifiable and excluded from strict cathode-specific claims.

## 7. Inference-time availability and leakage

Composition-only features remain limited to mobile-ion identity, stoichiometric fractions, and host elemental fractions. Endpoint radial/angular descriptors require exact initial/final structures and an identified path. Straight-line proxies additionally require the enumerated endpoint hop. Actual transition-state coordination, true NEB bottleneck geometry, highest-energy-image descriptors, and DFT path-minimum distances remain unavailable and prohibited.

Metadata, source IDs, paper IDs, group labels, fold assignments, and targets are retained only for provenance/validation; none is marked as an eligible predictor.

## 8. Figures

1. Endpoint local anion environments compare initial and final nearest/mean-four distances for Li and Na.
2. Straight-line clearance versus robust hop length emphasizes that the clearance is a geometric proxy.
3. The selected-family heatmap shows correlation/redundancy without implying causation.

## 9. Limitations and Checkpoint 16 recommendation

The 71 paths still represent only 11 connected groups, DFT protocol metadata remain incomplete, and endpoint geometry does not resolve the NaVP2O7 barrier collision. Checkpoint 16 may run a **prespecified grouped XGBoost feature-ablation experiment** comparing CP11 features, radial endpoints, angular endpoints, and path proxies. It must report the 71-path exploratory population and 61-path confirmed-cathode sensitivity population separately, preserve the original folds/LOGO groups, and keep the median baseline.

Do not claim arbitrary composition screening, conductivity prediction, or transition-state reconstruction.

## Reproducibility

```bash
python results/ml/checkpoint15_endpoint_descriptor_engineering.py --upstream-json /path/to/EM-COMPLETE-DATASET.json
```

Script version: `checkpoint15_v1.0`. Python `3.12.7`, pandas `2.2.2`, NumPy `1.26.4`, Matplotlib `3.9.2`, seaborn `0.13.2`.

Numerical settings: neighbor distance tolerance `1e-10` Å; collision tolerances `atol=1e-08`, `rtol=1e-08`; maximum image shell `12`.

### Input hashes

- `results/ml/checkpoint14_xgboost_readiness_audit.py`: `1876dbc2bcbdd30b1da48ee6cf241e93c58a2a571b116ce8481c02ed4c3c3bb5`
- `results/ml/dft_cathode_feature_registry_v1.csv`: `3300f37c6cde352f337ceeb2072eb48436ff95807dab7a53cfb1b4e9116715a0`
- `results/ml/dft_cathode_group_manifest_v1.csv`: `f844b01c7172f38a073a62918c2e43218890613f778b6b387440eee077d4753e`
- `results/ml/dft_cathode_modeling_dataset_v1.csv`: `b8d18afc5f93fef63e3a8c4d74e1f42146390421c6c46c4d1e58d1a74ff936cc`
- `results/ml/xgboost_record_role_review.csv`: `1118079fe2f23e8baa3a2fb65164ab630c215344fcfb5616d602fe121b862081`
- `results/ml/xgboost_source_paper_review.csv`: `466ce4b15f7377533be23e95e98f980059a5a72d6886ca04bb7d03c61ecabed9`
- `results/ml/xgboost_source_structure_recovery_audit.csv`: `16d92309f61302b2f57ffc68c2f250b5c589f3f5ab231946bf8365d4540b1a26`
- Upstream JSON: `fe8347abbbdb6d941805f645b7d5651eb919ecd3649c12f44535b948a737d8cd`

### Output hashes

- `results/ml/checkpoint15_source_correction_audit.csv`: `0eb96bbd69d57e81b5f094eb54a77adbfdcd8feffe01f7f882fbea16833993a8`
- `results/ml/checkpoint15_source_paper_review_v2.csv`: `53ecb2ee2223b76e4c22010a95c95b6c1d7323398819e2a101283dd055f86e89`
- `results/ml/checkpoint15_record_role_review_v2.csv`: `87ebc427f3ad1251e0123cffb25ec00e6b93677cb818fafe0824542438b5ece4`
- `results/ml/checkpoint15_endpoint_descriptor_dataset_v1.csv`: `00d0328826a5697b665e62effe556fdb58f8bf7970bae9d13391d9e307d0537d`
- `results/ml/checkpoint15_endpoint_structure_integrity_audit.csv`: `abd96ef482322a510df040cad5e8ca2a2061c22734023cad44e5eed7c02b9513`
- `results/ml/checkpoint15_descriptor_collision_audit.csv`: `75adf17e7cd297992f6d7fde97316a7c0af71c0254da11975b0ea870fb8565f5`
- `results/ml/checkpoint15_endpoint_descriptor_registry_v2.csv`: `53993a7bc3141a6b9c5506b99bcc3fb7ea9779d33b279783e2badb6709be88dd`
- `results/ml/checkpoint15_feature_availability_matrix.csv`: `553fea2cdbf460f39a15ab949459e6872bacc84eed59958fb06108f937b62429`
- `results/ml/checkpoint15_population_manifest.csv`: `9dc2c466df955ecef26a8e6691a1f23ba8841099ec90fa58125356e0314c012c`
- `results/ml/checkpoint15_endpoint_descriptor_engineering.py`: `2514683984b7493288e78128d4e3617b0f9268174c50b02a3db40f231e2cbec1`
- Figure 1 `Figure_01_Endpoint_Local_Anion_Environments`: PNG `7c20299acd7baa9f7c2d246b4c63dc1310d289da55bf67d75fcc9aea70f67ef3`; PDF `a93219709dee610253941e6832a30900c5441dd719fe07a45eacadaf180e60fc`; SVG `3dc4ac186d5e30d860295ae893a9f5bdcb04b1d45a1a4e70bd955e988bf53e2e`
- Figure 2 `Figure_02_Straight_Line_Clearance_vs_Hop_Length`: PNG `657d2e8a64ed4a1dacde32b890c86206f4e173a7315c852f1d2f5bb24f6622f3`; PDF `f6647fb63163803cf58d18fc7fcb48d1ab37e476846fd346b2377398b8d146a9`; SVG `242b852f35113f7cc6c84f37221776122c3e1878c305f0208d54ae4239dc41ec`
- Figure 3 `Figure_03_Endpoint_Descriptor_Correlation`: PNG `471f9adcc6e6fd2a5b35e6d21c41357ac026ebfa01b0ebd938f81748f994aaf9`; PDF `46befc65a13cbe490fbc769829a95ef611b9b8ba001978c5cdc48b5d8ed031d5`; SVG `c3a23d3e69f0f3420513698475067ec2ee34a10181aaecb9a0d4ced5b2781dfe`
