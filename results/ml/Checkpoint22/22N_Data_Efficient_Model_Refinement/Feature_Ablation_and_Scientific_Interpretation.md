# Feature representation and interpretation

| block               |   group_MAE_eV |
|:--------------------|---------------:|
| BVSE                |         0.2627 |
| full                |         0.2825 |
| pathway             |         0.2876 |
| structure_pathway   |         0.2878 |
| chemistry_structure |         0.4847 |
| chemistry           |         0.5139 |
| structure           |         0.5197 |



| block               |   group_MAE_eV |
|:--------------------|---------------:|
| BVSE                |         0.2627 |
| full                |         0.2825 |
| pathway             |         0.2876 |
| structure_pathway   |         0.2878 |
| chemistry_structure |         0.4847 |
| chemistry           |         0.5139 |
| structure           |         0.5197 |

The small registry partitions chemistry, stable-site structure and proposed-path geometry before fitting. Geometry includes deterministic midpoint descriptors, not target DFT saddle information. All features require an exact structure and/or specified path; scalar composition alone is insufficient for arbitrary MP candidates. Mobile-ion identity is constant Li and cannot teach Na effects.

Adding observed exact-paired BVSE reduces host-group MAE by 0.0198 eV (XGBoost), 0.0182 (GP), and 0.0213 (AIGINN), with paired intervals excluding zero in this source. TreeSHAP on outer-training records describes conditional associations; correlated local volume/coordination and clearance/hop features do not provide independent causal design knobs. Missing physics includes charge/SOC-resolved states, magnetism/+U protocol compatibility, relaxed directional endpoints, validated event connectivity, prefactors, defect populations and experimental phase stability.



Feature identity and code are frozen before testing. IDs, reference text, review flags and target-path transition structures are excluded. Local constraints are geometrical invariance and nonnegative neural output; this is not a transport PDE model.
