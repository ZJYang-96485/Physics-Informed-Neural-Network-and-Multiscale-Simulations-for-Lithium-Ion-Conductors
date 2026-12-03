# Checkpoint 22F — Cathode phase and role evidence

**0 exact source-matched cathode phases and 0 verified cathode paths.** Eight prioritized ICSD leads correspond to seven original family papers and nine FP paths. The [family registry](family_literature_registry.csv) and [path crosswalk](exact_crystallographic_phase_crosswalk.csv) separate role evidence from exact crystallographic, defect and SOC correspondence. The [verified subset](verified_cathode_subset.csv) is deliberately empty with its schema preserved. CP22E classifications remain unchanged; this is an additional evidence layer.

|   icsd_id | formula_lead   | family_role_classification                 | primary_DOI                   |
|----------:|:---------------|:-------------------------------------------|:------------------------------|
|    100834 | Li6VCl8        | Other electrochemical material             | 10.1149/2.1231814 jes          |
|     19991 | Li7La3Zr2O12   | Solid electrolyte                          | 10.1002/anie.200701144        |
|      4819 | Li6CuB4O10     | Cathode family, exact polymorph unresolved | 10.1039/C6CP01581F            |
|    247216 | Li6CuB4O10     | Cathode family, exact polymorph unresolved | 10.1039/C6CP01581F            |
|     99619 | LiVOPO4        | Cathode family, exact polymorph unresolved | 10.1021/acs.chemmater.5b02609 |
|     39761 | LiTiPO5        | General ionic conductor                    | 10.1038/s41563-022-01222-4    |
|    417280 | Li2VSiO5       | Anode                                      | 10.1021/acs.chemmater.3c00395 |
|     49564 | Li3.3Mo6S8     | Other electrochemical material             | 10.1016/0022-4596(84)90146-4  |

**Rechargeable cathode follow-ups:** 4819|17 and 247216|199 are distinct lithium copper pyroborate source structures, linked to the [Strauss electrode study](https://doi.org/10.1039/C6CP01581F). The recovered HAL catalog confirms its title/DOI but provides no manuscript-file URL. Primary/SI access and exact crystallographic lookups failed; no coordinates were guessed from the formula. Its high-temperature ionic conductivity is not an ambient electrode-conductivity label. Source SOC and vacancy occupancy remain unresolved.

For 99619|1, the recovered [He et al. 2015 manuscript](https://www.osti.gov/servlets/purl/1265668) directly documents alpha-I LiVOPO4 synthesis and room-temperature reversible Li-metal half-cell cycling. PDF page 3/Table 1 gives parent P4/nmm and lattice metrics, visually checked against the rendered table. It does not provide the complete ordered parent coordinates needed for the source linkage. Table 2 is chemically lithiated Li2VOPO4, with different composition/occupancies: substituting it would create a false match. FP endpoint-union Aem2 may reflect ordering or the union construction; neither space-group naming nor metric resemblance alone settles the phase.

For 100834|1, [Giagloglou et al. 2018](https://doi.org/10.1149/2.1231814jes) reports Li6VCl8 sealed-tube synthesis and primary thermal discharge. Fm-3m/a=10.294 Å matches the nominal source metric, but full ordered-coordinate/ICSD correspondence is missing and the discharge is conversion at 500°C, not rechargeable ambient intercalation evidence.

For 19991|1, the [garnet primary paper](https://doi.org/10.1002/anie.200701144) supports a solid-electrolyte family, not cathode function; its cubic description does not establish correspondence to the source's ordered tetragonal diagnostic. For 39761|14, [Jun et al. 2022](https://doi.org/10.1038/s41563-022-01222-4) is computational conductor-framework evidence with modified compositions, not cathode cycling of the exact source phase. The cached filename includes He2022 for historical retrieval naming; the actual paper authors/DOI were checked from its first page.

For 417280|2 and|13, the [2023 anode paper](https://doi.org/10.1021/acs.chemmater.3c00395) and [2025 anode primary abstract](https://doi.org/10.1016/j.cej.2025.167184) motivate anode research. A separately reported symmetric-cell positive-electrode use remains a context-dependent follow-up, not evidence that the exact FP phase is a qualified rechargeable cathode. Its CIF/order/SOC are unresolved. For 49564|17, the [1984 Chevrel neutron study](https://doi.org/10.1016/0022-4596(84)90146-4) resolves disordered Li sites in Li3.3Mo6S8; it does not identify the source's ordered vacancy realization. Related low-x electrochemistry is not a matching high-x cathode specimen.

No repeat broad search over 101 remaining unresolved IDs was undertaken. Highest-value acquisition is accessible original CIF/ICSD publication linkage and ordered-defect correspondence for the three direct rechargeable-family follow-ups, alongside the original FP run bundle. No incidental search result entered the verified subset.
