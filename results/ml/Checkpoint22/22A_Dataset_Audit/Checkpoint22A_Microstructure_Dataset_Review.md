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
