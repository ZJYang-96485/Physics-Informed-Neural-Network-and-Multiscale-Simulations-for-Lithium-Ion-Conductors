# FP-DeErr DFT-NEB reference: 154 Li- and Na-ion migration pathways

Archived at https://doi.org/10.6084/m9.figshare.33332610

This record contains one data file, `ion_migration_neb_reference.json.gz`, and this README.
It is the DFT-NEB reference used as the ion-migration benchmark in FP-DeErr. The benchmarking
code, the foundation-potential (FP) results, and the public leaderboard live in the FP-DeErr
repository at <https://github.com/mogroupumd/FP-DeErr>; the FP results are not deposited here
because they are re-derivable by running the FPs on the structures in this file.

| File | Compressed | Uncompressed |
|---|---|---|
| `ion_migration_neb_reference.json.gz` | 9.76 MiB | 67.8 MiB |

SHA-256 of the gzip file:
`7f73b8d3b1f8167c67393f35bf1eebeb5dce87f831a2377cfc1af74f1ce3012e`

SHA-256 after decompression:
`7d48d1b75033dedc013ec7b31bd9cc94604f7bbf3eb5528a8a87b6ebadac7a2c`

## Contents

154 Li- and Na-ion migration pathways spanning 106 structurally distinct materials. Each
pathway carries:

- the two **unrelaxed source endpoint structures**, used as the starting geometry for FP-NEB
  calculations, and
- the **finalized DFT-NEB path**: seven images per pathway (1,078 images in total), each carrying
  its structure, total energy and per-atom forces.

The two are separate inputs used by separate protocols and are never substituted for each other.

Structurally distinct materials were identified by matching the DFT-NEB endpoint structures with
pymatgen's `StructureMatcher` at its default tolerances (`ltol=0.2`, `stol=0.3`, `angle_tol=5`),
with primitive-cell reduction and volume scaling enabled. Two source entries are treated as the
same material when any of their endpoint structures match, which merges three pairs of the 109
source entries and requires no choice of representative structure. The count is unchanged whether
the DFT-relaxed initial, DFT-relaxed final, or unrelaxed source endpoints are used.

The pathways span a range of chemistries, including oxides (32.1%), sulfides (20.8%), halides
and multi-anion compounds, computed over the 106 distinct materials from the elemental
compositions of the deposited DFT endpoint structures.

### A note on `sum_formula`

`sum_formula` preserves the nominal composition reported for the source ICSD entry and may
contain partially occupied or minor dopant species that are absent from the modeled DFT
structure. Nine pathways across five ICSD entries are affected. The deposited `structure`
fields define the actual compositions used in the calculations and should be used for any
composition-based analysis.

## Provenance

The migration pathways were selected from the ion-migration dataset of Saravanan et al.,
derived from a high-throughput screening study of fast Li- and Na-ion conductors, available at
<https://doi.org/10.6084/m9.figshare.32221506> and licensed CC BY 4.0. The DFT-NEB reference
calculations in this file were performed in this work.

DFT was performed with the Vienna Ab initio Simulation Package (VASP) using the projector
augmented-wave (PAW) approach and the PBE generalized gradient approximation, with parameters
largely following the Materials Project input set: an energy cutoff of 520 eV, Gaussian smearing
with a width of 0.05 eV, and spin polarization. Hubbard U corrections were applied where
applicable using the Materials Project U values and the Dudarev scheme. For each pathway the two
endpoint structures were first relaxed at fixed cell shape and volume with convergence criteria
of 1x10^-6 eV (electronic) and 1x10^-4 eV (ionic) and a maximum of 1000 ionic steps. Five images
were then interpolated between the two endpoints, giving seven images in total, and the NEB
optimization used a force convergence criterion of 0.05 eV/Å and a maximum of 1000 NEB steps.

These settings are also recorded in the file's `dft_calculation_metadata` block.

## Schema

After decompression:

```python
reference_data = {
    "schema_version": "...",
    "component": "ion_migration_neb",
    "units": {"energy": "eV", "forces": "eV/angstrom"},
    "dft_calculation_metadata": {...},  # VASP / relaxation / NEB settings above
    "common_pathway_keys": [...],   # the 154 pathway keys
    "excluded_pathways": {...},     # informational only; not part of the active 154
    "pathways": {
        "<icsd_id>|<source_path_id>": {
            "identifiers": {"pathway_key": "...", "icsd_id": "...",
                            "source_path_id": "...", "sum_formula": "..."},
            "full_fp_neb_input": {
                "source_start_endpoint_structure": {...},   # unrelaxed
                "source_end_endpoint_structure": {...},     # unrelaxed
            },
            "endpoint_correspondence": {"orientation_relation": "direct | unresolved", ...},
            "dft_neb_reference": {
                "images": [
                    {
                        "image_index": 0,
                        "endpoint_role": "initial | intermediate | final",
                        "structure": {...},                  # pymatgen Structure.as_dict()
                        "energy_total_eV": ...,
                        "forces_eV_per_angstrom": [...],
                    },
                ],
            },
        },
    },
}
```

`endpoint_correspondence` is traceability metadata only. It is never read by the FP-NEB
workflow and does not affect whether a pathway's inputs are complete or runnable.

## Loading

```python
import gzip, json

with gzip.open("ion_migration_neb_reference.json.gz", "rt") as f:
    reference = json.load(f)

len(reference["pathways"])          # 154
sum(len(p["dft_neb_reference"]["images"]) for p in reference["pathways"].values())   # 1078
len({k.split("|")[0] for k in reference["pathways"]})                                # 109
```

The FP-DeErr loaders accept `.json` and `.json.gz` interchangeably (detected by extension); see
`Ion_migration_NEB/scripts/neb_analysis.py` in the repository.

## Citation

Please cite the FPBench paper, this record, and the source dataset of Saravanan et al.
