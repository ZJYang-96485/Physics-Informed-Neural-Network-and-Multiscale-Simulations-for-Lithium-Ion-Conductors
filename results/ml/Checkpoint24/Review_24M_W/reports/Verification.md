# Integrity, numerical checks and computing resources

## Closure

The Windows work started at 09:10:38 UTC on 28 December 2026. The original deadline was 00:10:38 UTC on 29 December, with no new science after 22:40:38 UTC on the 28th. Work finished early. Through the final table compression, measured elapsed time was approximately 4 h 14 min. The final closure receipt includes archive verification time to the second. No hour-12 reassessment or deadline extension was needed.

The job log reconciles all 76 supervised launches with 76 exits. Six development runs raised errors and two workers stopped under the storage guard. All were investigated. See [failed attempts](Failures.md) and the guard account below. Measured process times total 55,433 CPU seconds, approximately 15.40 CPU-hours. Workers overlapped. Summing their durations overstates elapsed time. Sampling omits some short launches, subprocesses, the browser, shell and uninstrumented verification. The measurement is not a machine-wide CPU usage estimate.

GPU computation was zero. C: started near 7.2 GiB free and D: near 5.1 GiB on the same physical SSD. Neither satisfied the 10 GiB initial free-space rule. The CPU solver completed the full fine-mesh ladder. No CUDA test or CPU–GPU equivalence is claimed. The peak measured supervised process used 5,293 MiB. Minimum available RAM in the logged samples was 7,929 MiB. There was no thermal cooldown. The resource record reports minima by volume, excluding unobserved intervals between samples.

## Recovery and cleanup

At 11:47:04–11:47:07 UTC, C: free space dropped abruptly during concurrent work. The guard stopped the displaced RO run while building its 160³ basis and a 64³ D122 refinement. The lowest logged value was 3,984.57 MiB on C: and 5,142.69 MiB on D: over the run, above 3 GiB. The cause of the transient allocation is unknown. The system recovered to about 6 GiB on C: without changing settings or deleting research. The original deadline stayed in force. The RO job restarted at 11:53:05 UTC. The prior 23 files in the interrupted block match the rerun for all 21 numerical tables and arrays and the scientific content of both metadata files. The separate empty partial D122 directory was preserved. Only unfinished trajectories were resumed in the six-network sweep.

The stand-alone receipt and original job output recorded D48R shifted 32³ P, Rb, 5 s, but the central log lacked its individual completion line. The cause is unconfirmed. A separate replay reproduced the original 181-step trajectory and event table byte for byte. Its reconciliation entry supplements the append-only ledger. No forecast or result was changed.

The explicit cleanup was limited to redundant staging and generated preview files. The prior staging manifest preserves the matching originals for 144 copies, 29,467,140 bytes. The preview manifest records 125 redundant test-extraction copies, 54,698,327 bytes. Each source and copy was rehashed before removal and the surviving source checked again afterward. Total logical size was **80.27 MiB**. This is not a net increase in free space. No scientific archive, Git object, historical source or recovery backup was removed. New retained data include reproducible compact traces and signed witnesses.

NTFS compression of 1,160 new result tables reduced their allocated storage by a further **63.35 MiB**. The allocation ledger records each original digest and allocation before and after. File contents remained byte-identical. Standard CSV readers can open these in place. Windows can decompress individual files using the Advanced Attributes dialog. No existing archive or system setting was compressed.

## Full historical and output checks

- Baseline and repeat independently checked all **128,361** protected entries against their source hashes. Both found zero problems. The hash of the expected list, HEAD, refs, index and status fingerprints of both checkouts were identical. The list covers declared protected inputs. The check does not assert that every unrelated workstation file is unchanged.
- The domain checks include all 25 pinned historical inputs, both supplied historical tests, the isolated 135-file 24L-W replay, analytical geometry, the shared accelerator, interface study, browser evidence, imaging, standard shared response and both copies of the packet. The [historical audit](../history/Historical_reassessment.md) identifies source versions, exposure and licenses. The shared manifest digest is `40bf19019dda4b588962ba6e2b1b54585d9337b47f2dbf61adf9ceec614f3291`.
- The D48 lock was completed at 09:25:01.124 UTC, before the 09:25:06.081 first held launch. The six-network lock was completed at 09:31:36.617 UTC before the 09:31:40.953 first fresh held launch. The chronology checks worker starts for each held result. No tuning used either held set. Refinements are post-inspection checks.
- Every indexed core and response block passed its member digest checks. The [trajectory audit](../results/physical_audit.csv) checked the full tables of 1,428 trajectories and 328,172 integration steps across 1,333 block receipts. Those counts include repeats and verification cases. This includes 80 primary 96³–160³ trajectories and their 20,240 steps. Exactly 2,475 steps required full-operator correction of an accelerated candidate. The maximum accepted scaled residual was 1.499 × 10⁻¹³. The repeated FB calculation at 96³, 128³ and 160³ reproduced stored signed arrays, original trace bytes and mesh diagnostics.
- Across the main trajectory audit, occupancy including the bath stayed between 0.2298 and 0.7950. Maximum inventory defect was 1.83 × 10⁻¹³, maximum relative balance 6.21 × 10⁻¹¹, maximum normalized cell defect 3.33 × 10⁻¹⁰ and maximum sheet defect 3.84 × 10⁻¹⁰. Independent current from the change of bulk storage agreed with the sum of exterior and wet-slot currents to within 2.21 × 10⁻²¹ A. Each step also passed half-contact and bath laws. A small numerical residual does not establish spatial convergence.
- Separate auxiliary work includes [128 contact-law sensitivity trajectories](../gb_sensitivity/Report.md) with 34,688 steps and [24 D116R trajectories](../imaging/README.md) with 5,784 steps. Imaging checks covered 294 independent offset combinations and 7,644 path scenarios. They share one exposed network. The [viewer](../viewer/README.md) was checked locally on all 32 saved states. The three-page executive report and 17-page figure atlas were rendered with Poppler and checked visually.

## Portable package

The packet is [W_to_I.zip](../W_to_I.zip). It contains 34 members including the handoff manifest, totaling 265,413 compressed bytes. Packet receipt

| Object | SHA-256 |
|---|---|
| W_to_I.zip | `4044b2537430e05cd0ec44795119b5355c85ddc75ebe8ab140feca8e782efdab` |
| W_to_I/handoff.json | `e30fc4d43f547284b34b401072fa52e2f35bb84af3b4ed25881ed586671de199` |

The independent modal implementation recovered the two-depth synthetic fixture at all 450 intervals. Its first CV endpoint was 640 s and its Q900 was 0.718814321247 Ah. These numbers are software checks only. The adapter also passed a three-depth synthetic command and rejected seven malformed or unsupported inputs. A new extraction of the sealed ZIP reproduced four 210-interval development histories and all 3,360 direct nominal and refinement steps. Each arm retained six nominal snapshots and a complete charge ledger. Clean replay verification

No new Mac output was accessed or joined. Physical validation, experimental particle assignment, closed-loop charge prediction and selection of a preferred microstructure remain open.
