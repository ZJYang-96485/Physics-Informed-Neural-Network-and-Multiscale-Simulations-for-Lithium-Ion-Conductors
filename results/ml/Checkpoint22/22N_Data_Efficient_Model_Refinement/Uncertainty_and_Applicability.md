# Uncertainty and applicability

| scheme         | method                                        |   nominal |   path_coverage |   mean_group_path_coverage |   simultaneous_group_coverage |   mean_width_eV |
|:---------------|:----------------------------------------------|----------:|----------------:|---------------------------:|------------------------------:|----------------:|
| host_chemistry | GP Gaussian                                   |    0.5000 |          0.6294 |                     0.6050 |                      nan      |          0.4359 |
| host_chemistry | GP Gaussian                                   |    0.8000 |          0.8602 |                     0.8420 |                      nan      |          0.8282 |
| host_chemistry | GP Gaussian                                   |    0.9000 |          0.9191 |                     0.9068 |                      nan      |          1.0630 |
| host_chemistry | GP Gaussian                                   |    0.9500 |          0.9375 |                     0.9235 |                      nan      |          1.2667 |
| framework      | GP Gaussian                                   |    0.5000 |          0.6621 |                     0.6414 |                      nan      |          0.4334 |
| framework      | GP Gaussian                                   |    0.8000 |          0.8543 |                     0.8553 |                      nan      |          0.8236 |
| framework      | GP Gaussian                                   |    0.9000 |          0.9179 |                     0.9086 |                      nan      |          1.0570 |
| framework      | GP Gaussian                                   |    0.9500 |          0.9411 |                     0.9319 |                      nan      |          1.2595 |
| host_chemistry | Separate GP group conformal                   |    0.9000 |          0.9649 |                     0.9586 |                        0.9209 |          1.7546 |
| host_chemistry | Neural three-seed nominal Gaussian diagnostic |    0.9500 |          0.2308 |                     0.2366 |                      nan      |          0.1755 |



At nominal 95%, host GP Gaussian intervals cover 93.8% of paths and 92.4% averaged within groups. The separately fitted 90% group-conformal model covers 92.1% of entire held-out groups, at mean width 1.75 eV. The latter uses a finite-sample order statistic of calibration-group maximum standardized residuals. Group exchangeability is an assumption; source/chemistry shift is not covered. Raw three-seed neural SD covers only 23.1% of paths under its nominal 95% diagnostic and is not a confidence interval. Novelty diagnostics use training-only scaling and a same-group-excluded training-distance q95.

Only LMSO (four named training paths, three coordinate groups) and LFPOF (one path, one group) among the 15-material shortlist support new exact-input queries. LMSO has four additional existing unrelaxed known-parent geometry proposals; LNP is a separate control. These proposals are neither independently relaxed minima nor unseen materials. There is no supported within-material versus pooled model comparison, family holdout, or Li-to-Na transfer with these counts. Unsupported rows remain visible in [portfolio coverage](fifteen_material_coverage.csv).

NMC532 pore/CBD calculations, NMC811 particle context and LMSO atomic descriptors cannot be merged by family similarity. Prior local-RVE qualification failures and zero exact atomistic–particle–electrode tuples remain unchanged. Rates require directional energies/free energies and prefactors; conductivity additionally needs carriers and correlations; electrode behavior needs matched phase/specimen, geometry, interfaces and boundary conditions. No DFT, NEB, MD, KMC, phase field, QE or other physical calculation occurs.
