# Checkpoint 22H — Resource algebra and missing measurements

**32-atom and 127-atom runtime/GPU fit remain unknown.** No actual WSL binary, device memory, host memory, MPI pool layout, storage, SCF timing or allocation is verified. Do not substitute macOS resource measurements. The [resource framework](resource_estimation_framework.csv) is theoretical accounting only.

For a cell volume V in bohr³ and energy cutoff in Ry, the asymptotic plane-wave scale is

\[
N_{\mathrm{PW}}\sim\frac{V}{6\pi^2}E_{\mathrm{cut}}^{3/2}.
\]

An illustrative single-k, single-spin complex128 coefficient term is 16×NPW×Nband bytes. The tabulated ceil(Ne/2) band assumption is only a balanced-spin minimum; magnetic imbalance, empty bands and fractional occupations can require more. The asymptotic count itself is an approximation. It is not a rigorous total-memory lower bound or device-fit test.

Excluded allocations include FFT rounding, dense/smooth charge grids, augmentation, diagonalization/workspaces, history/restarts, MPI/GPU-pool duplication and retained k-point wavefunctions. At fixed cutoffs, the 128-atom cell has four times the parent volume and roughly four times the bands, so the single-block coefficient scale is about 16 times larger. Reduced k-point counts do not automatically reduce peak per-block memory. Four magnetic seeds and U sensitivities should run sequentially; their count is not a justification for concurrent device allocation.

SSSP efficiency gives roughly0.50 times the original wavefunction-basis scale but **2.62 times the density-grid scale**. Precision gives about 4.27 times the original density scale. Header-suggested all-PAW cutoffs produce different terms again. Thus a lower wavefunction cutoff does not prove lower total memory or shorter wall time. PAW/ultrasoft operations and SCF convergence can alter relative cost.

The 32-atom benchmark, 128-atom reference and independent 127-atom IS/FS each need measured future costs after explicit authorization. Timing must capture actual spin/+U and PP settings, SCF counts, wall time, peak host/GPU memory and storage. No overnight completion estimate or127-atom feasibility verdict is made. The future8–10-hour target and 12-hour hard stop remain conditional and are not started in 22H. Phonons and the 4, 572-force reference campaign remain deferred.
