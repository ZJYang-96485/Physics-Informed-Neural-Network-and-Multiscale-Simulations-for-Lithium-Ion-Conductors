# Published model audit

This is a source/weight audit and frozen-backbone reproduction. It does not reproduce the published barrier model's supervised fine-tuning or its reported test score.

## Verified code behavior

The exact source snapshots and SHA-256/Git-blob hashes are in `third_party_source_manifest.json`. Inspect the full `ALIGNN.forward`, `ALIGNN_ft.forward`, `Graph.atom_dgl_multigraph`, `StructureDataset` and training files in the accompanying `third_party/` tree.

| Component | Actual implementation |
|---|---|
| Bulk MPT | One periodic atomic graph plus its bond-angle line graph; 92 atomic inputs, 80 radial basis inputs, 40 angular basis inputs; hidden dimension256; four ALIGNN and four subsequent gated-GCN layers |
| Bulk pooling | Average all node embeddings to256 components; seven separate property heads, each256→128→128→1 with SiLU; exact source activation ordering retained |
| MODEL-3 | One graph/line-graph pair enters one shared backbone. The inspected raw five-image record represents the mobile ion at five positions as five nodes in one periodic graph, alongside a single host—not five independent graph encoders |
| MODEL-3 order | Standard graph pooling is invariant to atom-node reordering. No explicit ordered image index or sequence module appears in this forward pass; spatial positions encode a band but not an independent sequence axis |
| MODEL-4 | Two graph/line-graph pairs are processed with the same atom/edge/angle embeddings and convolution weights. Two separate trainable attention poolers produce256-component vectors; concatenation512→linear256→property head |
| Weight transfer | Named backbone modules are copied into the new model, with new regression heads. The MODEL-3 exported script resets the optimizer to `group_decay(model_new)` before training; its earlier unused optimizer for `model` is not evidence that the wrong network was trained |
| Split implementation | Exported training script takes sequential 90/10 train/validation slices,500 epochs, final learning rate1e−4 and batch128. These settings are not our source/framework-held-out protocol |

The small read-only schema audit inspected60 published test records without importing them into training. Its first MgHo₂S₄ record has59 nodes, while the linked original endpoint has55: five moving-ion positions replace one endpoint ion. `published_data_schema_audit.json` records the example and URL. This observation supports the packing interpretation; the preprocessing that generated every published band was not recovered, so exact full-data band reconstruction is not claimed.

## Attention means what the code computes

For node matrix H∈R^(N×256), the MODEL-4 code applies ReLU projections Q,K,V, forms S=tanh(KQᵀ), and weights a=softmax(S·1) over nodes. The graph vector is LayerNorm(mean(H)+Dropout(a)ᵀV). The stored `num_heads` parameter does not split Q/K/V into explicit multiple heads in this forward pass. Separate initial/final poolers are used. Generic attention is therefore published prior work, not our novelty.

## Weight and environment evidence

`weight_compatibility.json` verifies all319 tensor entries,4,373,255 model parameters, seven heads and strict loading with zero missing/unexpected keys. The checkpoint is the bulk multi-property model, not a migration-barrier-fine-tuned checkpoint. The original compressed bytes and separately exported tensor-only state have recorded SHA-256 hashes. A restricted unpickler maps optimizer/scheduler objects to inert containers; subsequent inference uses `weights_only=True`.

The repository lists band gap, shear modulus, formation energy, phonon, dielectric, piezoelectric and experimental-band-gap pretraining tasks. Exact output-head ordering and output normalization were not independently established for this binary. Its seven raw property outputs are diagnostic only; neither those values nor their alleged physical units enter barrier regression. The shared256-dimensional representation is extracted before the heads.

The author README requests Python3.9 and labels ALIGNN2023.04.07, whereas its vendored source declares2023.06.20. We preserve that source and use a tested isolated Python3.11/Torch2.2.1/DGL1.1.3/NumPy1.26.4 CPU environment; no PyPI ALIGNN substitute is installed. Optional pymatgen remains in the main geometry environment. No CUDA or MPS device is available. Parameter storage is about17.5MB; graph/line-graph activations dominate memory, so structures are processed individually without gradients.

## Attribution and literature

- Choudhary & DeCost, [ALIGNN foundation](https://doi.org/10.1038/s41524-021-00650-1): atom/bond/angle message passing.
- Devi, Butler & Sai Gautam, [MPT pretraining](https://arxiv.org/abs/2406.13142), published [DOI](https://doi.org/10.1038/s41524-024-01486-1): motivates frozen transfer from several bulk-property tasks.
- [Migration-barrier study](https://doi.org/10.1038/s41524-026-01972-8), [author code](https://github.com/sai-mat-group/predicting-migration-barriers): MODEL-3/4 foundations. Its reported MAE0.261±0.034eV concerns a different population and splitting procedure; it is not a promised minimum for our cathode holdouts.
- [Bulk author code and weight](https://github.com/sai-mat-group/transfer-learning-material-properties): MIT license retained; NIST foundation license is separately retained. Published score context was available through the primary-paper search extract; full publisher/PMC pages intermittently returned access challenges. Architecture claims above are independently grounded in inspected source.

Bulk pretraining may have seen some held-out structures. We avoid barrier-label leakage but cannot claim that every test crystal is unseen to the pretrained encoder without its original structure-level training manifest.
