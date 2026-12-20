# Execution record

The local campaign began at 19:23:23 CST on 19 December 2026. The 24G anchor is commit 277782ea26285ec158e5588da7a579aa9974448b. We checked its full local manifest, compact copy, model and split records, slide and issued hashes. A clean Git archive of the earlier review passed its 156-file check. The supplied reanalysis reproduced all eight tables. The 24G denominator remains 453 initial and 479 final admissions in 504 observations. The prior 108 original-history 900 s level MAEs are 0.16970 coarse and 0.05144 scaled. The corresponding 12 matched blocked-history wall errors are 0.02236 and 0.05904 µmol m⁻² s⁻¹. Historical controls, station shifts and equal-loss cases remain separate.

## Resource accounting

| Quantity | Recorded value |
|---|---:|
| Elapsed through work and verification before final packaging | 5.371 h |
| Union of monitored job intervals | 5.295 h |
| Sampled process-tree CPU | 4.462 CPU h |
| Solver-reported GPU event intervals | 3.416 GPU h |
| Timed solver records | 1236 |
| Monitored attempts / successful | 124 / 118 |
| Pilot wall time / peak temperature | 186.2 s / 65 °C |
| Peak recorded temperature | 74 °C |
| Minimum free storage across guarded volumes | 3.93 GiB |
| Minimum available RAM | 14138 MiB |
| AC interruptions / resource stops | 0 / 0 |
| Pre-package working files / selected native fields | 2.723 / 1.694 GiB |

CPU and GPU work overlap. CPU figures sample process trees and may miss short processes. GPU event intervals include synchronization and solver overhead. They are not an estimate of device saturation. Interactive setup and final bundle construction are outside process totals. The campaign closed before this review branch was prepared. No driver changes, new installations, repository history changes, physical charging, tuning or candidate selection.

## Order and controls

1. The two D21F pilot trajectories covered five grid and step combinations each through 144 s. Their matching reference fields reproduced historical digests. We estimated storage for retained baselines and one working quartet, monitored free space and memory between batches and observed the 3 GiB space floor. Polling checks use AC power, 750 MiB available RAM, 78 °C at GPU launch and an 84 °C hard stop. The time reserve begins at 405 minutes, with an eight-hour absolute cap.
2. The 32³ runs produced 216 forecast observations including N1. At 2026-12-20T01:37:51.053539+00:00 the workflow froze the plan, history digest, solver code, features, projected endpoints, coarse predictions and exposure records before any D27–32 fine solution. The issue SHA-256 is bec7b6f0ec6e14a32f4a256ce22772ee0e23bf1046b3274b7c19af11dc37d78a. Every approved block references it. The separate MJ1 diagnostic has its own earlier forecast seal.
3. queue24h.py ran the contacts, D21 controls, all Rb/N2 blocks, historical replays and N1. The prospective comparison started at 107/144 and ended at 144/144. N1 started at 50/72 and ended at 72/72. The common historical comparison admits 131/144 events individually, but only 112/144 within complete quartets. No single-arm substitution. The [exclusion list](../results/Unusable.csv) preserves failed and held arms. The six fresh networks remain the independent units.
4. A supplementary predeclared operator check followed the D21 tests. follow24h.py added the 160³ contacts and assessed projected exterior reaction weights on all six Rb networks. All 72 observations passed on the original grid ladder. The later loss_panel.py check was exploratory following the primary result. All 12 early inventory-matched comparisons were usable. Neither supplement changes the issued scores.
5. The main trace review covers 804 trajectories and 159 complete columns of time series. Maximum reconstructed global inventory error was 6.07e-13. See the separate alternative and loss-check balances. We kept 56 native field arrays and the diagnostic pilot arrays. The other live snapshots were temporary and removed only from this run after the corresponding summaries, digests, admissions and selected fields were saved.
6. A freshly extracted CPU replay reproduced the four D27 Rb arms at three clocks, the junction face current law and the first dynamic file’s change MAE. A second clean test regenerated all 12 raster plots from the extracted source tables and reduced surfaces, byte for byte. The notebook and standard-library reader agree. All PDFs, SVGs and PNGs were rendered for review. The full replay requires the preserved local solver versions.

## Failed attempts and verification

The first contact job hit a common-module import collision. The first junction run required an explicit averaging axis. A plotting assertion counted the wrong number of target columns. The contact follow-up used a column name shadowed by a pandas method. The first supplemental loss launch selected the CPU interpreter without PyTorch and exited before work. The notebook initially encountered a local select module collision and its stalled process was stopped. The fixes used explicit imports, indexing, the portable GPU interpreter and an isolated notebook path. Successful retries and failure logs are retained. The original 24H numerical gates were held fixed.

Scientific failures include seven unadmitted early D21F events on the finest unchanged operator, historical incomplete quartets, rough-grid transverse contacts, all 24 transient staircase cases, initial junction time errors, the unresolved weak sheet direction, missing absolute experimental eligibility and the optical sign mismatch. See [diagnostic details](../results/Control_gates.csv) and [decision register](../results/Register.csv).

The initial, main and post-supplement protected checks each verified 99,763 fingerprints. Git HEAD, refs, tracked diffs, staged diffs, index hash, remotes, untracked and ignored path sets were compared with the locked initial record. The sole path exemption is this run's newly created D review directory. This branch contains a curated copy. It omits local job logs, full field stacks, replay archives, workstation paths and article abstracts. The published manifest covers this selection. The original issue record retains the digest of the local plan. The public plan uses repository-relative source paths.
