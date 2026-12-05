# Same-population model comparison

| scheme         | task         | model               |   paths |   groups |   group_macro_MAE_eV |   MAE_eV |   RMSE_eV |      R2 |
|:---------------|:-------------|:--------------------|--------:|---------:|---------------------:|---------:|----------:|--------:|
| framework      | P_BVSE_aux   | AIGINN              |    1681 |      826 |               0.2276 |   0.2313 |    0.3649 |  0.7865 |
| framework      | P_BVSE_aux   | GP                  |    1681 |      826 |               0.2304 |   0.2223 |    0.3528 |  0.8004 |
| framework      | P_BVSE_aux   | Historical_fixed_GP |    1681 |      826 |               0.2321 |   0.2245 |    0.3546 |  0.7984 |
| framework      | P_BVSE_aux   | Median              |    1681 |      826 |               0.4861 |   0.4982 |    0.8353 | -0.1185 |
| framework      | P_BVSE_aux   | Ridge               |    1681 |      826 |               0.251  |   0.2502 |    0.3797 |  0.7689 |
| framework      | P_BVSE_aux   | XGBoost             |    1681 |      826 |               0.2414 |   0.244  |    0.3744 |  0.7753 |
| framework      | P_delta      | AIGINN              |    1681 |      826 |               0.2487 |   0.2464 |    0.3794 |  0.7692 |
| framework      | P_delta      | GP                  |    1681 |      826 |               0.2356 |   0.2272 |    0.362  |  0.79   |
| framework      | P_delta      | Median              |    1681 |      826 |               0.4861 |   0.4982 |    0.8353 | -0.1185 |
| framework      | P_delta      | Ridge               |    1681 |      826 |               0.2504 |   0.2495 |    0.3799 |  0.7686 |
| framework      | P_delta      | XGBoost             |    1681 |      826 |               0.2601 |   0.2538 |    0.4154 |  0.7233 |
| framework      | P_structural | AIGINN              |    1681 |      826 |               0.2505 |   0.2573 |    0.4099 |  0.7306 |
| framework      | P_structural | GP                  |    1681 |      826 |               0.2464 |   0.2404 |    0.3831 |  0.7647 |
| framework      | P_structural | Historical_fixed_GP |    1681 |      826 |               0.2476 |   0.2406 |    0.3829 |  0.765  |
| framework      | P_structural | Median              |    1681 |      826 |               0.4861 |   0.4982 |    0.8353 | -0.1185 |
| framework      | P_structural | Ridge               |    1681 |      826 |               0.2828 |   0.2858 |    0.4344 |  0.6975 |
| framework      | P_structural | XGBoost             |    1681 |      826 |               0.2637 |   0.2644 |    0.3986 |  0.7453 |
| host_chemistry | P_BVSE_aux   | AIGINN              |    1681 |      594 |               0.2441 |   0.2376 |    0.3794 |  0.7692 |
| host_chemistry | P_BVSE_aux   | GP                  |    1681 |      594 |               0.2507 |   0.2345 |    0.3802 |  0.7682 |
| host_chemistry | P_BVSE_aux   | Historical_fixed_GP |    1681 |      594 |               0.2539 |   0.2378 |    0.3838 |  0.7638 |
| host_chemistry | P_BVSE_aux   | Median              |    1681 |      594 |               0.5079 |   0.5001 |    0.8361 | -0.1207 |
| host_chemistry | P_BVSE_aux   | Ridge               |    1681 |      594 |               0.2635 |   0.2552 |    0.3894 |  0.7568 |
| host_chemistry | P_BVSE_aux   | XGBoost             |    1681 |      594 |               0.2645 |   0.2523 |    0.3976 |  0.7466 |
| host_chemistry | P_delta      | AIGINN              |    1681 |      594 |               0.2543 |   0.2486 |    0.4012 |  0.742  |
| host_chemistry | P_delta      | GP                  |    1681 |      594 |               0.2558 |   0.2415 |    0.3918 |  0.7539 |
| host_chemistry | P_delta      | Median              |    1681 |      594 |               0.5079 |   0.5001 |    0.8361 | -0.1207 |
| host_chemistry | P_delta      | Ridge               |    1681 |      594 |               0.2647 |   0.256  |    0.3909 |  0.7551 |
| host_chemistry | P_delta      | XGBoost             |    1681 |      594 |               0.2668 |   0.2557 |    0.4235 |  0.7125 |
| host_chemistry | P_structural | AIGINN              |    1681 |      594 |               0.2691 |   0.2633 |    0.4145 |  0.7246 |
| host_chemistry | P_structural | GP                  |    1681 |      594 |               0.2677 |   0.2484 |    0.3969 |  0.7475 |
| host_chemistry | P_structural | Historical_fixed_GP |    1681 |      594 |               0.2677 |   0.2488 |    0.399  |  0.7447 |
| host_chemistry | P_structural | Median              |    1681 |      594 |               0.5079 |   0.5001 |    0.8361 | -0.1207 |
| host_chemistry | P_structural | Ridge               |    1681 |      594 |               0.2972 |   0.2918 |    0.4454 |  0.6819 |
| host_chemistry | P_structural | XGBoost             |    1681 |      594 |               0.287  |   0.2733 |    0.4276 |  0.7069 |

XGBoost, optimized GP and the three-seed AIGINN mean improve over median/mean baselines on this source-specific profile task. The graph-only neural and three-scalar tree ablations are prespecified fixed recipes, while the full models use nested selection. Thus the comparison supports the usefulness of richer physical representation, without claiming a perfectly isolated architecture-only effect. Ridge and the reproduced fixed GP remain useful complexity controls.

The historical GP implementation is recovered from CP21/22D: constant amplitude one, Matérn 3/2 length scale equal to the square root of the variable feature count, fixed white-noise 0.05, normalized targets and no optimizer. It is refitted on the newly locked partitions; its old 0.243/0.226 eV scores are preserved as historical results and are not expected to reproduce under different splits/recipes.

The new GP chooses Matérn 3/2 versus RBF in inner grouped validation and optimizes kernel amplitude, isotropic length scale and noise by bounded marginal likelihood within each fit partition. All 111 optimized fits report convergence in their stored optimizer records. Its posterior is exported and restored directly without fitting. Neural models train new regularized heads on a fixed published encoder; this is not end-to-end GNN fine-tuning or a PINN.

Point estimates alone do not select an overall winner. AIGINN-versus-GP paired differences cross zero in the bootstrap intervals. All models still miss some high-range paths; negative extrapolations in unconstrained classical/delta variants are retained and counted, not silently clipped. Direct neural range heads enforce nonnegative outputs through softplus. No source-independent, family, Na or effective-conductivity model is established.
