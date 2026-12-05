# Dataset reconstruction and broad discovery

The audit re-parses the existing BVEL atomic archive and every stored initial/DFT profile member for 1,681 LiTraj paths. Member hashes, image counts and serialized energy ranges are independently checked. The archive has 1,253 five-image and 428 seven-image profiles; 262 have internal minima. A profile range is therefore not automatically a forward/reverse activation barrier. No calculator is invoked.

| population                           |   rows | Li      | Na    | coordinate_blocking_groups   | observation_unit                                                       |
|:-------------------------------------|-------:|:--------|:------|:-----------------------------|:-----------------------------------------------------------------------|
| Devi2025_literature                  |    284 | 175.0   | 109.0 | 161.0                        | source-qualified DFT path record                                       |
| FPDeErr_quarantined                  |    154 | 109.0   | 45.0  | 106.0                        | source-qualified DFT path record                                       |
| LiTraj_DFT                           |   1681 | 1681.0  | 0.0   | 826.0                        | source-qualified DFT path record                                       |
| BVSE optimized paths                 | 122421 | —       | —     | —                            | low-fidelity individual path range                                     |
| BVSE original paired preconditioners |   1681 | 1681.0  | 0.0   | —                            | low-fidelity original path input paired to DFT                         |
| BVEL crystals                        |  12807 | 12807.0 | 0.0   | —                            | crystal-level network thresholds, not hop barriers                     |
| MP insertion electrode documents     |   3190 | 2774.0  | 416.0 | —                            | computed electrochemical document, not transport label                 |
| Experimental conductivity controls   |    906 | —       | —     | —                            | published conductor record; no verified cathode transport linkage      |
| BVSE known-parent source inputs      |  14525 | 14525.0 | 0.0   | 826.0                        | checked source input frame; not a complete optimized path or DFT label |

The 14,525 known-parent BVSE entries are checked source-input frames across 867 literal IDs/826 coordinate groups. They are neither14,525 complete optimized pathways nor DFT labels. The separate optimized BVSE table has 122,421 paths across 11,290 IDs; the original1,681 exact preconditioners remain separate. BVEL thresholds belong to12,807 whole crystals. MP contributes3,190 electrochemical documents, not transport measurements.

The [complete computational inventory](complete_computational_material_inventory.csv) has 13,033 source-qualified material units. The word unit is deliberate: raw source assertions, same-host blocks, literal crystal IDs, polymorphs, SOC states and experimentally independent materials are different objects. Source-qualified coordinate blocking and existing validated parent aliases are retained; formula-only cross-source identity is never asserted. Most BVEL-only crystals still lack globally adjudicated equivalence and cathode role.

A composition screen identifies10,147 redox-element-containing leads. That is a broad discovery filter, not cathode qualification, phase stability or proof of usable transport. [Thirty-six nominal systems](expanded_candidate_discovery.csv) receive explicit source/literature investigation, including 30 with local computational representation and 6 literature extensions. Original electrolyte/unresolved/cathode flags remain unchanged. Every raw path and label is retained.

The local619-record multi-ion source and its621-value publication differ; the local867 LiTraj parent IDs and published876 structures also differ. These remain version/count questions. Repeated calculations, supercells or hops are not counted as new independent synthesized materials. See [framework statistics](independent_framework_statistics.csv), [source path membership](candidate_path_membership.csv) and [formula context leads](candidate_formula_context.csv).

NAMP anomalies are present before the current processing: original source counts disagree with the named host and periodic phosphorus positions are nearly coincident. The new input quarantine preserves the original values and previous results. A fresh unique-mover gate also holds LCO and the three fluorosulfate query records; numerical cached feature completeness does not override structural correspondence.
