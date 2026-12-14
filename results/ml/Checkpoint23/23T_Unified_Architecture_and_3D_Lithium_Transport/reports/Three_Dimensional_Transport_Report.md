# Three-dimensional lithium transport

## Physical question

Can two grains or particles with the same averaged inputs concentrate lithium transport in different places? The answer depends on topology, tensor alignment and boundary access. All fields below are computed in an active solid. The experiment supplies some geometry and parameter constraints. It supplies no direct field labels.

## Conservation and units

Let lengths scale by the enclosing cube side L, concentration by a positive increment Δc relative to a reference, diffusivity by D₀, time by L²/D₀, flux by D₀Δc/L and integrated flow by D₀Δc L. Hats are suppressed. The source scale is D₀Δc/L². Every simulation value without a separate SI unit is dimensionless. A normalized unit gradient is a perturbation problem. Zero and one do not denote empty and fully lithiated cathodes.

$$\partial_t c_i=-\nabla\cdot \mathbf J_i+S_i,\qquad \mathbf J_i=-M_i\nabla\mu_i,\qquad D_i=R_iD_i^{cr}R_i^\mathsf{T}.$$

Use the strictly convex linear-response free energy $f=c^2/2$, so $\mu=c$ and $M=D$ in scaled variables. This is the Fickian limit. The chemical-potential field is a normalized conjugate variable. It is not a measured voltage or absolute molar chemical potential. A nonlinear law would need a different state update.

The primary end faces at coordinate 0 and 1 have potential 1 and 0. Every other exposed or void face is insulating. G is half the difference of the two signed total terminal outflows for unit drive and nominal unit area. It includes the footprint. For a shaped body it depends on the boundary condition. The separate affine test prescribes $1-x_j$ over all exterior faces, including holes, and collects the boundary first moments. The 42 resulting symmetric response matrices depend on this imposed boundary condition. Their largest reciprocal defect is $6.67\times10^{-12}$. The volume current plus sheet moment agrees within $7.66\times10^{-12}$ and the smallest eigenvalue over the set is 0.262. These matrices are distinct from three insulated cap tests.

## Conservative face construction

A two-point scalar stencil would omit off-diagonal fluxes. We use a cubical hybrid scheme in the spirit of [Droniou et al.](https://arxiv.org/abs/0812.2097), adapted to the existing 23L trace solver. For a cell of side h, B is the 6 × 3 stack of signed unit face normals in x−, x+, y−, y+, z−, z+ order. For the local face potentials z,

$$H=h(BDB^\mathsf T+|B|\operatorname{diag}(D_{11},D_{22},D_{33})|B|^\mathsf T),\quad
W=(H^{-1}+\operatorname{diag}(\beta_f/(2h^2)))^{-1},\qquad
q=W(\mathbf1c-z).$$

The first term is affine exact. The second penalizes pair-mean inconsistency and gives conductance $2hD_{ii}$ on each half-cell for diagonal tensors. A finite jump adds half the series resistance on each side. $\beta=R_nD_0/L$, with $R_n$ in s/m. Perfectly blocked faces use zero normal current, without an arbitrarily large finite coefficient. Inactive cells have no unknowns. A disconnected floating component receives a gauge. Throughput cases without a spanning path are excluded.

Backward Euler gives $m=h^3/\Delta t$, $b=mc_{\rm old}+h^3 S$ and $c=(\mathbf1^\mathsf T Wz+b)/(\mathbf1^\mathsf T W\mathbf1+m)$. Set m to zero at steady state. Assemble one equation per free trace. The two incident bulk outflows sum to the outgoing tangential sheet current. Planar nearest neighbors with the same oriented grain pair carry $\tau(z_i-z_j)$ with $\tau=P/(D_0 L)$ where P is a sheet product in m³/s. Their graph uses the 23R Laplacian. No interfacial capacity is assumed. The sheet ends at steps, triple lines and changes of pair. This conservative closure can underconnect real sheets. It does not determine a material-specific sheet law. The tested plane can also be contacted explicitly at its two ends.

The field vector $B^\mathsf T q/(2h^2)$ is the cell mean of an RT0-type extension whose normal component varies linearly between opposite faces. Its divergence equals the signed outgoing sum divided by volume. The six q values and explicit sheet currents are authoritative. The field mean alone cannot resolve which subfacet carried lithium. Sheet flows are separate from the bulk vectors. Streamlines use the affine component inside each cell, integrate to the next face and stop at exits or reversals. They omit tangential travel along the sheet and do not represent time trajectories.

## Verification, admission and refinement

[44 tests](../data/Verification.csv) cover isotropic and anisotropic axes, full rotation, symmetry, a coordinate cycle, two-material slabs with and without resistance, a blocked plane, a sheet with analytical end currents, 23L and 23R regressions, source-driven diffusion and 12 transient mass steps. The rotated manufactured solution is the product of three sine functions. Its analytic source includes mixed derivatives. From 5³ to 10³ to 20³, relative concentration error was 9.18%, 2.36%, 0.60% and vector error was 5.30%, 1.66%, 0.48%. An aligned 673.15 K LiCoO₂ tracer tensor was checked along its principal axes. The contrast near 28,333 is not qualified for arbitrary polycrystals by this test.

The [steady manifest](../data/Simulation_Manifest.csv) contains 222 attempts on 42 stochastic parents plus two CT crops grouped by loading. The 12³ families are equiaxed, elongated, radial, mixed, cracked, neck and atlas, six parents each. Each has three moderate drives and a low or high sensitivity case. The first six also receive matched variants. The 18³ CT masks use isotropic control values. Seven 36³ outputs, affine matrices, pulse trajectories and refinement probes are separate diagnostics.

The principal scaled tensor is diag(1,1,1/8) with β = 0.06 and τ = 0.003. Other rows record contrasts 1.5 and 64, an illustrative [010] ratio of 32, cubic limits, β from 0 to 0.32 and τ from 0 to 0.012. These are specified numerical stress tests. The low/high comparisons jointly vary interfaces. The conductive/resistive variants jointly vary β and τ at fixed tensor. No fitted material constants should be inferred from either contrast.

The discrete gate requires finite fields, a spanning mask, cells in [0,1] to $10^{-7}$, global balance below 0.001 of the larger of total absolute external flow and net local forcing activity, and the largest unprescribed face or cell residual below $10^{-6}$ times peak absolute cell-face current. Denominators have a $10^{-12}$ floor. **208 passed** on 43 parent IDs. The worst passing global and local values were $2.37\times10^{-11}$ and $3.16\times10^{-11}$. Eleven cell-bound violations and three disconnected CT directions remain in the table. Relative residuals for near-zero flow are ill-conditioned.

**A stricter trace test passed only 52.** Of 949,016 traces in cell-qualified cases, 1,291 fall outside the same tolerance, including 1,091 exterior and 116 grain-interface traces. A symmetric positive definite local block need not be monotone. These remain discrete benchmarks, unsuitable as bounds-guaranteed concentrations or direct kinetic boundary inputs. There was no clipping. [Trace audit](../data/Trace_Admissibility.csv)

[Resolution tests](../data/Resolution_Probe.csv) use 12 selected parents. Restrict the finer result by averaging eight child cells where every child and its coarse parent are active. This excludes some newly resolved surfaces. Use all terminal flow for G. From 12³ to 24³ with fixed coarse labels, median changes were 6.32% in G and 8.76% in J. Rebuilding the geometry produced 3.23% and 24.13%. G00 changed by 0.12% and 20.00%. The [24³ to 48³ follow-up](../data/Focused_Refinement.csv) yielded medians of 2.97% and 14.60% with mean-angle median 4.66°. Ten passed 5% in G and none passed 10% in J. These are two-grid sensitivities, not error bounds. Staircase changes, contact areas and planar sheet interruptions remain major limitations. Local hotspot design is a NO-GO.

## Physical contrasts

- The equal-octant controls have identical volume-weighted texture, grain geometry and total interface area. A connected fast band gave G = 0.4909 and a transverse slow barrier gave 0.03915, a 12.5-fold contrast. This deliberately isolates ordering in a simplified tensor field.
- Across six matched cap tests, radial alignment increased G in five. Median change +6.17%, mean +18.03%, with one large response. The ordinary frame permutation preserves the grain-count distribution only. The equal-volume octant test controls weighted texture. Opening the slit lowered G in all six by 31.0% on average. The paired parent bootstrap interval was 25.9–37.5% loss, descriptive at n = 6. [Matched table](../data/Matched_Contrasts.csv)
- The reservoir probe imposes $q_{\rm out}=0.9h^2(z-c_{\rm res})$ on externally connected faces. It starts at 0.08 with reservoir 1 until scaled time 0.12, then 0 through 0.24. This is linear exchange with no electric potential, current controller or Butler–Volmer law. The G00 slit increases accessible area from 5.72 to 6.84 and reversal mean concentration from 0.492 to 0.588. Integrated inventories 0.391 and 0.433 confirm an effect beyond the changed solid volume. This is one pair at 16³. Halving the step from 0.006 to 0.003 changed median vector fields by 1.85% and 1.49%. All 240 updates passed mass checks with maximum imbalance $4.95\times10^{-14}$.

## Spatial port recovery

Partition the free trace system into all grain contacts p and grain interiors i, including free exterior traces. Factor each interior and retain $z_i=A_{ii}^{-1}b_i-A_{ii}^{-1}A_{ip}z_p$. Assemble the signed Schur complement with tangential links. With just the port solve, interior fields are unavailable. The stored affine lifts recover the interior traces and then c and q. Only anchored steady problems were condensed.

[Fourteen paired references](../data/Port_Recovery.csv) reduced a median 4,411 free values to 832 ports. Exact lifting passed all joint gates, with maximum vector difference $1.76\times10^{-11}$ and perfect decile overlap. Median full solve took 6.63 ms, offline condensation 34.49 ms, port solve 10.83 ms and port solve with lifting 11.68 ms. There is no speedup on these meshes. The full timing includes recovery. Local SVD preserves constant shifts but drops high-gradient modes. Median vector errors were 131.6% at rank 4 and 62.7% at rank 16. Pooling one value per grain pair gave 85.4% with median hotspot Jaccard 0.202. Approximate methods failed the joint gates. Truncated timings include SVD construction. A useful next test would preserve interface modes in a flux-weighted basis, with offline work reused over many independent drives.
