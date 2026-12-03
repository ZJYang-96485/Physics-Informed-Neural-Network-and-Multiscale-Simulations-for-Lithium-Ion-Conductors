# Checkpoint 22C — Larger-volume transport results

## Scope and calculation completion

Primary ROIs are[96, 112, 126]native voxels per side, corresponding to[38.208, 44.576, 50.148]µm. Each size is used in all eight preselected octants and all three directions. All coordinates, source/mask hashes, BC, unknowns, iterations, runtime, linear residual, flux/energy consistency and concentration extrema are preserved per attempted case.

Actual completion: 132attempts, 132 accepted, 0 rejected, 0unattempted. Rejected/missing cases remain in `solver_acceptance_log.csv`; descriptive summaries retain all finite reported values and mark incomplete groups ineligible for promotion. No unfavorable records are silently removed.

## Largest-size primary results

| Direction | Mean | Median | SD | CV | Minimum | Maximum | Relative range | Accepted |
|---|---|---|---|---|---|---|---|---|
| z | 0.270 | 0.270 | 0.019 | 6.9% | 0.244 | 0.293 | 16.9% | 8/8 |
| y | 0.267 | 0.265 | 0.016 | 6.1% | 0.243 | 0.294 | 17.2% | 8/8 |
| x | 0.255 | 0.251 | 0.017 | 6.7% | 0.229 | 0.274 | 16.4% | 8/8 |

Means/medians describe eight finite-domain responses; they are neither a full 252³ solve nor a whole-coating coefficient. Each block has separate artificial concentration reservoirs on its transport faces. A block average does not enforce continuity/flux coupling across the internal octant interfaces.

## Individual size convergence

The following symmetric changes compare the largest two nested sizes(112→126). Every entry must be<=5%; an average across blocks cannot replace that requirement.

| octant | z | y | x |
|---|---|---|---|
| O000 | 1.1% | 7.0% | 3.3% |
| O001 | 7.0% | 4.0% | 3.1% |
| O010 | 3.9% | 1.9% | 3.9% |
| O011 | 0.5% | 5.5% | 1.5% |
| O100 | 3.8% | 2.2% | 1.0% |
| O101 | 1.5% | 1.4% | 3.4% |
| O110 | 6.4% | 7.7% | 5.9% |
| O111 | 6.2% | 6.2% | 9.0% |

`ROI_size_convergence_summary.csv` also retains the 96→112trend and both numerical statuses. The final verdict follows the frozen per-block criterion, including cases in which the descriptive mean looks stable while individual spatial regions do not.

## Interpretation

These calculations estimate normalized electrolyte accessibility through the reconstructed pore domain. Intrinsic electrolyte D0, ionic conductivity, saturation and reaction/electronic transport are not inferred. The three apparent directional boundary responses do not establish a full periodic effective diffusion tensor. The previous 32³ local numerical subdivision result remains a limited discretization check; it does not recover unresolved physical pores or prove continuum convergence of the entire larger domain.

The unchanged code reproduces the CP22B analytical cases and retains its independent small-domain direct-solver verification. No new general-purpose FVM solver or new packages were introduced. The findings and criterion-level decision are in [the final assessment](Checkpoint 22C_Go_NoGo_Decision.md).
