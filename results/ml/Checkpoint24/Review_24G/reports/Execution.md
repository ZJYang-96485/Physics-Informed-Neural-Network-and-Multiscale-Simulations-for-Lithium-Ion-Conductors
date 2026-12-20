# Run record and verification

The local campaign started at 12:51:07 CST on 19 December 2026. The last GPU batch completed at 18:06:48. The protected-file check finished at 18:10:40. The accounting snapshot at 18:11:07 spans 5 h 20 min of elapsed time. The external verification record gives elapsed time through review packaging. Setup, analysis, scoring and reporting overlap with computation. No pause was added as computation.

| Measure | Recorded value |
|---|---:|
| Supervised job attempts | 116 |
| Successful attempts | 110 |
| Failed attempts subsequently corrected | 6 |
| Union of supervised job intervals | 18,986.71 s |
| Sampled process-tree CPU | 16,233.81 s |
| Summed GPU events | 14,446.15 s |
| GPU event records | 1,212 |
| Peak sampled GPU temperature | 75 °C |
| Minimum sampled free memory | 789 MiB |
| Minimum sampled free disk | 3.99 GiB |
| Power or resource stops | 0 |

The sampled process total is a lower bound on CPU use for supervised jobs. CUDA event times are device intervals from solver metadata, including the first offset attempt. They can include queue waits and omit allocation and process startup. They are not a GPU utilization integral. These clocks overlap and must not be added. Unsupervised inspection, report rendering, metadata queries and checksum packaging outside guarded jobs are excluded from CPU and CUDA totals.

The 69.47 s pilot used the known D19F middle open arm. The coarse campaign, separate training check and issuance took 816.05 supervised seconds including setup, descriptors and the conductance inputs. The 36 completed fine batches took 13,174.14 s including qualification, refinements, field comparisons, geometry handling, checksums and the first block's recovered postprocessing. These intervals exclude the earlier interrupted block. A 32³ trajectory had median operator time 4.55 s, against 10.90 s for 96³, 16.87 s for its half-step and 25.96 s for 128³. These are observed costs on a shared workstation. Multiplication still requires the coarse solve.

## Chronology and recovery

1. The six-parent protocol was locked at 12:53:22. Prior training files and historical protocols were checked. The 504 predictions were issued at 13:08:59.702. The first fresh reference process began at 13:09:02.823. Issuance SHA-256 is `80726f5caf0fb3e6029809450126a5288dbfadc1fbeddbba148cee54127bc2c9`.
2. The first group encountered a non-contiguous array during checksum calculation. The sole change from the issued fine.py to fine_recovery.py converts the memory buffer to canonical C-order bytes before hashing. All seven trajectory records were reused with verified digests. No forecast, solver or admission rule changed.
3. Two trial analyses failed. A paired-bound sanity check on the large lag target encountered a rounding difference of about 3.6 × 10⁻¹². The arithmetic consistency test now uses a machine-spacing bound and includes the nominal value in the interval. The other trial lost form and history columns after indexing. Retaining them fixed it. This did not change any physical threshold.
4. The shifted historical geometry writer created a volume file without its separate orientation summary. The failed attempt is retained in work/first_offset. Rebuilding metadata from the shifted labels, grain counts and axes reproduced all original snapshot digests. This failure occurred after all primary groups had closed.
5. The full diagnostic and history figure each needed a column fix. A history attribute collided with a dataframe method and one plot used hyphens instead of underscores for arm labels. Both jobs completed after correction. All six failure transcripts remain in logs. The source-screen access limits are documented separately in the evidence register.
6. D21F motivated additional charge alignment on all remaining families and a second grid placement. Those diagnostics were declared separately after unblinding. A reconstructed D21F 160³ quartet matched the original hashes, as did all eight regenerated native view fields. The full forecast scores before and after the diagnostics matched byte for byte.

## Retained evidence

The local run keeps the input geometry, raw screened archive, complete clocks, solver metadata, signed comparison summaries, native field digests, selected native 128³ and 160³ volumes and signed wall reconstructions. Intervening arrays used for a single matched block were temporary. They were released after summaries were sealed. The review does not contain every volume. The paper, figures, equations, tables, calibration, measured timings, code and two standalone CPU replay bundles travel in the zip.

The held CPU replay reproduced all three coarse D26R N1 observations. Independent replay of the original-grid D21F open response at 100 s gave relative errors of 2.25 × 10⁻⁸, 2.62 × 10⁻⁸, 2.54 × 10⁻⁸ and 2.54 × 10⁻⁸ in concentration and x, y and z flux. The nominal steady jump was 0.016. The Kim cell 5 empirical and particle current MAEs were 0.360290 and 0.194571 A. Full transcripts are in results/Held32_replay.json and results/Native128_replay.json.

Both integrity passes verified 94,999 protected files. The Git checks compare HEAD, branch and tag references, index bytes, staged entries, tracked changes, remotes, and untracked and ignored paths outside the newly created review directory. The compact release has its own checksums. No branch, historical result or remote was changed.
