"""Write the CP22A review documents from verified local audit outputs."""
from pathlib import Path
import json
import pandas as pd
OUT=Path(__file__).resolve().parent

def write(name,text):(OUT/name).write_text(text.strip()+'\n')

def main():
    s=json.loads((OUT/'audit_summary.json').read_text());sources=pd.read_csv(OUT/'tables/source_registry.csv');sources.to_csv(OUT/'source_inventory.csv',index=False)
    tables=s['relational_table_counts'];table='\n'.join('| '+k+' | '+str(v)+' |' for k,v in tables.items())
    write('Checkpoint22A_Executive_Report.md',f'''
# Checkpoint 22A — Executive report

**Decision: proceed to a bounded Checkpoint 22B physics-feasibility study; do not begin an integrated multiscale ML model.** The repository has useful atomic-scale supervision and a verified electrode-geometry starting point, but **zero newly verified atomic–particle–electrode transport tuples**. No model or physical simulation was run in this checkpoint.

## What the audit established

| Evidence | Verified scope | Practical meaning |
|---|---:|---|
| LiTraj DFT | 1,681 paths; 867 material IDs; 826 coordinate blocking groups | Useful source-domain energy-range prediction; not automatically cathodes or mobility labels |
| Current literature cathode cohort | 61 paths: 28 Li, 33 Na; 23 framework groups, 12 papers, 4 conservative components | Small effective sample size; preserve exploratory status |
| BVSE known-parent audit | 14,525 checked source frames on known parents | Reuse representation evidence; not 14,525 complete optimized paths |
| Experimental conductivity inventory | 906 rows; 159 verified structure-training pairs | Mainly solid-electrolyte controls; no accepted direct cathode conductivity labels |
| NLR electrode library | 7 NMC532 conditions; 2 representative volumes downloaded and every frame checked | Best near-term electrode geometry source; reconstructed CBD must be explicit |
| BIL EBSD | Requested dataset14 is raw slice14, 1,706,587,959 bytes | Indexing and registration still required; no numeric 3D orientation map acquired |
| CP17–18 physics preparation | 7 candidate reports; 0 qualified material-mobility labels | Reuse existing tested physics tools; geometry networks alone lack accepted rates |

The historical 71-path cathode selection and 284-path Li/Na leads remain intact. The current 61-path cohort is nested within the 619 original literature records, rather than a separate set of new measurements. The 1,681 paired BVSE preconditioner values differ from the separate BVSE122k values for **all** shared records at 1e−8 eV tolerance; those scalars remain separate.

## New source investigation

- **Ready after preprocessing:** [NLR NMC532 electrode images](https://www.nlr.gov/transportation/battery-microstructure-library-data). The source resolves active material versus pore-plus-CBD; the three-phase CBD is numerically reconstructed. Seven conditions represent one chemistry and four loading-designation families.
- **Requires source recovery:** [virtual NMC811 particles](https://www.nature.com/articles/s43246-024-00728-5). The paper is available, but its advertised DOE geometry landing page and metadata endpoint returned 404 during this audit. Morphological radial alignment does not establish crystallographic texture.
- **Requires indexing:** [BIL raw EBSD slice14](https://zenodo.org/records/17944360). The small processed 2D representative inspected contains six rendered images, not Euler/quaternion arrays; it does not solve the orientation-data gap.
- **Requires actual case access:** [1,200 synthetic LCO cases](https://doi.org/10.1016/j.jpowsour.2026.240694). The reported target is pore transport. Zero case geometries, generation tables or output labels were obtained; published correlation scores do not establish independent generalization.
- **Selective future acquisitions:** [UCL pristine/charged NMC811 tomography](https://doi.org/10.5522/04/22120061.v1) and [EBSD strain source data](https://doi.org/10.6084/m9.figshare.30879488.v1). Persistent file lists and licenses are verified; large scientific files were not downloaded.

## What was implemented

The populated SQLite registry has 14 related tables, source-qualified identifiers, enforced foreign keys, explicit quantity/fidelity fields and CSV exports. Empty particle and grain tables deliberately reflect the absence of verified individual segmentations or indexed grain records. Counts in the registry include provenance and fidelity views, **not a single pool of independent training samples**.

All audit results are documented in the executed `Checkpoint22A_Dataset_Audit.ipynb`. Source bytes, checksums, failed acquisition outcomes, schema, tests and a reproducible offline rebuild are supplied. Earlier checkpoints and source data are preserved; execution timing and final test results are in `execution_summary.json`.

Next: specify separate atomic/particle/pore transport contracts, choose one defensible pilot at each scale, and expose missing parameters before running calculations. See [the go/no-go handoff](Checkpoint22A_Go_NoGo_Decision.md). Stop at 22A for review.
''')
    write('Checkpoint22A_Dataset_Inventory.md',f'''
# Checkpoint 22A — Dataset inventory

## Repository and preservation

Baseline HEAD: `f8e71fb3889a1b376f72875d576dffd2fa6ff8f3` (Checkpoint21). The tree was clean before this checkpoint. All 433 files in the CP21 artifact manifest passed their existing checksums. The preservation baseline also hashes tracked files and physical raw/processed data, including ignored local data.

`data/raw/` holds original MP/OBELiX/conductivity exports, source archives, five selected UMA trajectories and cathode electrochemical Parquets. `data/processed/` contains reusable label inventories, structure matches and quality/evidence tables. `results/eda/` and `results/ml/` preserve historical checkpoints, scripts, predictions and reports. `src/transport/` contains the reusable CP17–18 physical and numerical infrastructure. Existing notebooks remain untouched; this checkpoint has its own audit notebook.

The read-only census parsed 538 CSV files: 65 under `data/`, 473 under `results/`. The sole parse error is the historical empty `Checkpoint20B/XGBoost/format_history_v1/fit_warnings.csv`; it is an empty warning log. Full paths, row/column counts, column lists, sizes and hashes are in `repository_csv_inventory.csv`. Model predictions, fold outputs and copied snapshots are not counted as additional observations. `existing_parquet_inventory.csv` covers six raw Parquets, including two historical electrolyte/control exports; neither is newly verified cathode transport data.

## Main scientific populations

| Local file or group | Count | Information / scope |
|---|---:|---|
| `Checkpoint21/Data/LiTraj_Path_Manifest.csv` | 1,681 × 39 | Li-only DFT profiles, paired original BVSE profiles, geometry provenance and group IDs |
| `Checkpoint21/Data/LiTraj_Structure_Manifest.csv` | 867 × 15 | Exact archived parent references; 826 coordinate blocking groups |
| `Checkpoint21/Data/BVSE_Known_Parent_Supercell_Audit_v1.csv` | 14,525 × 20 | Species/coordinates/integer-cell/centroid checks; no complete optimized paths |
| `data/processed/litraj_bvel13k_index.csv` | 12,807 × 6 | Crystal-level 1D/2D/3D percolation thresholds, separate from hop targets |
| `Checkpoint20A/XGBoost/sources/devi2025_original_619.json` | 619 records | Original multi-ion literature DFT collection with initial/final coordinates and references |
| `data/processed/cathode_migration_barrier_leads.csv` | 284 × 23 | 175 Li/109 Na historical leads; 71 title-cathode,54 electrolyte,159 unresolved |
| `Checkpoint21/Data/Cathode_Physics_Features_v1.csv` | 61 paths | Current gated cathode cohort: 28 Li/33 Na; preserve original targets/provenance |
| `data/processed/experimental_conductivity_quality_audit.csv` | 906 × 44 | 449 OBELiX training,169 Caltech,288 Laskowski provisional records |
| `data/processed/obelix_conductivity_clean.csv` | 562 × 37 | Cleaned all-split view; not additional to original599/training449 |
| `data/processed/obelix_structure_manifest.csv` | 599 × 55 | CIF provenance, occupancy, metadata and split checks |
| `data/processed/mp_li_na_insertion_electrode_summary.csv` | 3,190 × 19 | 2,774 Li/416 Na computed electrode documents; voltage/capacity/stability |
| `data/processed/cathode_mp_design_pool_eda.csv` | 979 × 41 | Computed cathode design pool; phase/role proof varies |
| `data/processed/cathode_synthesis_recipe_evidence.csv` | 406 × 20 | Formula/paper leads with heating/precursors/atmosphere text; no verified route labels |
| `data/raw/computational_transport/UMA_NEB_energy.csv` | 22,365 × 2 | 3,195 UMA paths, seven energies each; five representative local trajectories only |
| `data/raw/experimental_cathode_transport/*parquet` | 2,953,381 time rows + 5,184 EIS rows | One NMC831205 composition/campaign; repeated samples in time are not independent materials |
| `results/ml/checkpoint18_complete_network_registry.csv` | 7,636 rows | Geometry/network coverage records across choices, not accepted rate observations |

Paths beginning `Checkpoint21/` or `Checkpoint20A/` above are relative to `results/ml/`. Physical counts supersede old README statements about files that were later acquired. The 122,421-row BVSE archive/11,290 literal parent IDs is auxiliary, with only the 14,525 known-parent source inputs geometrically harmonized; 10,423 literal IDs outside the DFT parent set remain unharmonized. The publication's 876-versus-distribution867 material discrepancy remains unresolved.

## Relational implementation

| Table | Rows |
|---|---:|
{table}

`materials_phases` rows are source-qualified phase assertions, not certified unique materials across sources. The 3,981 path records comprise 619 literature records plus 1,681 DFT and 1,681 paired BVSE records. The 8,249 label rows comprise distinct quantities/fidelities for these paths plus the 906 experimental controls; multiple labels on one path are not independent samples. Atomic arrays remain in original archives/JSON and are referenced without copying them into the database.

`source_inventory.csv`, `dataset_coverage_matrix.csv`, `external_file_inventory.csv`, `BIL_scan_inventory.csv`, `NLR_image_file_manifest.csv` and `tables/` supply machine-readable detail. The normalized BIL registry selects eight useful scans across six catalogue sample IDs; the complete 128-scan/74-sample original catalogue remains available. This is selective metadata integration, not ingestion of 128 scientific image volumes.

Original references include [LiTraj](https://doi.org/10.1038/s41524-025-01571-z), [Devi et al.](https://doi.org/10.1038/s41597-025-06196-x), [OBELiX](https://doi.org/10.1039/D5DD00441A), [CaltechDATA](https://doi.org/10.22002/23mvv-6gk43), [Laskowski supplement](https://authors.library.caltech.edu/records/64j4e-7fx68), [synthesis recipes](https://doi.org/10.1038/s41597-019-0224-1) and [UMA data](https://doi.org/10.6084/m9.figshare.32221506). Each original literature reference remains attached to its source record. Historical source licenses are inherited, not re-certified or replaced by a repository-wide license here.
''')
    write('Checkpoint22A_Microstructure_Dataset_Review.md','''
# Checkpoint 22A — Microstructure source review

## A. Virtual NMC811 grain/particle architecture

[Fuchs et al., Communications Materials6,4 (2025)](https://www.nature.com/articles/s43246-024-00728-5) combines experimentally informed particle shells with stochastic internal grain geometry. This is a generated 3D library informed by experimental measurements, rather than independent 3D measurements of every generated particle.

The paper was downloaded successfully. Its [advertised geometry library](https://batterydata.energy.gov/dataset/nmc811-3d-particle-grain-geometries-virtual-library) and CKAN metadata request both returned404 on December2,2026. No geometry count, file format, per-particle metadata, random seeds or dataset license could be verified from actual files. The paper explicitly permits reasonable author requests for its study data; request the geometry files, calibration data, segmentation labels, parameters/seeds and license. Do not assume the paper's CC BY license automatically covers an unavailable geometry archive.

The model's radial morphological orientation is the shape-axis direction relative to a particle center. It must not become a c-axis direction or GB misorientation descriptor. Simulated grain geometry can support shape/size/GB-area analysis after acquisition, but particle transport still needs lattice orientation, solid transport tensors and boundary/interface conditions.

## B. NLR electrode library: most practical starting point

The [official library](https://www.nlr.gov/transportation/battery-microstructure-library-data) has seven **Toda NMC532** cathode conditions: three calendered/uncalendered loading pairs and a fourth calendered loading. Micrometer coating thickness, areal loading and recipe-derived pore/AM/CBD fractions are recorded in `NLR_cathode_conditions.csv`. Source voxel spacing is398nm isotropic. Graphite anodes are outside this cathode population.

Active material and the combined pore-plus-CBD domain are segmented from tomography. The three-phase volumes add a **numerically reconstructed CBD**, with alternative interfacial arrangements at omega0.01 and0.99. Black/pore-plus-CBD must not be labeled pure pore. Recipe fractions are not direct image measurements. Different file variants have different crop dimensions and are not automatically registered. The underlying [2018 study](https://doi.org/10.1149/2.0731814jes) discusses multiple tortuosity-estimation methods; no source-matched numerical transport table was extracted here.

Two `1-UNCAL` TIFFs were acquired, retaining original bytes and complete NLR data/software notice. The binary TIFF is613×581×367 in x,y,z; the three-phase TIFF is252³. Every367+252 image frame was decoded; observed labels were exactly0/1 and0/1/2 respectively. Physical spans agree with the page after rounding. Embedded72dpi is display metadata and is **not** a physical calibration. Total stored TIFF bytes:16,112,558. This verifies format/labels, not segmentation accuracy, saturation or pore transport.

Reuse requires retaining the entire [NLR notice](https://www.nlr.gov/disclaimer) and crediting DOE/NLR/ALLIANCE; no CC/public-domain assertion is made. Next preprocessing: inspect representative-volume adequacy, compare segmentation/CBD choices, define direction and boundary conditions, then quantify uncertainty due to unresolved pores. No grain orientations can be obtained from these absorption-CT segmentations alone.

## C. Battery Imaging Library and the dataset14 ambiguity

The [official BIL catalogue](https://github.com/antonyvam/BatteryImagingLibrary/blob/main/frontend/src/assets/data.json) contains128 scans and74 sample IDs. Its [publication](https://doi.org/10.1039/d6dd00321d), catalogue source, README and MIT code license are referenced separately from individual dataset licenses.

**BIL gallery scanID14 is3D EDS, not EBSD.** The requested [Zenodo EBSD Dataset14](https://zenodo.org/records/17944360) contains `3D_EBSD_CathodeParticle_RawPatterns_Slice 14.zip`,1,706,587,959 bytes, MD5`ae48aec5eddc429683beb1b52c7a7158`. It belongs to gallery scan98/sample52, pristine polycrystalline NMC811. Catalogue resolution is0.1µm and nominal scan dimensions512×512×100. There are100 raw-record links, not100 already indexed grain maps. The first linked record18556042 is also a large raw slice88 archive, not a small general orientation file.

The API verifies CC BY4.0 for the checked Zenodo records and separately preserves their academic/educational-purpose and commercial-discussion note. Metadata says publishedDecember15,2025 but record creationFebruary9,2026; this is a source metadata discrepancy, not a basis for scientific re-dating. The full raw3D dataset was not downloaded.

For feasibility, the smaller [processed2D EBSD record](https://zenodo.org/records/18037703) was checked. The catalogue link18037702 resolves to version18037703. Its2,321,863-byte area2 archive passed the original MD5. Archive listing shows six files: band contrast PNG/TIFF, FSD image, and X/Y/Z IPF colour PNGs. **No numeric Euler, quaternion, phase or indexing-confidence arrays are present in this representative.** Colour rendering cannot recover a unique quantitative orientation field. Area1 remains uninspected; do not generalize the area2 finding to every BIL file.

Practical grain-orientation requirements: acquire indexed data if authors can supply it; otherwise obtain selected raw patterns plus detector geometry/pattern center, phase/lattice/symmetry model, scan grid, confidence masks and orientation convention. Validate indexing on a small2D region before reconstructing3D. Slice alignment, FIB distortion and grain tracking must be checked before GB areas/connectivity or misorientation are credible. Existing BIL tutorials cover other tomography modalities, not a demonstrated complete EBSD indexing pipeline. This is a substantial preprocessing task, not ready grain-level supervision.

## D. Reported1,200 LCO synthetic microstructures

[Zhang et al., Journal of Power Sources689,240694 (2026)](https://doi.org/10.1016/j.jpowsour.2026.240694) reports pluri-Gaussian AM/pore/CBD geometries and random-walk evaluation over1,200 cases. Their controlled porosity, AM characteristic length and CBD scale/fraction are useful proposed design variables. The target is **pore-scale effective diffusion/tortuosity**, not solid-particle chemical or charge diffusion.

Crossref bibliographic metadata was obtained. Direct publisher retrieval returned403; the cached primary publisher abstract was inspected. Actual case files, generation parameter table, random-walk outputs, seeds, BC conventions and dataset license remain unverified. Crossref text-mining/publisher policies do not establish a geometry-data license. Zero cases were ingested. Acquisition requires an explicit repository or author-supplied files and those definitions; do not assert data are permanently unavailable or claim a confirmed author-request policy. The reported correlation R² up to0.995 is not independent source/generator-family generalization evidence.

## E. Selective sources worth pursuing

| Source | Original observation | Verified availability | Unresolved prerequisite |
|---|---|---|---|
| [UCL NMC8114D tomography](https://doi.org/10.5522/04/22120061.v1) / [study](https://doi.org/10.1039/D3TA03057A) | Pristine/charged sequential particle cracking | CC BY4.0; two TIFFs totaling830,358,194 bytes; filenames and MD5s recorded | Selective download, physical calibration, registration, specimen/voltage history and crack segmentation; no lattice orientation or diffusion label |
| [Wang et al. strain EBSD](https://doi.org/10.1038/s41467-025-68166-6) / [source data](https://doi.org/10.6084/m9.figshare.30879488.v1) | LCO/Ni-rich cathode orientation/strain across cycling states | CC BY4.0;425,979,433-byte source XLSX and3,568,917,716-byte EBSD ZIP listed | Verify actual indexed formats, source arrays and sample/region/cycle pairing before acquisition; GITT remains chemical-diffusion context |
| BIL selected multimodal samples | Cathode EBSD,EDS and diffraction imaging | Catalogue sample namespace joins modalities | Numeric arrays and same-region registration still require per-record verification |

These are prioritized for specific missing physics. Li/Na metal EBSD datasets concern anodes, and generic solid-electrolyte tomography is outside the selected liquid-electrolyte cathode domain; they are not ingested simply to increase row counts. No source here currently supplies a verified grain-boundary transport coefficient or an atomistically matched particle-diffusion tensor.
''')
    write('Checkpoint22A_Transport_Data_Quality_Report.md','''
# Checkpoint 22A — Transport data quality

## Physical quantities and reuse

`transport_quantity_registry.csv` defines separate types for profile energy range, directional rate, tracer diffusion, collective charge diffusion, chemical diffusion, particle effective diffusion, pore effective diffusion and electrode ionic conductivity. No barrier-to-conductivity conversion was performed. Existing `src/transport/checkpoint18_transport_ontology.py` already implements evidence-gated conversions; reuse it rather than relaxing its phase/SOC/T/carrier requirements.

**LiTraj:** All1,681 path IDs and labels are retained. The original target is max(all archived image energies)−min(all image energies). In262 profiles the minimum is internal, so this range is not generally a forward equilibrium activation barrier. CP21's directional profile differences remain separately typed; they are not finite-temperature free-energy barriers or accepted KMC rates. The867 distributed parent IDs map to826 coordinate blocking groups. Neither ID equality nor StructureMatcher membership establishes experimental cathode phase identity. The publication/distribution876-versus867 discrepancy remains unresolved.

The1,681 paired BVSE preconditioners have verified source geometry and endpoint correspondence. The separate122,421-row BVSE dataset has different scalar ranges for every shared path at1e−8 eV tolerance. Its14,525 known-parent frames passed integer-supercell/species/coordinate/coset/centroid checks, but **all14,525 are source inputs, not complete optimized paths**. Do not relabel those as DFT or substitute their scalar labels. The12,807 BVEL rows describe crystal percolation thresholds, not individual hops. Primary provenance: [LiTraj](https://doi.org/10.1038/s41524-025-01571-z), original local archives and CP21 manifests.

**Literature cathode barriers:** The original619 records and historical284 Li/Na leads are preserved. Classification of the284 is71 title-cathode,54 electrolyte-evidence,159 unresolved; the current strict61 cohort has28Li/33Na,23 coordinate framework groups,12 papers and4 conservative components. These61 retain heterogeneous DFT settings, vacancy concentrations and uncertain pre-target endpoint availability. Source coordinates are useful; coordinates obtained from the same target relaxation are not automatically candidate-time independent. Do not present the71 historical paths and61 current paths as132 measurements. [Original collection](https://doi.org/10.1038/s41597-025-06196-x).

**CP17–18:** The seven candidate reports contain zero qualified real-material charge-mobility labels. The full geometric network registry has7,636 rows across graph/cutoff choices. A source-cell configuration graph has56 states/736 candidate events,8 directional source references, but no accepted free energies/rates. Synthetic KMC, analytic reference and finite-time tests validate tools; their outputs must not become real material labels. Pmn21 Li2MnSiO4/mp-559240 remains a phase-verified cathode preparation pilot, while Pa-3 Li2CaSi2N4/mp-1199122 is a non-cathode methodology backup. Neither has a qualified mobility target.

**Other computation:** UMA's22,365 image energies represent3,195 seven-image MLIP paths. Five selected Li/Na trajectories have35 local structures and separately audited descriptor geometry. CP10's five-record crosswalk does not certify a DFT path match; no direct DFT training expansion follows. The supplementary descriptor-table3217-versus3195 raw-path discrepancy remains a source reconciliation issue. CHGNet/Lian's20,320 paths remain reported/metadata-audited, not an ingested population. No cathode-specific MD/AIMD transport-label dataset or completed microstructure-to-transport campaign was found among project scientific data. Packaged software MD test fixtures are not project simulations.

## Experimental inventory: useful controls, wrong direct cathode target

| Source | Inventory rows | Verified structure-training rows | Measurement method present | Uncertainty present |
|---|---:|---:|---:|---:|
| OBELiX official training |449|159|0|0|
| Caltech provisional |169|0|0|0|
| Laskowski provisional |288|0|0|0|

The906 rows are not all ready for supervised learning. OBELiX's562 cleaned all-split rows and599 originals are overlapping views, not additional labels. Of the449 training labels,290 are composition-only for the current structure task. The external457 remain ineligible for current training;169 Caltech records have original-paper DOI identifiers, while288 Laskowski references still need original-reference resolution. A compilation DOI does not identify every underlying measurement. The normalized tables provide no per-record measured temperature; “room temperature” is not assigned an invented exact298K value.

There are45 repeated nominal OBELiX formula/spacegroup groups;16 span more than1dex and6 more than2dex. Those are review flags, not proof of conflicting same-specimen measurements: processing, phase, method and temperature may differ. Partial occupancy is flagged in126 structured-training rows; do not round occupancies or claim ordered structures. Earlier prototype use has exposed the official test domain, so future promotion needs fresh untouched source/specimen groups. Sources: [OBELiX](https://doi.org/10.1039/D5DD00441A), [CaltechDATA](https://doi.org/10.22002/23mvv-6gk43), [Laskowski supplement](https://authors.library.caltech.edu/records/64j4e-7fx68).

The current repository accepts **zero direct experimental cathode ionic-conductivity labels**. These electrolyte compilations support provenance/occupancy/missingness tooling and domain controls, not an electrode/cathode conductivity head. S/cm is retained explicitly; multiplying by100 changes to S/m but cannot change the physical quantity or material role.

## Cathode electrochemical evidence

The existing [NMC831205 GITT+EIS collection](https://doi.org/10.5281/zenodo.15537285) has2,953,381 raw time points across charge/discharge. The [companion EIS source](https://doi.org/10.5281/zenodo.15537281) contributes5,184 impedance rows/72 spectra. Header/row counts were checked from the four local Parquets. These are one composition/campaign, not millions of independent material labels. Nominal25°C and measured time-series T columns are available, but phase/particle geometry and spectrum-to-SOC pairing are not established. No diffusivity was extracted. GITT-only15537295 remains a separately recorded protocol lead, not an extra acquired dataset here.

Future GITT analysis must verify pulse/current/voltage conventions, relaxation/equilibrium, active area/particle length and thermodynamic/phase assumptions. Its chemical diffusion cannot replace collective charge diffusion without independently supported thermodynamic and electronic/ambipolar conditions. EIS requires a justified equivalent-circuit or diffusion model and uncertainty; an impedance spectrum is not itself an ionic-conductivity label.

## Quality conclusions

`missingness_quality_audit.csv` and `quality_findings.csv` preserve missing/ambiguous evidence without discarding records. Main limitations are source dependence, Li-only coverage in the larger DFT cohort, incomplete rates/prefactors/SOC, absent matched microstructure and sparse protocol/uncertainty data. New electrode images improve geometric coverage, not transport supervision. Original source values and all unfavorable earlier results remain unchanged.
''')
    write('Checkpoint22A_Cross_Scale_Linkage_Report.md','''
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
''')
    write('Checkpoint22A_Generalization_Readiness_Report.md','''
# Checkpoint 22A — Quality and generalization readiness

## Effective sample size and physical coverage

The larger DFT cohort contains1,681 Li-only paths on867 IDs/826 coordinate blocking groups. It can assess source-domain path energy-range generalization, but cannot establish Na transfer, cathode specificity, grain-boundary transport or electrode rate performance. Paired BVSE/DFT views and known-parent BVSE source frames must share the same outer validation group. They do not add independent parents.

The current61 literature cathode paths contain28Li and33Na,23 verified framework groups and12 papers. Conservatively connecting shared framework and source dependencies leaves only4 components; historical10group validation alone is weaker evidence. The largest historical component has32/61 paths (52.5%). More paths in that same framework/paper improve mechanism coverage but do not supply new chemistry-level replication. Prioritize new independently verified families and sources rather than counting repeated paths as new materials.

The seven NLR conditions are one chemistry/four loading-designation families. Multiple crops, omega variants and calendered/uncalendered counterparts are correlated. BIL's128 scans are multimodal catalogue records across74 sample IDs, not128 independent cathode specimens with transport labels. UCL pristine/charged scans and repeated EBSD cycling states must remain grouped by specimen/campaign. Synthetic cases share generator/calibration/template assumptions;1,200 simulations do not imply1,200 independent experimental systems.

## Proposed future validation

| Question | Required holdout/blocking | Present limit |
|---|---|---|
| Unseen composition | composition families plus all equivalent structures and fidelities | LiTraj is Li-only and shares source protocol |
| Unseen framework | exact/equivalent parent groups; conservative framework-paper union for cathodes | Cathode strict effective count4 |
| Unseen particle architecture | entire particle and parent specimen/volume/time series; synthetic root families | No acquired indexed particle D labels |
| Unseen electrode | original electrode/loading family, all crops and reconstructions | NLR only one chemistry; exact pair-specimen continuity not verified |
| Unseen processing | leave condition/regime out with independent specimen replicates | Calendering pressure/speed/thermal history missing |
| Unseen source | original paper/facility/processing pipeline held out, including overlapping structures | Target methods and image resolution differ |

Never split patches or neighboring slices randomly. Never use material/source/sample IDs, review flags or evidence classifications as predictors. Fit normalization, imputation, PCA and feature selection inside training groups; do not transfer embeddings/pretraining observations from held-out equivalent parents. Keep existing official/source split replication separate from the stronger grouped analysis. Reused test domains cannot select a promoted model.

## Feature reuse and missingness

`feature_availability_registry.csv` preserves221 CP21 registry entries (220 physical quantities plus the independent lower-fidelity scalar), their units/input stages/leakage classes and availability. This does not mean every quantity was selected or is valid for every candidate; existing frozen model blocks have their own membership. CP18's85-entry mobility registry and target contract remain the authority for prospective mobility features. Existing atomistic endpoint/Voronoi/clearance features cannot capture CBD distribution, particle cracks or crystallographic texture by themselves.

`microstructure_feature_registry.csv` classifies22 proposed quantities into existing/reusable, interpretation correction, source-available, image processing, simulation-required and unsupported. No large feature matrix was fabricated. The important correction is to classify NLR CBD as reconstructed. Crucial missingness includes numeric orientations/confidence, true pore/CBD resolution, grain-boundary parameters, particle solid diffusion tensors, matched T/SOC/saturation and experimental uncertainties.

Source-qualified phases are retained even where formulas repeat. Formula/spacegroup repetitions or variation greater than1dex flag original-paper review, not automatic deletion. Resolution harmonization must retain native scale and segmentation uncertainty; downsampling does not recover missing subvoxel pores. Experimental imaging, image-processed segmentation, reconstructed CBD and fully synthetic geometries have separate evidence classes. The source registry records permissions and unavailable files rather than assuming all published populations were acquired.

## Practical development choice

Retain current models as bounded atomic baselines. Improve identity, independent framework coverage, physical target contracts and one small matched microstructure pipeline before adding model complexity. Compare geometry/preprocessing and physical sensitivity against independent measurements before making a new prediction head. A voxel CNN/GNN/transformer cannot supply missing orientation, prefactors, thermodynamics or electrode labels.

**Readiness:** source-domain atomic range prediction ready within existing protocol; structural/electrode geometry preprocessing feasible; integrated multiscale transport prediction not ready. No new scores or generalized design rankings are reported.
''')
    write('Checkpoint22A_Go_NoGo_Decision.md','''
# Checkpoint 22A — Decision and Checkpoint22B handoff

**GO:** a small, evidence-gated multiscale physics framework using existing tools and one pilot at a time. **NO-GO:** end-to-end cathode transport ML, full BVSE pretraining, new neural architectures, automatic atomic/image joins or a synthesis-qualified material ranking. This checkpoint ends here for review.

## Answers to the ten assessment questions

1. **Reliable immediately?** The verified LiTraj1,681-path source-domain energy-range cohort, paired original BVSE inputs, original source references, current61-path exploratory cathode cohort and existing numerical tools can be reused within their stated scope. MP voltage/capacity/stability and NLR reported coating/loading metadata are useful separate evidence. Electrolyte conductivity controls require the existing quality gates; they are not cathode labels.
2. **Genuine multiscale microstructure?** NLR supplies experimental electrode skeletons with reconstructed CBD; BIL supplies raw experimental EBSD patterns but no acquired numeric3D grain map; UCL offers experimental particle cracking stacks. Fuchs supplies experimentally informed **synthetic** particle/grain geometry if its files are recovered. Wang's EBSD source is promising for cycling-dependent lattice information after file verification.
3. **Experimental versus generated?** EBSD patterns and CT intensities are observations; segmentations are image-processed products; NLR CBD is computational reconstruction. Fuchs and the reported1,200 LCO cases are generated geometries; the latter transport labels are random-walk simulations. These evidence classes remain separate.
4. **What can link to current atomistic transport?** Existing1,681 DFT↔paired BVSE paths have verified correspondence. Existing58 cathode/LiTraj leads contain1 host-coordinate candidate but0 verified full vacancy/path matches. None of the new microstructure specimens has an established DFT link.
5. **Particle effective diffusion?** Geometry sources can supply future domains, but no current source supplies a complete validated combination of solid diffusion tensor,SOC,orientation,GB/crack and surface conditions with a particle-scale target. Particle simulation is conditional on those parameters.
6. **Electrode transport?** NLR is the practical geometric pilot for pore transport after preprocessing and independent electrolyte/BC specification. D's reported LCO cases are a potential simulated pore-transport comparator after actual file acquisition. Neither is currently a verified solid-particle diffusion or effective experimental electrode-conductivity dataset.
7. **Missing variables?** Grain lattice orientations/confidence,GB transport,complete rate networks/prefactors,defect concentration,SOC-dependent free energies,thermodynamic factors,solid diffusion anisotropy,electrolyte conductivity/T/saturation,CBD permeability,interfaces,processing pressure and matched uncertainties.
8. **Best generalization strategy?** Add independent phase-/path-verified cathode frameworks and matched specimens, improve mechanistically necessary inputs, enforce source/structure/specimen grouping and keep simple controls. More correlated paths or patches and a larger architecture do not solve the current gap.
9. **What physics in22B?** First specify separate atomic charge/tracer/chemical and pore/particle/electrode target contracts. Then perform bounded feasibility and convergence work only after each input gate passes; proposals below are not calculations already executed.
10. **What models to retain?** Preserve CP21's independent XGBoost pipeline, frozen feature registry, verified BVSE residual input and nested grouped preprocessing/OOF interfaces. Retain GP/RF/median controls. Preserve IonPath-ALIGNN/AIGINN endpoint/virtual-midpoint graph construction, frozen encoder/readouts, occupancy handling where applicable and training-only embedding/PCA interfaces. Negative cathode/transfer results remain essential controls. Existing evidence does not justify full122k backbone training, broad unfreezing or a new architecture.

## Prioritized22B requirements

| Priority | Work package | Required inputs / acceptance gate |
|---|---|---|
| P0 | Freeze quantity and scale contracts | Distinct units,carrier basis,T,SOC,phase,BC and evidence class; reuse CP18 ontology/conversion gates |
| P1 | NLR electrode pore-transport pilot | Start with verified representative geometry; inspect resolution/CBD sensitivity,define saturation/direction/BC and intrinsic pore D or conductivity; compare normalized effective response and RVE/convergence before scaling |
| P1 | One atomic mobility feasibility audit | Reuse Li2MnSiO4/mp-559240 source mapping and CP18 configuration/KMC tooling; confirm relevant vacancy/SOC phase,missing hops,common-state energies and prefactors before any rate calculation. Do not assume existing profile maxima are converged saddles |
| P2 | Small grain-orientation preprocessing pilot | Seek indexed BIL data first; if unavailable,index a small raw region with explicit calibration/symmetry/confidence; verify slice registration before3D misorientation/connectivity |
| P2 | Conditional particle transport specification | Use explicit anisotropic solid tensors and interface/GB assumptions with verified orientation/geometry; distinguish tracer,charge and chemical diffusion; report uncertainty rather than assign unmeasured values |
| P3 | Recovery/benchmark sources | Request restored Fuchs geometry and exact D LCO parameter/output files/license; selectively acquire UCL/Wang data only after storage and metadata checks |
| P4 | Validation and cross-scale handoff | Accept a coupled tuple only with actual phase/specimen correspondence; otherwise label scenario synthetic. Reserve independent specimens/source groups before future model selection |

No new simulation is authorized or launched by this report. A feasible senior-design first result is an uncertainty-aware electrode geometry/transport sensitivity study alongside a separately gated atomic mobility pilot; it is not yet a fitted universal multiscale predictor. If rate inputs or orientation cannot be secured,22B should document the blocked interface and keep the feasible scale-specific calculation separate.

## Execution and remaining limits

The scripts were executed locally; exact test outcomes, bytes and elapsed time are recorded in `execution_summary.json`. Source failures are preserved: advertised Fuchs geometry endpoints404 and direct LCO publisher request403. Large3D EBSD, UCL stacks and Wang source files were deliberately not downloaded; licenses/file metadata were checked first. The requirement to obtain a complete cross-scale training population is **not** declared achieved. What is complete is the investigation, verified metadata/representative acquisition, relational audit and readiness handoff. No earlier files were overwritten and no commit or push was made.
''')
    write('README.md','''
# Checkpoint22A dataset audit

Start with [the executive report](Checkpoint22A_Executive_Report.md) or the executed [audit notebook](Checkpoint22A_Dataset_Audit.ipynb). The schema registers source-qualified observations and unresolved links; it is not a merged training matrix. Original arrays remain in their original files.

Offline reproduction from the repository root:

```sh
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/repository_audit.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/build_audit.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/write_reports.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/validate_schema.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/create_notebook.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/execute_notebook.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/finalize_audit.py
```

`acquire_metadata.py` is optional online acquisition, limited to metadata and three small representatives; existing original files are reused. It does not retrieve full EBSD or imaging libraries. Original successful responses, DOI metadata and source notices are in `sources/`; `metadata_acquisition_manifest.json` records successes/failures and bounds. Source MD5s and local SHA256s are both retained when available. The reports distinguish file verification from inferred scientific accuracy.

SQLite foreign keys are enabled by the supplied scripts; other clients must also execute `PRAGMA foreign_keys=ON`. Query `record_contexts` for provenance and missing context, and use `transport_labels.quantity`/`fidelity` before comparing values. Crosswalks never pool labels; only separately verified paired-source paths can be used as lower-fidelity inputs. CSV exports use blank fields for SQL NULL. `grain_records` and `particle_samples` intentionally have headers only.

No added packages, model fitting, physical simulations or old notebook changes are required. Python dependencies come from the existing repository `.venv`: pandas,numpy,BeautifulSoup,Pillow,pyarrow,matplotlib,nbformat,nbclient,ipykernel,requests; SQLite/hashlib/unittest are standard library. macOS `bsdtar` lists the small7z representative without extracting it. Jupyter execution requires a local kernel socket. All runtime caches stay inside this checkpoint.

Tests and final source/output hashes are in `integrity_test_results.json`, `data_provenance_manifest.csv` and `execution_summary.json`. The provenance manifest excludes itself,execution_summary and transient runtimes to avoid recursive hashes. Earlier checkpoints are checked against `preservation_baseline_v1.json`. Do not commit/push or proceed to22B without review.
''')
    print('Wrote seven reports,source inventory and README')
if __name__=='__main__':main()
