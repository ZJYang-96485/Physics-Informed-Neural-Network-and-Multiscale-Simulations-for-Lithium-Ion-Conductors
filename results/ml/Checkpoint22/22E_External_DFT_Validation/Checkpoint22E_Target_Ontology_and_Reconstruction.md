# Checkpoint 22E — Target ontology and reconstruction

\[
E_{\mathrm{range}}=\max_iE_i-\min_iE_i,\qquad
E_{0\to 6}^{\ddagger}=\max_iE_i-E_0,\qquad
E_{6\to 0}^{\ddagger}=\max_iE_i-E_6,
\]
\[
\Delta E=E_6-E_0=E_{0\to 6}^{\ddagger}-E_{6\to 0}^{\ddagger}.
\]


All 154 seven-image arrays were recomputed at native floating precision; CSV serialization uses 17 significant digits. The maximum absolute difference from the earlier derived forward/reverse/endpoint-delta tables is1.11e-16 eV. The raw JSON contains no independent per-path stored scalar barrier label; agreement with the older CSV is a reconstruction regression check, not independent validation of an original spreadsheet scalar.

Six profiles have internal minima. None has an endpoint-adjacent descent under the explicitly recorded1e-8 eV comparison, and all have an interior image above both endpoints. No profile is removed. An internal minimum can make profile range larger than either directional barrier. See [full reconstruction](DFT_target_reconstruction.csv) and [Figure2](figures/CP22E_02_targets.png).

The source paper's forward/backward terminology references lower/higher endpoint energies, whereas the fixed-orientation columns here reference image 0/image 6. The energy-ranked convention is kept in separate columns. Do not equate those names or overwrite the original literature Em target, whose direction/KRA convention is unresolved.

LiTraj Task B remains a max-minus-min DFT profile-range problem. These are sampled static energies, not transition-state free energies, diffusion coefficients or ionic conductivity. The highest sampled image is not a rigorously qualified saddle.

Source target coverage is narrow: Li ranges from0.008863 to 1.048552 eV and Na from0.009774 to 1.228085 eV; neither population contains a profile range at or above2 eV. Even a future admitted cohort cannot assess the existing>=2 eV high-barrier stress tail. Descriptive counts, independent blocking groups, means, medians and sample SDs are in [target coverage](target_coverage_by_ion.csv).
