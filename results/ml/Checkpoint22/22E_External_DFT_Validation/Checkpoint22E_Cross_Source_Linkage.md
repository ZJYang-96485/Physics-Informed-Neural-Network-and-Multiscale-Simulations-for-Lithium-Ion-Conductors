# Checkpoint 22E — Cross-source structural linkage

All 154 FP source paths were screened against 867 exact LiTraj parents/1681 paths, 619 original literature endpoint pairs and 61 cathode identifiers. Additional parent/host checks use 468 reconstructable literature endpoint-union parents; missing-mover/relaxed-host parents are not invented. Results are retained in [the crosswalk](exact_cross_source_matching.csv).

Full species-preserving StructureMatcher checks permit primitive/supercell/lattice transformations with scale=False. Tight tolerances are ltol=stol=1e-5 and 0.001 degrees; conservative blocking uses 0.05/0.05/2 degrees. These tolerances are explicit screening definitions, not experimental phase certificates. Formula agreement only selects coordinate comparisons.

No exact LiTraj parent overlap was certified. Eleven FP paths have possible parent/host overlap and remain unresolved; 0 LiTraj groups were purged and 0 refits performed. This does not prove every other FP record is globally independent: source parent/edge provenance and unknown original publication dependencies remain qualifications.

There are 109 tight endpoint-union coordinate groups. Three approximate links reduce the conservative blocking count to 106: ICSD 127400/147920,27433/28381, and 48649/48650. Their provenance IDs and distinct labels remain separate. The numerical 106 agrees with the documented material count under this blocking definition; the authors' original equivalence rule is not recovered. Endpoint union is an overlap screen, not evidence of a synthesized pristine phase.

The 55 within-source parent-pair records identify 49 tight parent relations and 6 approximate relations. A shared parent does not establish a common path. Independent endpoint fits can use different transformations; none is promoted to a common mover/site/image/orientation certificate or duplicate DFT label.

No exact FP–BVSE preconditioner pair is verified. The 122421-row scalar source has no adequate FP endpoint/edge certificate. [BVSE audit](BVSE_external_pair_audit.csv) keeps Task C unavailable; no scalar is substituted by material/edge ID.
