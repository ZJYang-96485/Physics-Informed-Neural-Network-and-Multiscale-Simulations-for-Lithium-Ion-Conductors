# Checkpoint 22E — Cathode roles and experimental evidence

All 109 ICSD identifiers and 106 conservative groups have explicit role records. Identifier-specific publication discovery was attempted for every identifier; the 28 query batches and source URLs are preserved in [the lookup registry](literature_lookup_registry.json). Search hits can be incidental number matches and are not automatically evidence. Eight relevant primary-literature family leads were reviewed; 101 identifiers lack such a reviewed lead. Exact source-phase experimental linkage is unresolved for all 109 IDs, so the verified cathode subset is empty.

| icsd_id | family_context | literature_lead_DOI_or_URL |
| --- | --- | --- |
| 100834 | other electrochemical material: primary thermal-battery cathode | https://doi.org/10.1149/2.1231814jes |
| 19991 | solid-electrolyte family; exact phase/specimen remains unlinked | https://doi.org/10.1002/anie.200701144 |
| 247216 | cathode-active family; polymorph correspondence unresolved | https://doi.org/10.1039/C6CP01581F |
| 39761 | general ionic-conductor framework studied computationally | https://ceder.berkeley.edu/publications/2022_kyujung_NatureMaterials_cornersharng_conductors.pdf |
| 417280 | other electrochemical material: primarily anode literature | https://doi.org/10.1021/acs.chemmater.3c00395 |
| 4819 | cathode-active family; polymorph correspondence unresolved | https://doi.org/10.1039/C6CP01581F |
| 49564 | electrochemical intercalation family; source ordering/SOC unresolved | https://doi.org/10.1016/0022-4596(84)90146-4 |
| 99619 | cathode-active family; source ordered prototype not mapped to measured phase | https://doi.org/10.1021/acs.chemmater.5b02609 |

The [role registry](cathode_role_registry.csv) distinguishes unknown exact-record roles from family-level cathode/electrolyte/conductor context. The local JSON supplies no per-material original crystallographic DOI or specimen bibliography.17 nominal source formulas do not exactly match the normalized endpoint-union composition; fractional occupancy and ordered defect representations need review rather than relabeling. Diagnostic symmetry is calculated at 0.01 Å and does not independently certify a phase. See [phase diagnostics](material_phase_diagnostics.csv).

For example, Li6VCl8 has primary thermal-battery discharge evidence, which does not establish ambient rechargeable intercalation behavior; Li6CuB4O10 has reversible cathode-context evidence but polymorph and source ordering remain unresolved; the LiVOPO4 family has cathode evidence but the exact source ordered structure is not mapped. Lithium-containing electrolytes and anode studies are not promoted to cathodes. Each cited family paper and the evidence limit are recorded separately in the registry.

For all potential cathodes, the exact synthesis recipe/specimen, phase coordinates, SOC, vacancy and electronic state, temperature, and corresponding pathway are still required. No synthesis stability or operating performance is inferred from a formula, space-group label or low profile range. No FP record is automatically merged into Task A.
