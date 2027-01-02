# Methods and numerical criteria

## Experimental registration and virtual populations

The reference is a single NMC811 map. Native scan rows are y and columns x. The pore, inaccessible and indexing-loss interpretations cannot be separated solely from a missing orientation. We preserve the phase channel, finite orientation support and small-grain filtering. The Site 5 registration hash and 23S channels are checked against the 24Q map provenance. Measured windows are transposed to (x,y). The four windows use zero-based (row, column, side in pixels) of (102,286,16), (143,264,16), (129,511,14) and (38,273,8).

Let $R_i$ be a crystal-to-specimen orientation. The 3-fold rotations about c and the three basal twofold rotations generate the proper trigonal symmetry group $G$. The minimum rotation angle across indexed neighbors is

$$
\omega_{ij}=\min_{S\in G}\arccos[(\mathrm{tr}(R_i^T R_j S)-1)/2].
$$

A 4-neighbor graph connects pairs within 5°. We keep connected components with at least 12 pixels. Interior profile estimates exclude the scanning edges. The archived grain-average convention aligns symmetry-equivalent rotations before averaging. With area $A$, equivalent diameter is $2\sqrt{A/\pi}$. Aspect ratio is the square root of the larger to smaller in-plane second moment eigenvalue ratio, including pixel area. Full disorientation and unoriented pole gap $\arccos|\mathbf c_i\cdot\mathbf c_j|$ answer different questions. Each contact length counts shared pixel edges once.

The frozen slotted envelope uses µm, $|x|<2$ and $|y|^{2.4}+|z|^{2.4}<1.94^{2.4}$, with $|x|<1.5,\ y>-0.25,\ |z|<0.125$ removed. The 80³ grid is sampled at $-2+0.05(i+0.5+\phi)$ for $\phi=\pm0.25$ in all directions. The site owner minimizes

$$
(0.45\,\Delta x)^2+(\Delta y)^2+(\Delta z)^2-w_i .
$$

Nine historical sites are compared with 800 uniform sites and the same 800 sites with 80 fixed weights of $(0.35\ \mu\mathrm m)^2$, the remainder zero. Both placements have 48.69 µm³ active volume. The virtual grains may touch the particle boundary. Each connected 2D profile at each axis and plane counts once in the pooled quantiles. This weights the observed cuts, not the parent or 3D grain populations. In the size gate each parent must meet Q10/Q50/Q90 relative tolerances of 15%/10%/15% at both placements. Require six of eight blind parents. No tuning used the blind sections.

The ideal labeling control uses site identities. Stress tests use eight neighbors or merge adjacent poles by full 5° disorientation, with and without deterministic 80² blocks of the measured phase mask. The latter blocks are recycled through slices as a missing-index sensitivity. They cannot represent depth-resolved voids. In the pulse crop the same seed drives site generation and a reproducible draw `default_rng([seed,240502])` selects a rotation from the nine donor grains sorted by archive key for every site. X and y indices are 34 through 45 and z is 50 through 51. The phase is −¼ pixel unless explicitly varied. Each native label is repeated in all axes at refinement. No geometry is smoothed on the finer grids.

## Particle boundary problem

Let $X$ denote dimensionless Li site occupancy, $C$ the fixed site density, $D_0$ the fast diffusivity, $r$ the fast-to-slow ratio and $\mathbf c_g=R_g(0,0,1)^T$. In each grain,

$$
\mathbf D_g=D_0[\mathbf I-(1-r^{-1})\mathbf c_g\mathbf c_g^T],\qquad
\mathbf J=-C\mathbf D_g\nabla X,\qquad C\partial_t X=-\nabla\cdot\mathbf J .
$$

Flux is signed in a fixed Cartesian frame in µmol m⁻² s⁻¹ after multiplying SI values by $10^6$. At an internal contact with normal from − to +, the two outward fluxes cancel and $J_n=C D_0 (X^- - X^+)/\ell$. A shared trace recovers the zero-resistance limit. The sheet conductance is zero. Faces are insulating except the designated port. Positive current extracts Li. For $u=X-X_0$, $\beta_T=2RT/F$, and a 1 V per unit filling scale $s$,

$$
j=4\sqrt{X_s(1-X_s)}\sinh[(v+s u_s)/\beta_T]\ \mathrm{A\,m^{-2}},
\qquad F\mathbf J\cdot\mathbf n=j,\qquad
\int_{\Gamma}j\,dA=I_\mathrm{ref}V_\mathrm{patch}/V_a .
$$

Here the flux in the boundary equation is SI. The common rise $v$ is relative to the initial equilibrium for this particle law. History A uses 90 s at 1 mA, 90 s at 0.25 mA and 60 s at 0.5 mA. B exchanges the first two intervals. Both finish at the same load and $\bar X=X_0-0.1425/(V_aFC)=0.79320723712846$. At 240 s with current removed, the massless trace problem is solved at fixed bulk filling. We distinguish loaded 240, instantaneous interruption `zero`, 242 and 360 s. Zero net current permits local exchange of both signs. The primary lag is $C(\bar X-\langle X_s\rangle_A)$, positive for surface depletion. Sort signed face current densities descending and average the top 5% by active area, fractionally including the cutoff face.

For dimensionless pitch $h=\Delta x/L$, unknowns are cell means and normal face traces. The local quadratic form uses $h(G^T\hat D G +4 M^T\mathrm{diag}(\hat D)M)$ for $\hat D=D/D_0$. $G$ takes opposite face differences and $M$ subtracts the cell value from each opposite-face mean. A resistive seam contributes $h^2 L/\ell$ times the squared trace jump. Backward Euler adds cell mass $h^3L^2/(D_0\Delta t)$. A sparse factorization supplies the trace response. Exact elimination of the common potential for trial surface occupations precedes Newton updates. The reported vector uses the reconstructed gradient. Independent bulk and interface audits use the full normal numerical currents including stabilization. A cell vector alone cannot establish finite-volume balance.

## Field verification

For equal volumes let $\langle\cdot\rangle$ denote the volume mean. Restrict both compared fields to 50 nm using block means and check physical volume, masks and origins separately. The 25 and 16.67 nm grids are compared through their common support. The face integrals and the area tail use native face areas. Neither mesh is an exact reference. The working discrepancy is

$$
E=100\sqrt{\frac{\langle|\mathbf J_h-\mathcal R\mathbf J_f|^2\rangle}{\langle|\mathcal R\mathbf J_f|^2\rangle}}.
$$

Use analogous component RMS errors, including the share of the summed squared discrepancy. The volume-weighted angle uses atan2 of the cross-product norm and dot product where both magnitudes exceed 1% of the reference RMS. At 240 and 242 s require $E\le5$%, angle ≤5°, coverage ≥90%, and a top-current change ≤5% at load. For reference components ≥5% of the total RMS the relative limit is 10%. A weaker component must be within 1% of total RMS in absolute terms to count as small impact. A relative error above 10% still leaves it unresolved. We classify floating-point floor signals below $10^{-12}$ µmol m⁻² s⁻¹ as zero for reporting only. No numerical pass is granted from a relative ratio there. Raw routines retain their original floating-point results.

All accepted primary solves must meet the native 24Q requirements for occupancy, inventory, face rate, kinetic inversion, discrete residual, local balance and source. The maximum of the first five native checks must be below $10^{-10}$ and scaled source residual below $10^{-8}$ µA. The values are mixed-unit checks and retain their individual fields. We also require mean filling change below $10^{-10}$ in rest, and integrated current agreement within $10^{-23}$ A. Half-step tests hold space fixed. The two preselected patches add 0.125 s on the 50 and 25 nm grids. The third-mesh comparison uses 0.5 s and the 25 nm half-step comparison in `mesh23` and `step2` projects to 50 nm. The separate `time_*` checks use each native grid.

### Independent slab test

For an isotropic homogeneous slab, a flux step $q$ in mol m⁻² s⁻¹ at the right boundary produces, for age $t>0$ and $\xi=x/L$,

$$
\Delta X=-\frac{q}{C}\left[\frac{t}{L}+\frac{L}{D_0}\left(\frac{\xi^2}{2}-\frac16-\sum_{n=1}^{80}\frac{2(-1)^n e^{-\lambda_n t}}{(n\pi)^2}\cos(n\pi\xi)\right)\right],
\quad \lambda_n=D_0(n\pi/L)^2.
$$

Superpose the changes in imposed current at 0, 90, 180 and 240 s. Differentiate for signed flux, integrate the Fourier terms over each cell with a sinc factor, and evaluate the surface separately. The instantaneous bulk uses the left limit. The test isolates a symmetric diffusion limit. It does not validate the anisotropic grain law.

### Reproduction notes

`kit/docs/CRITERIA.md` gives the original rules. `seed24Q/ebsd/pulse.py`, `kit/tools/pulse24s.py`, `code/worker24.py` and `code/extra_fields.py` contain the physical solve and reductions. `code/temporal.py` contains the independent slab series. The additional held-network test follows `REFINEMENT.md`. The registered labels, scores and test denominators stay fixed.
