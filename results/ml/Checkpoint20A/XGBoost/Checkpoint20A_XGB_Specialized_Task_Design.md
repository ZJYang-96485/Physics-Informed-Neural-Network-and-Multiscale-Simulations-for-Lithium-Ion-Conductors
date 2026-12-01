# Checkpoint 20A-XGB — specialized task contracts

**Scope confirmed by the user:** prepare the next controlled training checkpoint. No new estimator is fitted, no hyperparameters are selected from new outer predictions, and no improvement is claimed. Existing CP19 scores are reproduced from saved predictions; new experiment rows are explicitly `planned_not_trained` with missing scores.

| Task | Source population | Inputs and validation | Permitted claim |
| --- | --- | --- | --- |
| XGB-Cathode | Original B61 paths /10 groups | Frozen12 plus separate endpoint blocks; original threefold/LOGO; nested inner grouping | Developmental prediction of known-path reported cathode DFT barriers |
| XGB-General | Original619-row source ledger;468 strict single-mover candidates before full broad feature generation | Separate ion-atomic-number contract for8 recovered ion species; full-corpus connected components | Broad DFT-literature task; no verified-cathode designation |
| XGB-LiNa |284 source Li/Na records;247 strict single-mover candidates before broad geometry generation | Explicit Li/Na input; source-component holdouts; subgroups reported after pooled fitting | Li/Na literature task, not a claim that all284 are cathodes |
| New-source staging |154 FP-DeErr DFT paths,109 Li /45 Na | Separate raw/derived targets and endpoint provenance; excluded from the above training contracts | Additional source records pending role, protocol, direction and overlap review |

All619 original source rows remain visible.151 fail the deliberately strict unique-displaced-site gate;37 of those have existing Li/Na identity and114 do not yet have independently verified mover identity in this audit. Multiple displaced coordinates can reflect relaxation, collective motion or correspondence issues; they are not proof of polluted labels. The broadened general feature generator is prepared but not executed;468/247 are mover-gate counts, not claims of fully featurized training samples.

## Cathode transfer is a different evaluation

The complete619-row graph contains80 conservative components. The component containing C01 has384 rows and touches seven original cathode groups (47 of61 primary paths). These connections use source papers, known host/full-composition blocking and exact serialized endpoint equality, plus preserved CP19 group edges. Formula-level edges conservatively block possible dependence; they do not establish phase or path identity. In the cathode-only induced population the original ten groups remain unchanged. The full-corpus graph is required when adding broad training data.

For each cathode holdout, exclude every overlapping path and the entire corresponding full-corpus component from General/LiNa training, then recompute training preprocessing and inner groups on the remainder. C01 LOGO leaves235 raw source records,129 passing the strict mover gate. Some other cathode groups require the same purge because they occupy the same global component. Do not call61 cathode rows plus619 source rows680 observations: the61 are already inside619.

The prepared transfer runner also refits the CP19 configuration on a matched, globally purged cathode-only training pool when available. Its scores cannot be copied from historical CP19 because the training population changes. Within the General task the Li/Na-only CP19 model is incompatible with Mg/Ca/etc.; its Na=0 code must never silently stand for all other ions.

## Database expansion and source correction

The versioned registry contains773 provenance-separated source-path records (619+154), before cross-source deduplication/harmonization. The new reference has1,078 finite DFT energy/force images and one source-documented excluded incomplete path, which remains outside the154 active rows. Two active paths have exact composition overlaps with old records; one has potential endpoint-structure correspondence. No exact path duplicate is established. StructureMatcher tolerances ltol0.2/stol0.3/angle5°, scaleFalse, primitive-cell normalization are screening criteria, not proof of path identity.

Forward=maxE−E0 and reverse=maxE−E6 are stored separately for the new source. Intermediate energies/geometry are used only for labels and integrity; no transition-state feature is extracted. Two source-to-DFT orientation relations are unresolved. All154 are quarantined from pooled training while conventions, source endpoint relaxation, role and protocol are checked. Original619 Em direction/KRA convention is not encoded, so automatic forward-label pooling is prohibited. No raw barrier is changed, no source formula discrepancy was found and no extra independent cathode framework count is claimed.

Source correction requires an attributable publication/path/structure verification and a record-level before/after reason. Preserve raw evidence, create a new curated version, and quarantine conflicts. Do not average the beta pair, overwrite source labels using model residuals, fill missing DFT settings or treat a source-paper mismatch as a formula-based match. The original619 and new154 raw files are archived with checksums under sources/.

The published neural-network study by [Devi et al. (2026)](https://doi.org/10.1038/s41524-026-01972-8) demonstrates feasibility and supplies a literature reference baseline. Its reported test MAE of 0.261 eV uses 619 mixed-chemistry paths and a different split; it is not a minimum error guaranteed on our cathode holdouts. A matched project benchmark requires the same eligible records, target definitions and connected-group splits. No neural model or IonPath-ALIGNN is implemented or assumed superior here.
