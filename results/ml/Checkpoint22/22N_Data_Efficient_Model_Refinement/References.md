# References and source contracts

1. Devi, Butler & Sai Gautam (2026), [transfer learning for ionic migration barriers](https://doi.org/10.1038/s41524-026-01972-8). [Author-hosted article](https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2026.pdf), [SI](https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2026-si.pdf), [code/weights](https://github.com/sai-mat-group/predicting-migration-barriers).
2. Devi et al. (2025), [literature-derived barrier dataset](https://doi.org/10.1038/s41597-025-06196-x). [GitHub](https://github.com/sai-mat-group/migration-barrier-dataset), [Zenodo](https://doi.org/10.5281/zenodo.17240095). CC BY 4.0 data.
3. Devi, Butler & Sai Gautam (2024), [bulk multi-property pretraining](https://doi.org/10.1038/s41524-024-01486-1).
4. Li et al. (2023), [dataset redundancy and acquisition](https://doi.org/10.1038/s41467-023-42992-y). Motivates separate size, diversity and distribution-shift questions; its bulk-property results are not migration-task evidence.
5. [MatFold (2025)](https://doi.org/10.1039/D4DD00250D). Motivates progressively stricter chemical holdouts; our own manifests remain the authoritative split definitions.
6. Angelopoulos & Bates, [conformal prediction tutorial](https://arxiv.org/abs/2107.07511). Group-max scores here require exchangeable groups; chemical/source shift can violate this assumption.

Primary dataset provenance and exact source-member hashes are preserved in Checkpoints 21/22L/22M and referenced by the 22N dataset/embedding hashes. No newly collected external label was added to training. See [source inventory](external_source_inventory.json), [overlap audit](external_overlap_audit.csv), and [transfer investigation](Transfer_Learning_Investigation.md).
