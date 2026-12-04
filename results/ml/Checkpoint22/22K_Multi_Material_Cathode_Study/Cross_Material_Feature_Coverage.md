# Cross-material feature coverage

| candidate_id   | population                    |   records |   coordinate_or_conservative_groups |   complete_27_scalar_rows |   saved_finite_endpoint_encoding_rows |   exact_paired_BVSE_rows |
|:---------------|:------------------------------|----------:|------------------------------------:|--------------------------:|--------------------------------------:|-------------------------:|
| LMSO           | A_frozen_provisional_cathodes |         0 |                                   0 |                         0 |                                     0 |                        0 |
| LFP            | A_frozen_provisional_cathodes |         0 |                                   0 |                         0 |                                     0 |                        0 |
| LCO            | A_frozen_provisional_cathodes |         0 |                                   0 |                         0 |                                     0 |                        0 |
| NFP_O          | A_frozen_provisional_cathodes |         1 |                                   1 |                         1 |                                     1 |                        0 |
| NVP            | A_frozen_provisional_cathodes |         0 |                                   0 |                         0 |                                     0 |                        0 |
| LMSO           | B_general_Li_DFT              |         4 |                                   3 |                         4 |                                     4 |                        4 |
| LFP            | B_general_Li_DFT              |         0 |                                   0 |                         0 |                                     0 |                        0 |
| LCO            | B_general_Li_DFT              |         0 |                                   0 |                         0 |                                     0 |                        0 |
| NFP_O          | B_general_Li_DFT              |         0 |                                   0 |                         0 |                                     0 |                        0 |
| NVP            | B_general_Li_DFT              |         0 |                                   0 |                         0 |                                     0 |                        0 |

The audit uses the existing CP22D 27-scalar interface for XGBoost/GP comparison. It is not a reproduction of every historical Task A recipe. AIGINN here refers to the project’s readouts built on a frozen published bulk ALIGNN encoder; no encoder, PCA, head or uncertainty model is fitted or queried. Saved endpoint encodings are checked only for availability/finiteness. Learned readout/PCA support remains training-partition-specific.

Six simple chemistry/ion inputs can be computed from a known composition/structure and specified mobile species. Density and volume-per-atom must use the intended defect configuration; substituting a pristine crystal changes their meaning. Endpoint/site/midpoint/segment descriptors require identified sites and a proposed periodic edge. A geometric midpoint is pre-target input, not a physical transition state. BVSE_input_eV requires the independently calculated **original exact paired** preconditioner and remains a separate low-fidelity feature class.

Zero saved rows means absent material coverage; its availability percentage is left missing. It never means a zero-valued physical descriptor. LMSO’s four archived rows are distinct from CP22I’s four unrelaxed prospective inputs; neither set proves new independent mobility labels.

The missing-input registry prioritizes carrier/defect populations and arrangements, local electronic/polaron state, independently relaxed basins, direction relative to validated axes, connected path networks and correlation, Na-specific paired low-fidelity paths, and specimen-linked microstructure. Elemental host Z, nominal ion density, Voronoi/free-space and coordination are useful geometric proxies, not substitutes for those quantities. Many share underlying geometry and can be redundant; this checkpoint performs no new feature selection or model tuning.

The NAMP issue also shows why numerical completeness does not imply scientific feature quality. Existing values and validation results remain frozen; new source adjudication must be documented before using them in a revised population. Detailed field definitions, units, stage requirements and leakage classes are in [the feature registry](feature_availability_and_leakage_registry.csv).
