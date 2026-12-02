# Literature review and methodological adaptation

This review distinguishes primary code/archived data, accessible paper text, cached primary excerpts and brief-reported numbers. Missing sample sizes, split rules or hyperparameters remain unverified. No inaccessible full-text claim is invented and unrelated conductivity/alloy labels are not added to migration training.

## LiTraj

[Dembitskiy et al.2025](https://doi.org/10.1038/s41524-025-01571-z) and the [official repository](https://github.com/AIRI-Institute/LiTraj) motivate edge geometry, classical-model competition and BVSE-assisted DFT prediction. We independently verify all1681 original DFT/preconditioner pairs. Distributed867 parent IDs form826 coordinate-based blocking groups; the reported876 remains unresolved. The original DFT label is an all-image energy range, not necessarily a directional activation barrier. The separate122k BVSE labels must not silently replace paired preconditioner values. Source classical search grids are not fully recovered, so our bounded configurations are methodological adaptations; we separately reuse the official split.

## Geometry and source-code differences

The inspected ions0.4.1 paper-era and current source snapshots aggregate source,target,nearest-segment point and a geometric median, rather than the requested arithmetic midpoint alone. Both snapshots call the source site for their target-site Voronoi query. Their written `volume ** 1/3` expression evaluates as volume/3 in Python. These are observations about inspected code, not proof of which revision produced published scores. We preserve snapshots and do not silently copy these behaviors into a purported exact replication.

Our initial/final/arithmetic-midpoint descriptor is explicitly an adaptation with certified periodic image bounds. We distinguish the source's mean of solid-angle-weighted property products from a normalized weighted mean. Point Voronoi volume, covalent-radius clearance and local Rips persistence are geometric proxies, not accessible ionic volume, a saddle energy or macroscopic percolation.

## Other methodological foundations

[Dai et al.2026](https://doi.org/10.1021/acs.jpclett.6c01620) combines geometric/topological information including target-path states. Its reported abstract MAE0.0589eV is not an endpoint-only reference. We adopt local H0/H1 hypotheses and keep actual peak/trajectory inputs exclusively in TaskD; exact published topology and group validation are not established from accessible materials.

[Xu et al.2023](https://doi.org/10.1038/s41524-023-01000-z) supports feature engineering, small-data controls and transfer/active-learning investigation. It does not demonstrate superiority of a particular model on our population.

[Takefuji2026](https://doi.org/10.1016/j.commatsci.2026.114609), inspected through the [author full text](https://neuro.musashino-u.ac.jp/publications/pdf/alloy.pdf), studies1154 alloy records/31 features and motivates feature-removal stability diagnostics. We move top-feature selection inside each training partition. Stability is not causality: unchanged univariate ranks after removing another variable can be mathematically unsurprising, and unsupervised ranks do not establish true migration mechanisms.

[Ma et al.2024](https://doi.org/10.1016/j.jpowsour.2024.234492) motivates chemistry-aware conductivity modeling, while [Zhao et al.2026](https://doi.org/10.1039/D6NR01499B) motivates compositional heterogeneity. These concern conductivity and different validation settings. They justify candidate descriptors, not direct barrier laws or imported conductivity labels. Ionic-radius/oxidation assumptions remain explicit and unverified values are not generated.

The accompanying method, feature and validation tables specify access scope and deviations. Every planned experiment maps to a hypothesis in `Literature_Hypotheses_v1.csv`; negative results and compute-limited pilots remain valid outcomes. Architectural contributions are adaptations of published ALIGNN/MPT and LiTraj concepts, not inventions of those foundations.
