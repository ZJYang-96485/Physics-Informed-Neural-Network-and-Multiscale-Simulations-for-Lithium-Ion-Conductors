# Learning directional lithium transport from polycrystalline microstructures

## 2. Methods

### 2.1. Matched microstructures and transport conditions

Two polycrystals can contain the same grain orientations yet conduct lithium at different rates. A band of grains with low diffusivity along the imposed gradient can restrict transport through the entire specimen. We asked whether a coarse finite element calculation captures enough of this spatial information to improve a machine learning prediction on a new microstructure.

We analyzed 104 synthetic three-dimensional grain maps from a fixed simulation benchmark. Each map occupied a 9 × 9 × 9 voxel grid. We reassigned complete crystal orientations among grains of equal volume to generate connected, mixed and interrupted arrangements (Fig. 1). This procedure preserved the grain shapes, solid fraction and volume-weighted orientation distribution within each map. The arrangement names describe how the orientations were assigned. The resulting transport order was determined by calculation.

We represented each grain by a rotated diffusion tensor. The reference diffusivity was the largest principal value. The ratio of fastest to slowest diffusivity, r, ranged from 8 to 800. The principal values normalized by the reference were (1, 1, 1/r) for layered grains, (1/r, 1/r, 1) for channel grains and (1, 1/√r, 1/r) for orthorhombic grains. These idealized tensors probe transport symmetry. Directional tracer measurements in LiCoO₂ motivate the distinction between in-plane and through-plane diffusion [1]. All learning targets here came from simulations.

### 2.2. Paired finite element calculations

For each arrangement, we imposed a unit concentration difference first along x and then along y, with the remaining exterior faces insulated. At steady state the flux obeyed

$$
\mathbf{J}=-\mathbf{D}_g\nabla c,\qquad \nabla\cdot\mathbf{J}=0,\qquad F=\frac{D_{\mathrm{eff}}}{D_{\mathrm{ref}}}.
$$

Here c is normalized concentration and the tensor in grain g is expressed in specimen coordinates. We calculated the dimensionless transport factor F from terminal flux using the full bounding cross-section. Three interface conditions represented perfect contact, resistance to normal transfer, and normal resistance combined with tangential diffusion along the boundaries. The normal resistance β penalizes transport across the boundary. The sheet coefficient τ allows transport along it. In the coupled case this additional pathway can raise F above one.

We solved each case on the same grain map using trilinear elements for the coarse result and quadratic and cubic elements to check the reference. When needed, we compared the cubic solution with quadratic elements after doubling the grid in each direction. Free residuals had to be below 10⁻⁹, relative flux and energy imbalances below 10⁻⁸, and the last two responses had to agree within 2%. We also checked positivity and a transport upper bound that includes the boundary contribution. These checks measure numerical consistency on the prescribed map. They cannot quantify the effect of choosing a different grain raster.

### 2.3. Data preparation and model selection

The three arrangements, two directions and three interface conditions produced 18 cases per geometry. Of 1,872 cases, 1,867 passed the numerical checks. We kept all derivatives of a geometry together, assigning 60 geometries to development (1,080 accepted cases), 12 to calibration (213) and 32 to testing (574). Three calibration cases and two test cases failed qualification. We excluded 16 additional geometries reserved for a separate sampling experiment.

We represented each case using 19 physical and spatial descriptors and six variables describing the tensor, interface and drive. The descriptors included cross-sectional constriction, grain shape, boundary area, orientation compatibility, two-point spatial correlations and the fraction of the grid occupied by the largest connected fast domain. For each training fold, we subtracted the training median of every feature and divided by its training standard deviation. Constant features were assigned a scale of one.

We compared an input-only Gaussian process (GP), direct coarse finite element modeling (FEM), and an FEM-assisted GP. The input-only GP included six additional grain-network features, such as effective graph conductance and minimum cut. It used no coarse FEM response. For a separate benchmark, XGBoost fitted log deviations from the physical prior using 185 depth-four trees, a learning rate of 0.05, row subsampling of 0.92 and an L2 penalty of 2.5. We assessed ten GP specifications by four-fold cross-validation, holding out 15 development geometries per fold. The assisted model was the first prespecified candidate within 0.0015 dex of the best assisted validation error.

### 2.4. Learning the difference between numerical fidelities

The assisted GP used a coarse solution for every new input. Following the principle of multi-fidelity regression [2, 3], we learned a correction on a logarithmic scale. Let P denote the physical prior, which combines constriction and cross-sectional transport estimates with accessible boundary conduction. Let C denote the coarse transport factor. The model used a scaled mean B and a GP discrepancy δ learned from the feature vector x.

$$
B=P\,10^a(C/P)^\rho,\qquad \log_{10}\widehat F=\log_{10} B+\delta(\mathbf{x}).
$$

Ridge regression with penalty 0.30 estimated the departure from unit slope. Fitting all 60 development geometries gave a = −0.03961 and ρ = 1.27669. We capped the mean and final predictions at the axial Voigt projection plus the tangential boundary contribution. The discrepancy GP used a Matérn 3/2 kernel with length scale 2.5 in standardized coordinates. Four-fold validation gave 0.0130 dex for this model and 0.0117 dex for a more complex input-dependent correction. The difference fell within the selection tolerance. The kernel distance combined the root-mean-square feature distances in the 19 spatial and six physical inputs in quadrature. The diagonal noise scale was the larger of 0.009 dex and the approximate log change under refinement. The input-only GP used the physical prior directly and a Matérn 5/2 kernel.

### 2.5. Evaluation on unseen geometries

We evaluated four groups of eight unseen geometries each. They covered familiar morphology families, two new void patterns, high anisotropy in familiar families, and a combined test with new void patterns, high anisotropy and stronger interface parameters. The combined group used ratios of 300 or 800. For resistive contacts, β rose from the development range of 0.025–0.085 to 0.16–0.24. When sheets were active, τ rose from 0.014–0.066 to 0.12–0.19. Some anisotropy ratios also occurred in development. The combined test changed several factors together, so its error cannot be attributed to a single cause.

For geometry i, we averaged the absolute base-10 logarithmic error across its accepted responses. We then weighted each of the N geometries equally.

$$
\mathrm{MAE}=\frac{1}{N}\sum_{i=1}^{N}\frac{1}{n_i}\sum_{j=1}^{n_i}\left|\log_{10}\frac{\widehat F_{ij}}{F_{ij}}\right|.
$$

We reported overall predictions (Fig. 2) and compared errors under matched simulation budgets (Fig. 3). We measured error in dex, so a twofold discrepancy contributes 0.301 dex. For each model comparison we resampled paired geometry errors 5,000 times within each test group and reported the 2.5th and 97.5th percentiles. For nominal 90% simultaneous prediction intervals, we calibrated against the largest standardized error within each calibration geometry [4]. A test geometry counted as covered only if every accepted response fell inside its interval. With 12 calibration geometries, the finite-sample quantile was the largest of these 12 scores. Coverage under changed conditions is an empirical diagnostic.

Finally, we compared the connected and interrupted arrangements at fixed geometry, drive and interface condition. We called a pair resolved only if the absolute reference difference exceeded the sum of the two absolute changes at the final refinement (Fig. 4). This numerical screen separates prediction of transport magnitude from selection of the better arrangement. It is a sensitivity check, with no guarantee about the true continuum solution.

## References

1. D. Uxa, E. Hüger, K. Meyer, L. Dörrer and H. Schmidt. Lithium-Ion Diffusion in Near-Stoichiometric Polycrystalline and Monocrystalline LiCoO₂. *Chemistry of Materials* **35**, 3307–3315 (2023). [doi.org/10.1021/acs.chemmater.3c00359](https://doi.org/10.1021/acs.chemmater.3c00359)
2. M. C. Kennedy and A. O’Hagan. Predicting the output from a complex computer code when fast approximations are available. *Biometrika* **87**, 1–13 (2000). [doi.org/10.1093/biomet/87.1.1](https://doi.org/10.1093/biomet/87.1.1)
3. C. Chen, Y. Zuo, W. Ye, X. Li and S. P. Ong. Learning properties of ordered and disordered materials from multi-fidelity data. *Nature Computational Science* **1**, 46–53 (2021). [doi.org/10.1038/s43588-020-00002-x](https://doi.org/10.1038/s43588-020-00002-x)
4. R. Dunn, L. Wasserman and A. Ramdas. Distribution-Free Prediction Sets for Two-Layer Hierarchical Models. *Journal of the American Statistical Association* **118**, 2491–2502 (2023). [doi.org/10.1080/01621459.2022.2060112](https://doi.org/10.1080/01621459.2022.2060112)
