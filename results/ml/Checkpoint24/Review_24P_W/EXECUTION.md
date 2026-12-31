# Execution and recovery record

## What was locked and replayed

The Windows campaign used a 15-hour time limit including packaging. With no earlier 24P timer located at first inspection (2026-12-30T10:15:09+00:00), the local arrival of the assignment set a conservative start of 2026-12-30T10:00:27+00:00. The cutoff was 2026-12-31T01:00:27+00:00. The monitor used the greater of UTC elapsed time and a monotonic clock. The [six published plans and input records](prespecification.json) were locked at 2026-12-30T10:19:28.287459+00:00. Earlier work had exposed both experimental cohorts. Grain-by-grain decomposition and both follow-up analyses of training omissions are explicitly post hoc.

- The kit passed its verifier. Its ZIP SHA-256 was `2fb0ba9881a68b02032c22221590bf509aa8800754e5145eb97ce7767cacd2bf`. The previous [24O review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/73eb0886b5e24b9bcbbda0f32a72e8782d4e0266/results/ml/Checkpoint24/Review_24O_W) matched 168 pinned Git members. Its portable replay passed. The historical diagnostic recovered D48 blocked/wet F−R values of −236.81/−80.43 µV under A and −275.95/−92.41 µV under B. Those table results were treated as retrospective.
- All 395 entries in the historical native reproduction bundle matched. Rechecking 843 protected files and the two research repositories' HEAD, refs, index and working-status fingerprints reproduced the initial record. No archived results were edited, removed or republished.
- A single D48 pilot took 20.22 s wall time, 18.48 CPU s and 97 MiB sampled peak resident memory. The coordinator then used at most eight concurrent single-threaded solver workers. The 512 retained histories include reused records. [Physical qualification](PHYSICS_VALIDATION.md) gives the settings and counts. Related runs, placement shifts, grid refinements and post hoc marginal calculations do not increase the sample of four networks.
- The original-data comparisons used [these exact members](DATA_PROVENANCE.csv). An initial portable offline trial took 64.8 s, reproduced the blocked pair and left its inputs unchanged. A separate four-arm check also passed with independent bath elimination. [Reproduction](REPRODUCE.md) details the checks and dependencies. Rebuilding every fine mesh or every native experimental record is outside the default replay.

## Resources through 2026-12-30T18:34:51+00:00

Elapsed time since the conservative start was **8.574 h**. Closed worker records account for **30.315 CPU h**. Worker wall times overlap. These are sampled observations for 610 closed launches, including failed trials. They exclude coordinator overhead, the interrupted launch without a closing receipt, terminal probes, the current accounting task, final packaging and the clean replay. The local delivery receipt outside the archive adds the final measurements without changing any sealed bytes.

| Managed activity | Launches | Failed | Sum of wall s | Sampled CPU s | Peak single job RSS (MiB) |
|---|---:|---:|---:|---:|---:|
| Other managed tasks and checks | 72 | 4 | 475.2 | 392.1 | 241.2 |
| Experimental data and model studies | 42 | 5 | 32656.5 | 279.2 | 334.4 |
| Controls, variants and independent solves | 41 | 0 | 1368.1 | 1291.7 | 97.0 |
| Forward histories | 367 | 0 | 102496.2 | 100280.2 | 272.7 |
| Grain assignments | 88 | 0 | 7158.5 | 6889.5 | 102.5 |

The Windows worker controller checked AC power, the 25% available-memory floor, volume identities and remaining disk space before launch and during active jobs. The monitor sampled every 15 s on long jobs. There were 10,246 initial, monitoring and closing observations for these jobs. Minimum sampled available RAM was 13,013 MiB. The largest individual job including its sampled children reached 334.4 MiB. Thermal telemetry reached 53.0 °C at the GPU sensor. CPU temperature was unavailable through the tested interface. The GPU reading cannot certify CPU temperatures. Numerical work used CPUs only. No compute or storage was sent to the Mac or a cloud service.

### Reserve excursion and recovery

Free space at first managed launch was 14,477 MiB on C and 185,902 MiB on D. The stricter baseline was 12,288 and 162,560 MiB respectively plus a 128 MiB margin. Around 11:46 UTC, C fell to **12,263 MiB**, 153 MiB below admission and 25 MiB below its underlying floor. D had 185,889 MiB free and this run occupied 12 MiB there. The cause of the C change is unknown. Work halted. After successful preflights (14,465 MiB free on C at recovery), 28 completed case digests in the interrupted block were retained. The unfinished FO 48³ half-step B computation on D240416 was rerun and passed. The controller then gained a short suspend-and-recheck path. No reserve was reduced or prior data cleared.

The compact mode caps production at 192 MiB and reserves 64 MiB of the same 256 MiB total for finishing. Before finalization the peak measured run tree was 30 MiB with 4 KiB minimum accounting. The pre-seal review contained 5.967 MiB, excluding this record and the final checksum update. The estimated supplemental share was 2.495 MiB. It includes the source and raw directories, additional cell omission analysis, selected electrode and cell excerpts and replay inputs, paired physics code and snapshots, and review, provenance and verification files. Shared files count once. Both requests were implemented together, so this attribution estimates incremental release content. The final run footprint also includes the kit, bounded scratch files, local logs, a single ZIP and a separate clean replay.

## Failed attempts and limits

- A Windows sharing error interrupted replacement of an interim table at about 11:41 UTC. The 21 available receipts were checked before resumption. Bounded replacement retries were added. No failed or partial result is counted as a qualifying arm.
- The first electrode audit applied an anchor check beyond the 36 actual pulses. The corrected audit uses those 36 registered anchors. A missing regular-expression import interrupted the initial workbook reader. The first preprocessing replay referenced an uninitialized audit attribute. Corrected versions were rerun. These were software failures.
- The first figure proof lacked a PDF renderer on the interpreter path. A locally available companion renderer allowed page checks without installation. The first package privacy scan flagged two Python matrix products. Only the two exact source-code expressions were exempted, and the scan was rerun.
- Interrupted CSV transfers stopped at 8,126,464 and 166,199,296 contiguous bytes. A [targeted audit](raw/README.md) recovered each loaded row and every requested excerpt. A separate report-generation indentation error was fixed before integrating the full receipt. The later streaming pass completed the entire member, checked its deposited MD5 and computed SHA-256. [Full receipt](raw/full_digest.json). No entire CSV was cached.
- An intermediate offline run caught a source digest mismatch at its final integrity check. An edit to compare external CSV input against the full SHA-256 receipt had occurred during that run. The draft manifest was regenerated and the offline check repeated with unchanged inputs.
- The release omits full native books, full Parquet and CSV records, complete evolving meshes, environments, local controller logs, and historical solver bundles. It includes executable solvers, compact signed samples, event summaries, audit and transformation code, calibrated parameters, scores, figures and direct checks. Independent electrodes, reference calibration and specimen-matched microscopy are absent from these experiments.
