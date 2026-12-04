# Dataset and provenance audit

This audit recomputes populations from existing rows, raw atomic frames, archive members and stored energy headers. It does not use old headline counts as measurements. Source files remain read-only.

| population                           |   rows | Li      | Na    | coordinate_blocking_groups   | observation_unit                                                  |
|:-------------------------------------|-------:|:--------|:------|:-----------------------------|:------------------------------------------------------------------|
| Devi2025_literature                  |    284 | 175.0   | 109.0 | 161.0                        | source-qualified DFT path record                                  |
| FPDeErr_quarantined                  |    154 | 109.0   | 45.0  | 106.0                        | source-qualified DFT path record                                  |
| LiTraj_DFT                           |   1681 | 1681.0  | 0.0   | 826.0                        | source-qualified DFT path record                                  |
| BVSE optimized paths                 | 122421 | —       | —     | —                            | low-fidelity individual path range                                |
| BVSE original paired preconditioners |   1681 | 1681.0  | 0.0   | —                            | low-fidelity original path input paired to DFT                    |
| BVEL crystals                        |  12807 | 12807.0 | 0.0   | —                            | crystal-level network thresholds, not hop barriers                |
| MP insertion electrode documents     |   3190 | 2774.0  | 416.0 | —                            | computed electrochemical document, not transport label            |
| Experimental conductivity controls   |    906 | —       | —     | —                            | published conductor record; no verified cathode transport linkage |

## Counting units and material identity

The original multi-ion JSON contains 619 records; its Li/Na subset has 284. The paper describes 621 values, so the pinned snapshot/publication count difference remains unresolved. LiTraj’s local 867 literal parent IDs form 826 existing species-aware coordinate blocking groups; the published 876 structure count is not silently substituted. Neither discrepancy is filled with invented records.

The 12,807 existing BVEL frames were parsed to recover elemental counts, cell-level threshold metadata and source IDs. All 11,290 optimized-BVSE parent IDs occur in this local crystal archive. Most outside the verified 867-parent DFT subset still lack equivalence and role qualification. A larger available crystal pool does not mean a larger cathode DFT label set.

For every LiTraj DFT path, initial/target members are checked against stored hashes and all serialized energies are read. The original profile range is independently recomputed without invoking a calculator. The archive contains 1253 five-image and 428 seven-image profiles; the corresponding initial-image counts agree. No uniform seven-image assumption is used. The 262 internally minimal profiles make range-versus-directional distinctions consequential. Stored highest-energy images and forces do not establish rigorously converged transition states. Literature records contain independent endpoint reconstructions without original NEB image sequences. External FP-DeErr has retrospective images, but its admission and convergence limitations remain unchanged.

`complete_LiNa_cathode_candidate_inventory.csv` is a **source-qualified candidate/control index**, not a training population or a global independent-material total. It includes unresolved crystal assertions and MP electrode contexts, with source roles and inference limits. `nominal_material_system_inventory.csv` groups declared phase/system identities or existing coordinate equivalences; repeated hops/supercells/configurations are not claimed as new independent materials. Raw compositions, source IDs, space-group labels and configuration blocks remain visible. Distinct SOC metrics can split host-coordinate blocks within one named phase.

Within the literature collection, a new same-ion, mobile-stripped host StructureMatcher check uses ltol/stol = 0.05, angle tolerance 2°, primitive cells, scale=False and supercell matching. It yields 161 diagnostic host-coordinate blocks. These are not 161 experimentally certified phases. No global source merge is established by formula, space group or host matching. `material_family_phase_table.csv` preserves polymorph and setting uncertainty, including Pn/Pc notation.

## Cathode and electrolyte classifications

The original 284 labels retain 71 title-cathode, 54 electrolyte-evidence and 159 unresolved rows. The unchanged current cohort is 61 provisionally accepted cathode paths (28 Li, 33 Na), with 10 historical and four strict components. Its 23 coordinate framework blocks and 12 papers are not 23 independent material families. The ten historical 71→61 changes are listed without adding a new removal. LiTraj’s general ionic materials remain role-unresolved except the separately documented LMSO parent evidence. FP-DeErr’s verified exact-phase cathode subset remains empty. The 906 experimental conductor controls and 3,190 computed MP electrode documents are separate source products.

Family-level literature confirms that the selected chemistries have cathode relevance. That does not retrospectively certify the SOC, defect, magnetic state or exact coordinates of each stored migration record. The inventory keeps both statements instead of replacing one with the other.

## New structural findings and potential connections

Na₄MnAl(PO₄)₃ has three incompatible source representations. Each has P/O = 3/8 instead of 1/4 and a nearest P–P separation around 0.014 Å in both endpoints. Independent complete periodic-image and pymatgen distances agree. Occupancy, duplicate-site or conversion handling are possible source-review questions; no cause or correction is assumed. Keep the published barriers as original reported values while holding these geometries from new predictive use.

20 of 670 candidate-to-BVEL host-coordinate comparisons pass the declared tolerance. Selected leads include LFP/mp-19017 and LCO/mp-22526; LMSO has source-resolved leads to several parents. These are host-coordinate results only. Mobile occupancy, exact defect configurations, endpoint mapping, periodic edge and fidelity must be verified before any paired feature/label admission. There are **zero newly admitted matched DFT–BVSE path pairs**.

All 154 quarantined FP paths were also checked against all 12 candidate compositions and ion-specific hosts. One LiVOPO4 composition/host lead is retained separately; none matches the selected five even at this preliminary composition level. The FP lead is not a verified phase/path or a new qualified DFT member. This check prevents the absence of a prior cathode classification from hiding a potential composition lead.

Historical inspection spans CP15–22J reports, notebook narratives, source scripts and current datasets; no prior main or notebook was executed. See `historical_checkpoint_inspection.csv`, `historical_dataset_schema_audit.csv`, source/artifact manifests and preservation verification. Existing datasets and all saved models/splits remain unchanged.
