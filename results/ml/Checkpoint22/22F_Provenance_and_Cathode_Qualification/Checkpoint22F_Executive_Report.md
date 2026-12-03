# Checkpoint 22F — Provenance recovery and pilot qualification

**Evidence improved, but external evaluation and the first physical NEB remain NO-GO.** The main recovery is authoritative source-wide metadata and its scope, not original per-run calculation logs. No model was trained, refit or queried; no physical simulation, author contact, commit or push occurred.

| Question                                                               | Result      |
|:-----------------------------------------------------------------------|:------------|
| Recovery candidates / fully / partially recovered                      | 93 / 0 / 93 |
| Original per-run protocol/convergence bundles recovered                | 0           |
| Flagged overlaps: approximate / unresolved / identity-cleared          | 10 / 1 / 0  |
| Strict external Li / current conditional admissions / exact BVSE pairs | 0 / 0 / 0   |
| Source-matched verified cathode phases / paths                         | 0 / 0       |
| Archived pilot references verified / accepted physical rates           | 2 / 0       |

The [current official repository](https://github.com/mogroupumd/FP-DeErr/tree/727fcac9ab621e475f9da7b23738608b12770447/Ion_migration_NEB) still contains the exact cached reference blob. Its documentation distinguishes the original DFT references from the separate static-on-FP generator. The [Figshare deposit](https://doi.org/10.6084/m9.figshare.33332610.v2) supplies manuscript-derived DFT settings and the authors' material-count definition. We recovered only a 16 KiB compressed metadata prefix of its differently hashed gzip, without copying the archive or importing its structures/targets.

The documented matcher reproduces **106 groups from 109 ICSD entries** on each of four endpoint variants. Nine paths across five ICSDs omit nominal minor species, matching the documented species-absence rule. CP22E's 17 fractional-composition discrepancies use a different definition; both are preserved. These results remove apparent scope conflicts without inventing new materials or relabeling paths. See [reproduction](documented_material_count_reproduction.csv) and [species reconciliation](nominal_species_scope_reconciliation.csv).

Fifteen full-species parent comparisons give 10 approximate path-level relationships and 1 unresolved path. **All 11 remain excluded**; no exact parent or exact path was certified. A future conservative whole-group exclusion plan identifies 8 LiTraj groups/30 paths but is not executed. The other 93 are not automatically certified independent.

The eight literature leads remain family-level evidence. The recovered [LiVOPO4 manuscript](https://www.osti.gov/servlets/purl/1265668) supports synthesis and reversible cathode cycling for reported alpha-I material, but cannot certify the ordered FP source phase/path. **4819|17, 247216|199 and 99619|1 are the most direct rechargeable-cathode family follow-ups**, not admitted cathode records. Li6VCl8 is a primary thermal cathode; LLZO is an electrolyte; Li2VSiO5 is primarily an anode lead; LiTiPO5 belongs to a doped-conductor screening context.

The Pmn21 Li2MnSiO4/mp-559240 package reuses the existing 14-step queue and narrows the first reference to nine dependent stages. First qualify the 32-atom electronic/magnetic protocol and independently stable 127-atom vacancy endpoints. The old five-image path is an initializer. Without approved endpoint-spectrum reuse, IS+FS+saddle full Hessians at two displacement sizes require **4572 displaced-force evaluations**, versus 3048 for IS+saddle alone; hardware hours are unknown.

Retrieval accounting: **30 scripted HTTP attempts**, **7 retained successful responses**, including one permitted retry of ten initial sandbox DNS failures; six pinned GitHub files plus repository inventory and one bounded gzip-prefix request are separately recorded. Publisher 403/404s and COD timeouts are access failures, not proof of universal unavailability. No broad new search across 101 unresolved identifiers was repeated. See [retrieval receipts](http_retrieval_receipts.json), [source manifest](source_provenance_manifest.csv), and [final execution record](execution_summary.json) for actual elapsed time and complete scope.

All changes are confined to CP22F. The [executed review notebook](Checkpoint22F_Review.ipynb) documents methods, new evidence, incomplete gates, figures and decisions. Previous notebooks/checkpoints remain unchanged. Stop for review before a new checkpoint.
