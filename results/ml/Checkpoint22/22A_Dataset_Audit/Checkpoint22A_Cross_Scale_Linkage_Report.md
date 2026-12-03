# Checkpoint 22A — Cross-scale identity and schema

## Implemented architecture

`schema.sql` creates a populated SQLite registry with foreign keys enabled. `tables/` exports all14 tables, including the12 requested entity types plus `record_contexts` and `imaging_records`. Source-qualified `materials_phases` assertions prevent formula-based deduplication from becoming a false phase certificate.

`record_contexts` holds the original record ID, source, phase, specimen identifier when known, structural-equivalence group, processing, resolution, units, method, quality, uncertainty, temperature, SOC and exact source locator. `metadata_json` preserves additional source details and missingness evidence. SQL NULL means unreported or unverified, never zero. Structural arrays stay in original archives/JSON; the registry stores selectors and source hashes. `transport_labels` separately types targets and fidelity; 8,249 label rows are not8,249 independent cathode samples.

Electrode→particle→grain relationships are explicit foreign keys. Particle and grain tables are empty because neither individual segmentation identities nor indexed orientation arrays were verified. NLR's source table can populate electrodes/processing and49 reported or recipe-derived feature values without inventing particles. BIL sampleID is retained as a catalogue specimen assertion; it is weaker evidence than co-registered pixels or shared experimental atomic structure.

## Accepted and withheld relationships

| Relationship | Evidence | Permitted use |
|---|---|---|
| LiTraj DFT↔original paired BVSE | 1,681 source-path pairs with verified species/order/cell/mover/endpoints/periodic vector | Independent lower-fidelity input on the same edge; labels remain distinct |
| Equivalent LiTraj parents | Archived coordinates and existing species-aware matching | Validation blocking; not an experimental phase certificate |
| NLR source condition↔its image variant | Official designation and original URL/file | Electrode metadata plus that crop's geometry; not pixel alignment between variants |
| BIL sample↔selected scans | 8 explicit sample/scan catalogue links across6 samples | Multimodal candidate linkage; registration and scientific arrays still pending |
| Literature cathode↔LiTraj host candidates | 58 existing comparisons;1 host-coordinate correspondence | Retain leads;0 verified full vacancy/path matches; no label merging |
| New external images↔DFT transport records | No verified structural/specimen/path correspondence | **No cross-scale joins admitted** |

The one existing host-coordinate lead is Devi2025:77. Shared host geometry still lacks verified full vacancy configuration and migration path. The remaining composition-only leads are recorded with `merge_training_labels=0`. Every crosswalk has that flag zero; only the1,681 independently verified paired source paths have `paired_feature_use_eligible=1`. The database prohibits formula-only pairs from acquiring that eligibility and prohibits pooling labels through a crosswalk.

There is no verified direct DFT↔NLR/BIL/UCL/Wang transport link, no matched grain-boundary mobility data and no complete atomic→particle→electrode measurement tuple. Generic NMC or LCO names cannot bridge differing composition, lattice state, defect density, SOC, temperature or preparation route. The seven NLR cathodes are NMC532; they must not be matched to NMC811 grain data by the shared word“NMC”.

## Evidence needed to establish the bridge

1. **Atomic→grain:** phase/composition/SOC/defect state, a validated solid diffusion tensor or kinetic model, crystallographic coordinate convention and uncertainty. Grain boundaries require distinct chemistry/structure and transport parameters.
2. **Grain→particle:** individual grain labels and orientations registered to the particle shape, boundary connectivity, cracks, surface/interface conditions and lithiation state. Generated shape axes alone do not supply lattice orientations.
3. **Particle→electrode:** actual specimen/batch/particle provenance, particle-size population, AM/CBD/pore/contact segmentation and processing. Distinguish representative populations from the same physical particle.
4. **Electrode→response:** electrolyte composition/conductivity,T,saturation,loading/thickness,direction and electrochemical protocol/SOC. Solid-state cathodes additionally need SSE/contact/stack-pressure evidence; liquid pores cannot substitute for that network.

Cross-scale **simulation scenarios** may couple independently sourced parameters with declared assumptions. They must be labeled synthetic/conditional scenarios, not matched experimental training samples. CP22B should implement this distinction before solving anything.

See `sample_material_crosswalk.csv`, `tables/record_contexts.csv`, `quality_classification.csv` and `validate_schema.py` for auditable records and enforcement.
