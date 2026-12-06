# Repository cleanup

The main project view now contains one concise [notebook](../battery_materials_project.ipynb) and a short [README](../README.md) pointing to the current Checkpoint 22N analysis.

## Removed

- Six superseded root notebooks covering the earlier baseline, highlights, appendix and checkpoint preparation.
- Fifteen old electrolyte-prototype figures, which no longer describe the current prediction target.
- The tracked macOS .DS_Store file.
- 28,906 disposable Python cache files, releasing 567,109,099 bytes (about 541 MiB).

## Retained and organized

- All source datasets, trained states, prediction tables, validation manifests and checkpoint reports.
- Both earlier cathode-data/synthesis context figures.
- Materials Project API initialization in the main notebook, without automatic requests or exposed keys.
- The existing Materials Project feature helper, moved unchanged from battery_features.py to [src/data/materials_project_features.py](../src/data/materials_project_features.py).
- The full executed Checkpoint 22N notebook, scientific figures and presentation PDF at their existing paths.
- Older source, geometry and encoder checkpoints needed for reproduction and provenance.

The ignore rules now cover credentials, environments and disposable runtime caches explicitly. Review CSVs, JSON evidence and figures are not hidden by blanket exclusions. Existing local MP download caches and draft prototype intake tables remain local and ignored.

The root overview was rebuilt from saved results and executed without training, network requests or physical calculations. Its old version remains in Git history. No historical checkpoint was rewritten to reflect the new layout.

[Cleanup manifest](cleanup_manifest.json) records exact removed paths/hashes and the pre-cleanup recovery commit. [Verification](cleanup_verification.json) records retained-file checks and overview execution. Nothing was committed, pushed or removed from Git history; these are local worktree changes.
