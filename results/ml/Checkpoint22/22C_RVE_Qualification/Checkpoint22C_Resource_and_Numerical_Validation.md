# Checkpoint 22C — Resources, numerical acceptance and preservation

## Resource design and limits

Physical RAM: 16.0 GiB. Available RAM at schedule registration: 3.48 GiB. CPU count: 8. Free disk at registration: 26.0 GiB. Required packages already existed; none were installed.

The frozen memory estimator is 192 MiB+600bytes per accessible voxel+48bytes per ROI voxel. It accounts conservatively for inspected CP22B COO/CSR construction, retained edge arrays, conversion temporaries, CG buffers and process overhead. It is checked against actual child-process peak RSS, not asserted as a rigorous bound. All candidate octants/reconstructions were checked before choosing the uniform126³ schedule. The full 252³ estimate is 5.10 GiB and 7,518,137accessible unknowns; it was not attempted.

Each physical solve runs the **unchanged** CP22B solver in a single isolated child, with one numeric thread. The parent samples available RAM/RSS every 0.05 s and checks the OS-reported child peak afterward. Estimated or observed solver memory above50% of currently available RAM stops the study. A90 s parent guard supplements the original CG timer. The total1,800 s budget counts measured worker wall time, including startup/source reads, and persists across resume. No new case is launched with less than 92 s allowance.

Observed peak worker RSS: 0.694 GiB. Maximum recorded estimated/observed memory fraction: 31.9%. Charged worker wall: 1022.3 s; solver-reported assembly/solve time: 920.4 s. Stop reason:`None`. Overall elapsed project time and versions are reported separately in `execution_summary.json`.

## Numerical validation

The 20existing CP22B analytical test classes were rerun without invoking their historical preflight main. They test open/closed domains, straight channels, series/parallel layers, periodic seams, isolated pockets, coefficient scaling, conservation, energy and invalid inputs. The existing independent16³ direct-versus-CG check remains hash-verified. Its agreement is a linear-solver check, not proof of whole-image representativity.

All promoted cases require CG convergence, flux balance<=2e-5, energy-flux consistency<=2e-5, concentration bounds and valid normalized coefficient bounds. Largest recorded flux imbalance: 0.0000010; energy discrepancy: 0.0000009. Cases that fail physical/numerical gates remain rejected even if CG terminated successfully. Accepted: 132; rejected attempts: 0; not attempted: 0.

The previous 32³ fixed-geometry2×→3× subdivision changes of 0.76–1.34% are retained as limited local discretization evidence. No extensive refinement was repeated and no unresolved physical pores were invented. Native larger-ROI size convergence is a separate test.

## Resume and provenance

Per-case source/mask/solver hashes, ROI coordinates, BC, unknowns, iterations, timing, residuals, flux/energy and concentration extrema are saved incrementally. Normal resume skips existing accepted **and failed** attempts; pending cases retain the same frozen design. An interrupted in-flight case has a conservative 90 s allowance charged when elapsed work cannot be established; this is explicitly distinguished from measured time. No case is rerun to obtain a favorable value.

A new baseline uses the current actual Git HEAD. CP22A/22B provenance and historical protected-file hashes were verified without calling obsolete HEAD assertions. Final preservation and source/output manifests demonstrate that all prior CP17–22B scientific files remain unchanged. No full-source copy, new solver, new dataset download, model fit, atomic simulation, commit or push was performed.
