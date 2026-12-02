# Task E handoff: mobility requires a kinetic network

No new DFT, MD, kMC or phase-field simulation was run in CP21. For consistent stable basins and one saddle,

\[E_{a,i\to j}=E^\ddagger_{ij}-E_i,\quad E_{a,j\to i}=E^\ddagger_{ij}-E_j,\quad k_{ij}=\nu_{ij}\exp[-\Delta G^\ddagger_{ij}/(k_BT)].\]

Network site energies, forward/reverse rates, vacancy or interstitial concentration, attempt frequencies, charge state/SOC, temperature and correlated motion are required. The source range label cannot replace a directional rate barrier when an internal basin lies below both endpoints. A connected geometric graph is not proof that all kinetically relevant edges exist.

Validated rates can feed kMC and be checked against MD; tracer and collective charge diffusion must remain distinct. A Nernst–Einstein estimate requires justified charge-carrier density and correlation assumptions, not just `exp(-predicted_barrier/kBT)`. Phase-field modeling additionally needs free energies, mobilities, interfaces and mesoscale boundary conditions. None of those coefficients were inferred from these regressions.

Acquisition should first close missing independent symmetry orbits and verify endpoint/saddle convergence, then establish a consistent rate network before an effective transport or conductivity claim. Materials selection also requires phase stability, voltage/capacity, electronic transport, cycling and synthesis evidence beyond this model.
