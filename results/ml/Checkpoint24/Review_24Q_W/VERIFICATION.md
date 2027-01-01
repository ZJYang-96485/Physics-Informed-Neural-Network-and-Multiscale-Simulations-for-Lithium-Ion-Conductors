# Verification and resource record

## Scope and custody

Windows execution began at 05:18:16 UTC on 31 December 2026. The single deadline was 20:18:16 UTC. Forward production stopped at 17:56:29 UTC after 12 h 38 min. Verification and release packaging used the remainder, including the time reserved beyond the production cutoff. The [runtime snapshot](provenance/runtime.json) covers 12 h 50 min through the independent replay. The outer delivery receipt, stored beside the ZIP, measures release sealing separately to avoid including a file's own hash in its contents.

- Both supplied archives were read under a new compact run directory. [Registration](registration.json) includes the original ZIP fingerprints, protocol, solver and observer plan hashes. The observer implementation was checked against its own pins. Separate [section](ebsd/plan.json), [same-side](ebsd/halves.json) and [retrospective experiment](experiment/plan.json) records distinguish exposed tests from extensions.
- Verified 1,067 protected paths, the 18 kit references, the 197 files listed in the pinned 24P manifest, all six published historical plans, and 198 Git tree entries including that manifest. The original digital archive and working checkout retained identical HEAD, refs, index and status fingerprints. The 24P extended verifier passed. There was no new remote operation or publication.
- [Materials records](materials/sources.csv) and [orientation provenance](ebsd/sources.json) provide the additional archived source joins. The native 5,407,426,170-byte orientation archive was rehashed in place. Euler, phase and angular-deviation channels agreed with the retained source. The archive was not copied.
- The run used the available Codex/Astra environment. The available model identifier for delegated review was `gpt-6.3-astra`. No distinct Pro tier was exposed for verification. Numerical reproducibility depends on the pinned scripts, inputs and [Windows environment](provenance/environment.json).

## Independent replay from a fresh copy

The machine-generated evidence and validation programs were copied to an empty directory and checked with a new manifest. Independent solver and scoring checks ran without network access. The optional origin comparisons also read the local archives. The scientific tables and solver sources were unchanged between that replay and the final review. Later additions include reports, plots, the paired Wilson table, the decision-count checker and a root-verifier call to that checker.

| Check | Observed result |
|---|---|
| Clean sample plus 24P linkage | Passed in 244 s including hash checks, recalculation of the detector, four D48 32³ B/S arms, a second solver on SF, two EBSD demonstrations and experimental rerun. |
| Direct 64³ numerical replay | Passed D48 SF and D240416 BR for A, original placement, 0.5 s steps. Event voltage, lag and net particle current differences were zero. Both signed planes and their matching traces passed comparison. D240416 SF active surface patches also reproduced. |
| Complete measured-orientation comparison | Rebuilt native inputs and all nine grain rotations. Repeated five steady fields, all 33 supplied pulse settings, 256 extension cases and 2,023 events, including mesh and step comparisons. Full run 570 s. |
| Complete same-face study | Recomputed 132 cases and 924 events in 302 s. Labels, areas, currents, orientation assignments, voltage contrasts and selected fields matched. |
| Experimental origin | 2327 compact arrays regenerated against archived measurements. Historical 24P transformations, forecasts and tables replayed, including 160 main and 1,704 sensitivity forecasts. Original MJ1 spreadsheets were not reacquired. |
| Atomistic source reconciliation | Numerical profiles and member receipts, phase IDs, original records and calculation joins passed source replay. No new DFT result is implied. |
| Figure audit | Regenerated the five primary scientific PDFs, the decision sheet and the four-page Site 5 PDF byte-for-byte. Inspected rendered figures and their [overview](figures/Overview.png). |
| Scope boundary | Full event and threshold reanalysis covers the complete package. Fresh numerical reintegration covers the named synthetic examples and all experimental-section scenarios. It does not constitute a second integration of every synthetic case. The numerical checks do not verify the inputs against real, matched cell behavior. |

## Accounting

[Blocks](provenance/blocks.json.gz) and [jobs](provenance/jobs.csv.gz) reconcile 1,333 successful particle jobs with the released identifiers. These comprise 1,327 ordinary trajectories including four repeated historical arms and six independent solver checks. The four surface replays and the EBSD calculations are separate jobs. The assessment includes 188 other verified historical controls. The 1,515 arm rows represent numerical variants, without implying 1,515 specimens.

The snapshot sums **95.10 sampled CPU-hours**. This is a lower estimate. The controller sampled worker process trees, so very short children and three interrupted attempts without exit receipts can be missed. Wall times overlap across parallel workers. At most eight workers ran with one numerical thread each. We used AC power and the 25% available-memory threshold. Minimum observed available memory was 10,607 of 32,175 MiB. The largest sampled process-tree working set was 617 MiB. The recorded GPU temperature range 47–55 °C was a cooling proxy only. It is not a measurement of CPU junction temperature.

Compact mode counted the full D run tree, temporary files and replay. The cap was 256 MiB, with 64 MiB held for the finish phase. A 48 MiB pending allowance covered the combined write and replay peaks. Guards checked volume identity, free space and power on admission, before guarded writes and at approximately ten-second intervals during long workers. The first verification tree occupied 40 MiB including work data. Two external free-space dips on C triggered holds. See [failure record](FAILURES.md) for measured shortfalls, interrupted IDs and recovery. The system-wide changes in free space cannot be used as a measure of the research files written.

## Review standard

The small [offline verifier](verify.py) checks every listed hash, the original plan and code identities, job-to-table mapping, mandatory arms, conservation gates, derived rows, the detector and headline counts. The [commands](REPRODUCE.md) distinguish numerical replay from archive-dependent provenance checks. Verification here means agreement under the recorded model and assumptions. The specimen-level transfer test remains outstanding.
