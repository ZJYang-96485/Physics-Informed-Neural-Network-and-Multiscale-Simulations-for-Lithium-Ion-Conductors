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
