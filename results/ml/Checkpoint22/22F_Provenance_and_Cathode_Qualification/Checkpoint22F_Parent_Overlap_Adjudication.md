# Checkpoint 22F — Parent/path overlap adjudication

**No flagged record is cleared for independent external testing.** All 11 IDs were evaluated through 15 FP/LiTraj comparisons. Ten have approximate full-species structural relationships;38167|2 remains unresolved. No exact parent/path identity was certified, and no pair was merged.

| FPDeErr_record_id      | relationship                        | conservative_external_exclusion   |
|:-----------------------|:------------------------------------|:----------------------------------|
| FPDeErr2026:247216|199 | Approximate structural relationship | True                              |
| FPDeErr2026:32594|2    | Approximate structural relationship | True                              |
| FPDeErr2026:38167|2    | Unresolved                          | True                              |
| FPDeErr2026:409667|1   | Approximate structural relationship | True                              |
| FPDeErr2026:409667|30  | Approximate structural relationship | True                              |
| FPDeErr2026:4819|17    | Approximate structural relationship | True                              |
| FPDeErr2026:54858|8    | Approximate structural relationship | True                              |
| FPDeErr2026:62532|27   | Approximate structural relationship | True                              |
| FPDeErr2026:62532|29   | Approximate structural relationship | True                              |
| FPDeErr2026:73124|2    | Approximate structural relationship | True                              |
| FPDeErr2026:73124|5    | Approximate structural relationship | True                              |

The [pair table](parent_overlap_pair_adjudication.csv) preserves raw coordinate fingerprints, actual source mover index, full species, supercell transforms, site permutations, translations, affine site residuals, principal cell strains and candidate edge hypotheses. Endpoint union adds the actual mobile-ion species at its final site; it is a **screening construction, not a certified original pristine parent**. No charge/vacancy equivalence is inferred.

Species-preserving StructureMatcher uses no volume scaling, no primitive reduction and explicit supercell matching at the earlier blocking tolerances(ltol 0.05, stol 0.05, angle 2°), then a prototype diagnostic(0.2, 0.3, 5°). The stored integer transform handles supercell correspondence; a primitive conventional-basis claim is not manufactured. A certified periodic-image search supplies triclinic distances; a proper Procrustes rotation distinguishes rigid lattice alignment from strain. Exact numerical identity gates are maximum site residual 1e-4 Å and maximum principal strain 1e-5 with proper rotation. These are declared audit gates, not a universal polymorph criterion.

For approximate matches, native parent indices and integer-image closure are recorded. [Approximate edge hypotheses](approximate_edge_hypotheses.csv) remain hypotheses: neither comparable endpoints nor a matching native index pair certifies the same vacancy cell, electronic state or migration route. The unique-source-MIC gate also fails for 247216|199, so no path hypothesis is certified there.

The [conservative exclusion plan](conservative_parent_group_exclusion_plan.csv) covers 8 complete LiTraj structure-equivalence groups/30 paths, including aliases beyond the directly named material. This plan is **not a purge or refit**. All 11 FP paths remain blocked under current frozen models. Remaining FP records retain unverified independence; absence of a flagged approximate hit is not proof of no overlap.
