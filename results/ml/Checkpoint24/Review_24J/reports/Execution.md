# Execution and recovery

The monotonic campaign clock started at 2026-12-20T13:49:17.692229-06:00. Through the first complete accounting pass the elapsed time was 452.40 minutes. The full local package reached its final verification record at 454.03 minutes. Its independent clean replay took 17.09 seconds. No waiting time was added to fit a target duration.

* The monitored jobs consumed approximately 5.985 CPU hours in total. Process trees were sampled at roughly 0.25 s. Short processes and commands used interactively can be missed. Wall times overlap, so their sum is not elapsed time.
* The solver timers reported 5.309 GPU hours over 733 invocations including controls, coarse forecasts and follow-up work. This is solver-reported time, not an estimate from utilization. The machine reported NVIDIA GeForce RTX 5080 Laptop GPU, 617.80, 16303 MiB.
* The 108 new trajectories ran 540 grid and step choices over 331.29 minutes of monitored jobs. Their solver timers totaled 3.954 GPU hours. The 16 repeated arms added 48 solves in 88.51 minutes and 1.141 GPU hours. The 160³ nominal outputs matched their earlier digests before admission at 192³. Twelve W arms shared resident Rb fields. Running them after the primary arms of each of D45–47 avoided writing whole-volume duplicates. Their certificates are separate.
* The seen pilot took 207.25 s. Full jobs advanced when dependencies were ready. Development curves and measurement intake ran alongside the particle work. The last science queue finished at 21:07:10 Chicago time, within the 630-minute science limit.
* Peak observed GPU temperature was 73 °C. The smallest monitored free space before publication was 3.438 GiB and sampled available RAM stayed above 10331 MiB. Launch required AC power and a GPU temperature below 78 °C for GPU jobs. Monitors enforced AC, 84 °C stop, 750 MiB RAM and 3 GiB free. Texture jobs also checked forecast space, a higher RAM floor and time before each launch. See Block_cost.csv for the largest retained block, excluding shared inputs, and the per-process high-water marks.

## Recovered jobs

The first range-based held-file download encountered repeated whole-object responses and was stopped. Retried transfers used validated complete compressed members with bounded prefix retention. The split and forecast receipt did not change. Notebook execution first stopped on an unescaped percent sign in a display statement. The initial PDF layout also tripped a vertical extent assertion. These were corrected and rerun. All interrupted attempts remain in Jobs.csv and logs. No fine trajectory failed execution. Initial numerical failures and marginal escalations remain in Escalated.csv. Non-admission and unresolved physical differences are distinct.

## Replay and provenance

The previous official checker ran against the pinned byte-preserving export. It validated 246 entries and five score outputs. The companion tests and independent CPU replay were separate. Before and after checks covered 113,624 historical files with no failures. Git fingerprint comparisons cover references, index, tracked changes, file lists and remotes, excluding only this run's new release directory. The original campaign finished locally before publication of this review.

The compact release uses relative paths. The complete working archive stays on the research workstation. It contains all result tables and per-texture seals, numerical traces, geometry, selected native arrays, manifests, acquisition records and failed logs. The issued payload comprises 324 direct field snapshots, 60 reduced-model files and three tables. Whole fine fields were retained in memory only while forming each texture's checks and reducing its outputs. The D45R blocked native witness and the common-volume summaries support independent replay. No original data were deleted.

The [timing record](../results/Timing.json), [job list](../results/Jobs.csv), [block accounting](../results/Block_cost.csv), [solver times](../results/Solvers.csv), [prior checker](../results/24I_check_review.txt) and [clean CPU transcript](../results/Clean_replay.txt) give the detailed audit.
