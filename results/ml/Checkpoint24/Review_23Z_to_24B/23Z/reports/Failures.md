# Failure register and run accounting

## Exclusions and reversals

* All 1,571 unique solver receipts completed and passed the step checks. The empty failed_runs.csv refers to solver execution only. At least one field can still fail numerical convergence. The maximum absolute scaled local or law residual was 1.29e-10. The maximum of global balance, step and accumulated inventory errors was 1.87e-11. The full cell, trace and wall bounds were [0, 1]. No clipping was used.
* **Exclude 45 small-particle onset fields.** Their vector mesh changes were 12.81–15.65% at t* = 0.0025. A finer matched axial pair passed. The original 23Y R06 startup control also remains excluded at 22.84% vector disagreement. Its separate 64³/128³ replay has 2.45% disagreement. The [early comparisons](../data/startup.csv) cannot qualify every network or every time.
* The [full primary ledger](../data/all_pairs.csv) keeps 856 movement abstentions, 22 sign flips, 0 ties and 117 unsupported pairs. In the primary access comparison only, late spread has five abstentions and one flip. Width effects are unresolved for both wetting states at 16 µm. The 8 µm widths are the same case and supply no contrast.
* The original optical sign assumption failed. Four more stable orderings after a retrospective revision come from one object. Screened study metadata never met the experimental entry rule. No new measured test score, local current calibration or resistance estimate is reported.
* Excluding the largest size from the training pool increases peak error over cheap physics. The updated ridge conductance MAE increased on B3. No transformer test was attempted on this small number of parent networks.
* The supplied visual verification process aborted in the original combined image-decoding environment. All 77 package hashes and numerical assertions passed. Separating the TIFF decode into Pillow 13 and running the structural checks separately verified all nine original TIFFs, 36 figure exports and nine pages. This did not alter the kit. The 23Y notebook initially produced a different number of output fragments. After joining adjacent standard-output fragments from the same cell, all 19 cell sources and all 31 ordered outputs matched exactly. A Windows event-loop warning was handled with the selector event loop on the confirming replay. The first queue setup also encountered a Windows separator lookup error before execution. That lookup was corrected and checked before solving.

## Actual work

The expanded 23Y baseline verification began at 15:59:40 Central on December 15, 2026. Accounting through 2026-12-15T23:25:46.395848+00:00 covers **86.1 minutes** including setup, calculation, analysis and output verification to that point. The final closeout file records elapsed time through packaging. No time was added to fill a schedule.

| Work | Recorded amount |
|---|---:|
| Host CPU jobs | 1,001 |
| CUDA jobs | 570 |
| Hashed solver outputs | 8,606 |
| Sum of worker CPU times | 1.836 CPU h |
| Separate GPU graph construction CPU time | 0.031 CPU h |
| CUDA event time | 1.077 h |
| Highest observed GPU temperature | 77 °C |
| Largest per-solver device allocation | 853 MB |
| Minimum sampled available host memory | 13.49 GiB |
| Minimum sampled free disk | 148.92 GiB |
| Power observations on battery | 0 / 227 |

Worker times overlap and include host participation in device work. Neither event time nor accumulated worker hours should be added to elapsed time. CPU solving used the existing host interpreter and GPU work used the existing portable environment. Temporary PDF and video libraries reside in a separate local tools directory. No driver or system changes were needed. GPU temperature is sampled. CPU die temperature was not recorded.

See resource record (local), [all jobs](../data/runs.csv), [forecast chronology](../data/timeline.csv) and archive recovery (local). Original 23Y inputs, prior Git state, the Friday PDFs and original manifests remain protected. No Git publishing or author communication occurred.
