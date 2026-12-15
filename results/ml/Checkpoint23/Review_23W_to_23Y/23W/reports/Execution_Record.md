# Execution, cost and preservation

The local work started at 2026-12-14T17:38:00-06:00 and closed the scientific ledger at 2026-12-14T21:33:51-06:00. The interval was **3.931 elapsed hours** including analysis and waiting. Recorded CPU consumption was at least **20.531 CPU-hours**, from 6,843 job receipts plus separately charged drivers. Packaging and clean-extraction timing are in the external bundle/Verification.json. Do not add parallel wall times together. The ledger excludes some setup, data movement, process startup and verification costs. No paid resources or energy estimates were used.

## Workstation and resource use

The Windows 11 host has an Intel Core Ultra 9 275HX with 24 logical processors and an RTX 5080 Laptop GPU. BLAS and OpenMP were limited to one thread per process. Sparse field solves and small regressors used CPUs. The 12 archived LiCoO₂ force comparisons ran in the existing separate CUDA environment using the verified weight hash recorded in [Forces](../logs/Forces.json). Their total script time was 24.39 s. No system or driver changes were required.

The [AC and hardware monitor](../logs/Hardware_and_Resource_Log.csv) recorded 699 samples from 2026-12-14T17:40:01-06:00 to 2026-12-14T21:33:25-06:00. AC was present in 699 samples. Minimum available RAM was 5.30 GiB and minimum free research-drive capacity was 215.75 GiB. The highest sampled GPU temperature was 56 °C. The maximum sampled GPU memory use was 1055 MiB for the whole device. Short GPU peaks may be missed.

## Largest measured CPU costs

| Receipt group | Tasks | CPU hours | Summed worker seconds |
|---|---:|---:|---:|
| Texture | 396 | 3.659 | 13,335.4 |
| Nominal | 727 | 3.649 | 13,289.8 |
| Matched | 1,296 | 2.232 | 8,158.4 |
| critical | 84 | 2.079 | 7,597.2 |
| deep | 96 | 1.348 | 4,930.2 |
| area | 168 | 1.138 | 4,143.8 |
| switch | 114 | 1.100 | 4,012.9 |
| finer | 144 | 0.802 | 2,928.3 |
| Interaction | 384 | 0.707 | 2,585.7 |
| Rotations | 288 | 0.554 | 2,029.7 |

Each timed task is counted once, including reused orientation pilots and labels. The forecasts bill each virtual policy for the same work when it selects the same parent. The physical run stores just one result per label. Policy comparisons include feature generation, training, calibration and verification. The separate blind audit is common to all policies. [Task records](../data/Job_Cost.csv) · [Driver records](../data/Driver_Cost.csv) · [All stages](../data/Compute_Cost.csv) · [Policy accounting](../data/CPU_Accounting.csv).

## Failures and changes

- The first historical channel replay constructed the wrong parent-name prefix for the archived digest. All 128 identifier checks stopped before accepting results. The original naming was restored. The corrected replay verified digests, reference G and status. All aborted attempts are retained and billed. An early pilot also passed a duplicate parameter before solving. The CUDA interpreter lacked the optional monitoring package and was separated from the resource monitor. These short setup failures have no independent compute receipts.
- The first memory floor of 14 GiB stalled an idle 96³ worker after seven completed tasks. It was restarted from the seven receipts with a 7 GiB floor after observing a 2,398 MiB worker peak. All 24 tasks finished. This changed the memory admission guard only. [Restart record](../logs/Mesh_Resume.json).
- Two Cambridge repository API requests returned 503 and two full-text XML requests timed out. The campaign recovered three machine-readable metadata responses, used the archived records and reviewed primary publications. [Access log](../data/Retrievals.csv). Missing registration prevented a real-state calibration. The inverse test therefore uses synthetic observations.
- The revised steady method did not generalize to every channel or to transient uptake. All 36 full reserved fine pulse histories failed the bounds test. Maximum excursion outside the unit interval ranged from 0.002347 to 0.012578. No clipping was applied. Alternative time sequences and penalties are reported separately. All rejected cases remain in the denominators. [Qualification](../data/Reserve_Admission.csv).
- Follow-up grid tests on historical ties, area exchanges, all new family members and the selectable ML pools were added after the original tests exposed near ties. Each has a separate ledger. The proposed stricter prediction gate and texture correlations are exploratory. They were excluded from the original acquisition and ranking rules.

## Deliverables and protections

The [field audit](../logs/Field_Audit.json) indexed 4,978 files (5.939 GiB) including 868 steady field files, 999 two-frame bath files and 2,997 time series. It checked the stored G, pulse inventories, peak spread and matched filling against reported values. Interpolating the spread directly and evaluating the spread of the interpolated field differed by at most 1.28e-07. The portable subset contains 3,120 field files. The [notebook](../notebooks/Checkpoint23W_Review.ipynb) executed all 8 code cells and passed schema validation.

[Before](../logs/Preservation_before.json) and [after](../logs/Preservation_after.json) checks agreed on 9,905 protected files, including both Friday PDFs. Separate regression scripts checked 707 indexed 23U files and 3,124 indexed 23V files. The U, V and physics-source ZIP hashes matched their prior manifests. The [archive check](../logs/Archive_After.json) recorded zero tracked edits on main at 33cc58912ee826a71eff970a8995e92d24bee163. All new results are local in the 23W directory. There were no commits, pushes, external writes or destructive cleanup.
