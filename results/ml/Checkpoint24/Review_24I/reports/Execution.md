# Execution and recovery

## Time and storage

The local clock started on 20 December 2026 at 01:17:10.436 CST (07:17:10.436 UTC). All phases share the [original monotonic clock](../protocol/baseline.json), including the storage interruption. The budget was 720 minutes, including verification, with no new science past minute 630. This table covers all monitored jobs through the final protected-file check. The original local package passed clean extraction, notebook, CPU and rendering checks after 7 h 14 min total elapsed time.

| Measure | Value |
|---|---:|
| Elapsed through the job ledger | 431.49 min |
| Time with at least one monitored job active | 425.65 min |
| Monitored launches, including failed attempts | 90 |
| Completed with success | 87 |
| Sampled process-tree CPU time | 6.624 h |
| Solver-reported GPU time on completed grids | 4.883 h |
| Wall time of core, weak and repeat block jobs including recovery attempt | 6.361 h |
| Highest sampled GPU temperature | 75 °C |
| Minimum available memory during jobs | 11343 MiB |
| Largest sampled working set of one job | 3446 MB |
| Lowest storage reading during jobs | 2.9266 GiB |
| Free C and D before packaging | 6.12 and 3.90 GiB |
| AC-loss samples | 0 |

[Job times and exit codes](../results/Jobs.csv) · [Version and resource record](../results/Usage.json) · [Pilot](../results/Pilot.csv) · [Cost](../results/Cost.json)

CPU samples omit some startup and short-lived processes. Solver timing excludes host processing and incomplete grids. Wall time includes concurrent work. These durations cannot be added together. The monitor sampled at job start and approximately every five seconds, with 78 °C for GPU launch, an 84 °C hard stop, AC required, at least 750 MiB available RAM and a 3 GiB storage floor.

## Denominators and sequence

1. We checked the historical review and kit, tested lineage, profiled seen grids and ran repeat and mirror controls. The [plan](../protocol/plan.json) and [issued receipt](../protocol/issued.json) cover two histories and five clocks. The independent [forecast log](../logs/ISSUE.txt) at 01:36:48 CST precedes the [first prospective fine job](../receipts/core33.json) at 01:36:52 CST. The seal is a811182bacb0f1b23a13efe03badb14e70b7fec7c43391ca452d743b1fd919e4. We held [weak forecasts](../results/Weak_issued.csv) separately.
2. The cohorts ran in order, primary D33–38, quarter exchange on D33–38, repeat D39–44. The [120 physical trajectories](../results/Coverage.csv) generated 360 registered and 240 additional observations. All 120 contributed at 900 s. The binary scorer uses only the 96 blocked or open observations at that clock. Linked binary endpoints reappear in the weak comparisons without increasing the sample count.
3. The 810 completed grid passes comprise 120 coarse, 360 initial, 240 further fine, 5 seen pilot, 32 controls, 48 diagnostic, 3 completed grids later repeated after interruption and 2 exact replays of selected witnesses. The interrupted partial pass is excluded. The archived duplicate coarse record from D43 adds no solve. The five production grids per trajectory produced 3,000 grid-time rows and 2,400 mesh or time comparisons. Mean binary wall times were 4.22 s for one coarse trajectory and 160.64 s for its five grid solves before cross-grid checks. Every model includes the coarse solve.
4. The 35 held VTC6 programs were recorded separately from the particle experiment. [File eligibility](../protocol/NCA_design.json) and the [forecast receipt](../protocol/NCA_predictions.json) preceded access to held outcomes. [Measurement methods](Measurements.md) document missing metadata and past exposure. The kit, the frozen 24H benchmark and previous cell traces were used without refitting the particle correction.

## Exceptions and investigation

Two early analysis jobs failed. The audit expected a fresh output directory and the cell audit indexed a pandas Series with −1. Both were corrected and rerun before particle issue. The full logs remain local. The [access summary](../results/Public_access.csv) retains response status and content hashes.

An initial packaging attempt was stopped before release when the PDF tools directory took precedence in the version lookup. The installed analysis versions of NumPy and psutil were checked against their imported versions before repackaging. No scientific inputs or scores changed.

**Storage guard.** On D43 the monitor observed 2.9266 GiB free and terminated the job at 07:23:07 CST. Free C continued down to 2.274 GiB during idle and recovered to 7.173 GiB at 07:25:20. The cause was unconfirmed. We temporarily relocated only current-run checkpoints with hash verification and restored them after recovery. We reused five completed trajectories, preserved interrupted artifacts separately, and repeated the incomplete arm under the original seal. All [15 prior field hashes](../results/Recovered_digests.csv) matched. See [recovery](../protocol/recovery.json).

**Two early exclusions.** At 100 s the open F assignments under M exceeded the strict 10% y-flux movement threshold. The separate [extension](../protocol/extension.json) repeated 160³ at both time steps and compared against 192³. All 16 diagnostic cases passed. Movement changed from 10.0268% to 9.0196% on D34 and 10.0418% to 9.1622% on D35. The [original two exclusions](../results/Exclusions.csv) and any incomplete paired blocks at that clock were retained. No 900 s endpoint was replaced.

**Historical controls.** The [original law](../results/Prior_D21.csv) still has seven D21 failures in 25. The projected exchange result is a separate 25/25. In the fixed-contact study, 34/48 transverse comparisons passed the [earlier grids](../results/Prior_Patch.csv) and 48/48 passed the [later grid comparison](../results/Prior_Patch_160.csv). The [T-junction](../results/Junction4096.csv) at 4096 cells per edge meets movement at 2.89% but remains below the 0.001 component floor at 0.000988. Rotation checks based on analytic fields do not qualify off-axis production transport.

## Verification and handoff

We verified 104,722 protected files [before](../results/preintegrity.json) and [after](../results/postintegrity.json) the campaign. The repository comparison covers HEAD, refs, index, staged and unstaged names, remotes and pre-existing untracked and ignored paths. Only this run's review directory is excluded from the untracked comparison. This verification preceded the separate review commit.

The local [CPU verification run](../results/Clean_replay.txt) includes the 160³ D33R blocked pair for the fine-grid sensitivity analysis. Its RMS was 0.362971 µmol m⁻² s⁻¹. The selected 128³ pair in Figure 10 gave 0.363290. [Regeneration](../results/Recapture.csv) matched the original digests at all five clocks for both histories. The native replay checked the selected field, near and far statistics and displayed values. The public [checker](../check_review.py) verifies the reported tables and exported figures. The [notebook](../notebooks/Forward_review.ipynb) includes ten inline figures. All twelve figures and companion source arrays are in the figures directory.

No scheduled simulation panel remains. The next independent block starts with evidence intake per [Acquisition.pdf](../Acquisition.pdf), before any new outcome is read. Obtain a calibrated particle observation with measured wall access and a separate complete cell challenge. Retain all D01–44 as seen for future tests. Opening a new inverse-design campaign requires a physically feasible charge budget, transfer of the relevant contrast under numerical uncertainty and independent observations of the predicted quantities.
