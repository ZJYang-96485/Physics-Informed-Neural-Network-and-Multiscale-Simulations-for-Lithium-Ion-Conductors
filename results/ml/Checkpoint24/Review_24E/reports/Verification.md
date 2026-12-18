# Verification and computing receipts

Run **run_20261217_115949** began at 11:59:49 Central on 17 December 2026. The pre-package measurement at 13:22:52 gives 83.1 minutes of elapsed time, 5,872 sampled CPU seconds and 4,581 accumulated solver GPU seconds. These counters cover overlapping tasks and omit uninstrumented orchestration. They are not additive. The highest sampled GPU temperature was 77 °C. The final local completion receipt includes the package verification stage. The run used the existing RTX 5080 Laptop GPU and the original separate Python environments. See locks/p.json, g.json, e.json, hardware.json, results/Job_receipts.csv and results/GPU_receipts.csv.

| Evidence class | What was checked | Outcome |
|---|---|---|
| Archive | Exported revision 62566a8 and archived numerical files | 171 checksums, 218 links and 84 recalculated historical field comparisons passed. The largest discrepancy from the old summary was 1.11 × 10⁻¹⁶. |
| Raw data | Kim initial workbooks, Schmitt members, Xu experimental line and additional pulse data | 20 pilot outputs matched numerically. Eight initial workbooks were re-read. Pulse archive matched publisher SHA-256. A different Schmitt aggregate container was verified at member level. |
| Analytical | Independent Fourier solution, native diagonal production, mixed test path, slabs, blocking, equilibrium and rotation | Supported controls passed. Omitting mixed terms on a full tensor failed and is retained. |
| Production | 57 primary full-cell trajectories, 12 scaled checks and 284 direct trajectories including controls and refinements | 64,654 recorded direct steps, 1,052 saved event states and full histories checked. Primary numerical failures remain visible. |
| Held structures | Two independent grain seeds with paired textures and geometries | 50/180 initial joint passes. All 180 follow-up checks passed. Seventy-two repeated 100 s arrays agreed exactly. |
| Learning | Frozen original predictions, conditional follow-up summaries and separate fixed-patch control | Ridge reduces aggregate error. The D18 y moment worsens. The 95% D18F axial envelope remains ambiguous. |
| Physical validation | New fast CCCV cohort and independent indexed optical particle | Neither qualified. The new pulse test and previously disclosed measurements are diagnostic. The application goal was missed. |
| Review files | All 14 figure triplets, 10 PDF pages, an executed notebook, two interactive HTML files | Rendered and inspected. Headless checks exercised 9 and 180 field choices and seven distinct views each. |
| Clean extraction | Stand-alone CPU package, isolated Python interpreter | First-900 s MAE = 16.662371 mV on Schmitt cell 72. Crossing 2845 s predicted, 2762.999 s observed. The full 199,360-cell solve gave a maximum relative RMS difference of 2.63 × 10⁻⁸ or less against GPU and peak inventory residual below 3.2 × 10⁻¹⁶. |
| Preservation | Full pre, post and closing census plus Git refs, index and outside-run status | All 86,815 protected entries matched. Git state outside the new output folder was unchanged. |

The CPU package verifies all 11 inputs before calculation. The deployment procedure also validates every member after extracting the larger review package and repeats the same two CPU calculations. The standalone hashes, exact output text and software versions are recorded next to the packages and under logs. The replay compares independent operator assembly at one discretization. It cannot establish a measured interface law.

The pre-package job register includes 12 unsuccessful attempts among 111 receipts. These include two failed launches and test-harness errors. See Deviations.md for the recovery path. A failed numerical or scientific comparison is retained separately from execution errors. The direct run records, case table, source hashes, frozen forecasts and uncertainty arguments are intended to make these distinctions auditable.
