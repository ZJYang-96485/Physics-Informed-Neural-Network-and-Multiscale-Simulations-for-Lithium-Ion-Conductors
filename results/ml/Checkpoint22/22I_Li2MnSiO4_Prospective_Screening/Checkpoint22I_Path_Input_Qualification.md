# Checkpoint 22I — Exact periodic edges and independent endpoint proposals

All four canonical requests reuse CP18's parent-derived endpoint proposals, its IDPP-only unchanged endpoints, and CP22G's exact 128-site supercell identity mapping. Only first/last XYZ blocks are parsed; intermediate IDPP/linear images never enter a feature or graph. No target DFT path, saddle, force or energy enters an input.

| candidate_id   |   CP18_parent_target | CP18_parent_image   |   target_supercell_site | canonical_supercell_image   |   canonical_edge_length_A | mapping_qualified   |
|:---------------|---------------------:|:--------------------|------------------------:|:----------------------------|--------------------------:|:--------------------|
| CP22I_P08      |                    2 | [0, 0, 0]           |                       8 | [0, 0, 0]                   |                    3.1767 | True                |
| CP22I_P16      |                    4 | [0, 0, 0]           |                      16 | [0, 0, 0]                   |                    4.4630 | True                |
| CP22I_P18      |                    4 | [1, 0, 0]           |                      18 | [0, 0, 0]                   |                    4.4630 | True                |
| CP22I_P25      |                    6 | [0, -1, 0]          |                      25 | [0, -1, 0]                  |                    4.3993 | True                |

For 0→18 the explicit user clarification resolves mixed basis notation; the literal 13.147 Å double-translation is preserved as an excluded comparison, not silently replaced. The exact mappings for the other three paths are unchanged. These are vacancy directions 0→target. To preserve CP18 atom identities/order, its endpoints are exchanged, so the single moving Li travels in the opposite direction. The [atom registry](endpoint_atom_identity_registry.csv) records each identity and occupied endpoint site.

Each pair has one common cell, identical species order, 127 atoms, composition Li31Mn16Si16O64, exactly 31 Li atoms, one moving Li, no coincident atoms and a certified periodic displacement. The [endpoint manifest](endpoint_manifest.csv) preserves hashes and source references; [requests](endpoint_requests/) are source-only configurations. An independently available geometric endpoint is not an independently relaxed stable minimum.

The four finite-source-cell symmetry orbits were regenerated using the original full-species 0.01 Å symmetry convention, checked against all 320 explicit 4.5 Å graph events, and found disjoint from the archived/reverse/symmetry-expanded known orbits. The complete Task B population has only the two specified mp-559240 records, both excluded from every fold-2 fit. Orbit counts are geometric, with 32/64/64/64 directed events; no rate or spectrum equivalence is accepted. See [overlap audit](parent_path_overlap_audit.csv) and [expanded edges](candidate_symmetry_expanded_edges.csv).
