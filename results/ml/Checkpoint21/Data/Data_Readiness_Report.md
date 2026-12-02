# Data readiness and provenance

|Population|Records|Independent-unit evidence|Training status|
|---|---: |---|---|
|Original literature|619|heterogeneous sources; not all cathodes|preserved source registry|
|Confirmed provisional cathode population|61|28 Li,33 Na;10 historical groups,12 papers,23 coordinate frameworks|Task A only|
|New FP-DeErr|154|role/protocol/endpoint gates incomplete|quarantined; zero training admission|
|LiTraj DFT|1681|867 material IDs;826 species-aware coordinate blocking groups|B/C verified; not automatically cathodes|
|Paired BVSE preconditioners|1681|exact parent, edge, ordered atoms and profile range verified|C only|
|nebBVSE 122 k|122421|11290 literal IDs;14525 known-parent frames verified across 867 IDs/826 groups|LF only; not additional DFT labels|
|BVEL 13 k|12807|network/percolation targets|not individual-barrier labels|

All 1681 primary pairs pass species/order, common cell/PBC, parent-site mappings, explicit periodic edge displacement and independent source-energy-range checks. Only the source `_init` endpoints are used for B input; these independently reproduce the parent/edge geometry after one whole-configuration translation. Target-relaxed endpoints, peak images, energies and forces are excluded from A/B features.42 specified edges are longer than shortest MIC: their original vectors are retained.

**Target: ** LiTraj `em_dft = max(all archived DFT energies) - min(all archived DFT energies)`.262 profiles have an internal minimum, so this is not universally a directional activation barrier. Forward/reverse diagnostics are retained separately, never silently substituted. All labels are unchanged. Units are eV per migration event.

The complete BVSE index contains 11,290 literal material IDs, including 10,423 outside the current DFT-parent population. Their coordinates/roles are not yet harmonized with this workflow. The verified 14,525 known-parent frames add lower-fidelity paths rather than independent DFT chemistries.

**Separate low-fidelity labels: ** The paired preconditioner and 122 k optimized BVSE index share 1681 edge IDs but no values agree at1e-8. Median absolute difference is 0.006523 eV; maximum 6.103613 eV. C uses the original verified paired preconditioner, never the separate 122 k label. The 122 k XYZ files contain parent+virtual centroid frames, not complete optimized energy profiles. The larger supercell audit proves the parent geometry and midpoint source input using exact integer cells, unique translation cosets, and a common origin; it does not prove identical optimized BVSE/DFT paths.

**Structure count: ** the publication reports 876 structures; the distribution has 867 material IDs. Our coordinate blocking does not resolve this nine-count discrepancy. Do not infer nine missing structures or treat 867 and 876 as equivalent quantities. Structure fingerprints, composition, lattice, symmetry, path counts and duplicate classes are in the crosswalk.

**Group concentration: ** the dominant historical cathode group contains 32 of 61 paths (52.5%). Group/path counts and train-versus-held-out target summaries are saved separately. Extra paths in this group do not create new independent frameworks.

**Feature availability: **220 generated physical quantities plus the BVSE scalar have the supplemental 221-row v 3 registry;119 are in the frozen model blocks. LiTraj core geometry coverage is complete, while 13 cathode paths lack a justified common-cell/unambiguous midpoint and remain in training with fold-local missingness handling. Endpoint descriptors require an independently prepared defect configuration and identified mover; they are not all equilibrium-crystal-only. Chemistry/radii are elemental proxies, not invented oxidation/ionic-radius assignments. No UMA trajectory is merged into DFT labels.

**Transfer overlap: **58 host-composition candidate comparisons were checked by species-preserving coordinates. `Devi2025:77`/`mp-25410` is one host-coordinate overlap candidate; full vacancy and edge identity remain unverified. No LiTraj-barrier-supervised backbone has been transferred into A. Any future transfer must conservatively purge its whole coordinate-equivalence group per outer fold.

**DFT protocol: ** PBE, nonspin ISPIN 1,520 eV, Gamma, EDIFF1e-5, ISMEAR 0/SIGMA 0.1, source FIRE/CI-NEB settings. Exact PAW releases and individual optimizer/convergence logs are unavailable. A highest-energy image is not a rigorously converged saddle. See the per-setting evidence registry.

**Sources: ** [LiTraj paper](https://doi.org/10.1038/s41524-025-01571-z), [pinned repository](https://github.com/AIRI-Institute/LiTraj/tree/c3ca5c2afbc13ffc823306f546dcee24486ade2a), [nebBVSE122k archive](https://bs3u.obs.ru-moscow-1.hc.sbercloud.ru/litraj/nebBVSE122k.zip). Raw-source URLs, SHA 256, member hashes, pinned-code blobs and acquisition outcomes are retained. Original 619/61 and 154 records preserve their CP20A/20 B citations, not new invented provenance.
