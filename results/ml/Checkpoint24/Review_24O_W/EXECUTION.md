# Run boundaries, exclusions and recovery

The Windows run began 2026-12-29 13:28:27 UTC. The predictor plans and roles were sealed at 13:33:25 UTC. The final queued simulation ended at 17:34:00.730 UTC, **4 h 05 min 34 s** after launch. The original ledger includes 319 completed worker calls, six unsuccessful attempts and 29.65075 measured worker CPU-hours. Eight one-thread solvers ran on a 24-core host after the [pilot](physics/PILOT.md). No GPU was required. The job log tracks polled worker times, excluding planning, interactive diagnostics, rendering outside the worker controller and coordinator overhead.

## Interruption

The session lost connectivity. Previously admitted simulations continued under the original coordinator and all 76 parameter cases finished. The 15 h hard deadline at 2026-12-30 04:28:27 UTC elapsed before reconnection. The original timed assignment therefore did **not** complete end to end inside that window. On the user's subsequent request to continue at 09:20:24 UTC, a separate closeout used the completed histories. No further production queue was admitted. Original start, hashes, expiry and logs were retained. The first full training invocation still hit the expired worker clock before any forecast write. The review launcher records elapsed wall time from reconnection and original elapsed time separately. Only scoring, fit and replay, diagnostic tabulation, plotting, reporting and delivery are part of the extra work. The small independent solver pair is a verification of archived results.

The final direct predictions were fitted in this closeout under the original plans, with 24N, the starter diagnostic and the interim reduced results already exposed. The same 42 interim model payloads matched for every pulse. See [cross-check](electrode/crosscheck.json) and [interim disclosure](scoring/INTERIM.md). This is retrospective. No claims of first-time validation, fresh targets or independent replication across electrodes.

## Preserved failures

| Attempt | Observation and disposition |
|---|---|
| eAudit | The drive digest distinguished a signed zero. Retaining native pause signs restored every match. |
| sSynthetic | Sparse synthetic observations prevented the intended positive screen. Kept that stress and added a supported dense test. |
| manufact, manufact2 | An empty graph index had the wrong dtype and a unit constant was absent. Both defects were fixed before accepting the production reference. |
| eReduced | The shortened suffix fixture violated the native row-count check. A time-warped fixture preserved the required records while testing the future duration. |
| eReducedVerify | Alphabetical serialization changed the list order of spread diagnostics. The independent verifier aligns identifiers and checks values and hashes. |
| eFinal | Expired original worker timer. No output was accepted. The separate scoring wrapper ran the frozen code, followed by independent checks and a full refit. |
| reduce | Transport law and residual had the same key in an initial table builder. They are separate in the accepted table. All 112 outputs were rechecked. |
| lagCheck | Post-run inspection caught mixed units in a planning table. The corrected selector requires exactly two mV contrasts, excluding concentration rows. Only lagChecked supplies design.csv. |

The packaging dry runs caught a directory link, an indentation error in the link audit, an oversized contact sheet and a privacy scanner matching its own test pattern. The final version checks both files and directories, embeds the smaller contact proof, and checks account names without embedding them. No numerical or scientific acceptance criterion changed. The review copy of the independent solver uses a relative 24N fallback. The reproduction bundle retains the sealed numeric sources and includes inactive coordinator snapshots with volume IDs removed.

No accepted physical case needed a rejected-step retry. No incomplete trajectory was silently substituted. The historical linear replay includes 48 control runs. The new synthetic block contains 120 histories, with half steps only at 32³ placement zero. The 112 real-current histories include four tangent controls, 32 core runs and 76 parameter cases. The new paired 64³ and half-step 48³ experiments and unseen-parent transport were outside the completed queue. The secondary seed 240415 produced nine grains and distinct geometry and center hashes in [the geometry audit](physics/causal.json). D57 had prior screening. Neither was scored for transport. No additional eligible measured cathode was found.

## Integrity and storage

Compact mode on D used separate floors of 12,288 MiB on C and 162,560 MiB on D, plus the prescribed margin, a 192 MiB working limit and 256 MiB total cap. The coordinator rechecked at admission, during workers and at exit, with a shared mutex, AC power and memory checks. Worker math libraries were limited to one thread. D held this new run, including temporary paths, caches and receipts. Storage tests used mock capacities. Declines in system free space during disconnection include unrelated activity. The counted run tree is the storage measure for this work.

The [resource summary](resources.json) and [job ledger](jobs.csv) run through the protected input audit before packaging. Its 287 hashes and both repositories' HEAD, refs, index and status fingerprints matched the launch snapshots. Final live disk use, archive hashes and post-extraction checks are recorded separately in the local closure next to the packages. No cleanup, installation, reconfiguration, publication or Git writes were needed. The session exposed an Astra model identifier. A separate Pro tier was not independently verifiable.
