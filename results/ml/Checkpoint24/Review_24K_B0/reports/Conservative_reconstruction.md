# Current-constrained reconstruction and 24K-B validation

## 1. The physical distinction

The [signed-field analysis](Mathematical_methodology.md) shows that highly correlated Cartesian vectors can still miss the relative-error criterion. A zero-mean correction preserves a coarse vector average but does not provide a common face current. We therefore tested a second model on interior cells using a finite-volume graph. This is a static reconstruction from four existing states at a single clock. It is not an additional time step.

Let $h=1/n$, $d_k=D_{kk}/D_0$ and $j_k=J_k/J_*$. In normalized coordinates, $u=c/c_*$. With one oriented incidence row per edge and positive conductances $G_e$, form

$$
L=B^\mathsf T\operatorname{diag}(G_e)B,\qquad
Q_e=G_e(u_i-u_j),\qquad
Lu=s-q_{\partial}.
$$

The boundary term is the sum of outward signed currents at each bulk node. A prescribed bulk source $s$ stands for the inferred divergence, or the negative local storage rate in a transient equation. Sheet nodes have zero storage. A positive imposed outflow requires a positive integrated $s$. An opposite-face pair is counted with the same Cartesian direction when computing a bulk vector.

- Internal grain neighbors along $k$ use $G=hd_k$.
- A grain crossing has a shared sheet node. Each half contact uses $G=(1/(2hd_k)+\beta/(2h^2))^{-1}$ with $\beta=0.06$.
- At each sheet edge shared by $m$ faces, connect all incident pairs with $G=2\tau/m$ and $\tau=0.003$.

The operator implementation (`patch.py`) assembles the sparse Laplacian using only local labels and axes. It retains finite jump resistance and lateral sheet conductance inside a patch. There is no averaging of concentrations across different grains to erase the jump. The historical output is a bulk-cell vector, including the normal bulk-to-sheet contributions. Tangential sheet currents enter the balance equations and are not added a second time to the bulk vectors. For physical flux multiply the sum of oppositely oriented outgoing face currents by $J_*/(2h^2)$ with the proper face signs.

## 2. Conservative face profiles

Use solid 32³ cells with six solid neighbors, fully occupied subvoxels and solid opposite face neighbors. The matched plane passes through the last fine layer of coarse index 15 in x. The single-block test includes 640 of the 764 candidate cells per orientation. It excludes incomplete solids, exposed slot mouths and outer boundary cells, so it cannot validate the near-surface exchange law.

For a face shared by coarse cells $i,j$ in positive coordinate direction $k$, let $v=(J_{i,k}+J_{j,k})/2$. Let $\mathbf t_f$ be the centered tangential fine-face coordinate measured in coarse-cell widths. Define

$$
K_f=\left(\frac{1}{2d_{i_f,k}}+\frac{1}{2d_{j_f,k}}+\beta n\,\mathbb 1_{g_{i_f}\ne g_{j_f}}\right)^{-1},
\quad \delta K_f=K_f-\overline K.
$$

Here $i_f,j_f$ index the two fine solid neighbors. $K_f$ represents the normal pathway with two half contacts. It is a feature for redistributing a prescribed face total. It does not replace the sheet operator inside the tile. With concentration in mol m$^{-3}$, define

$$
J_{f,k}=v+\theta_1\mathbf t_f\cdot(\nabla J_{i,k}+\nabla J_{j,k})/2
+\theta_2\,v\,\delta K_f
-\theta_3\,0.032(c_j-c_i)\delta K_f .
$$

The same formula applies from either side with the coordinates ordered from low to high. The outgoing current is $\pm h^2 J_{f,k}/J_*$. Each added term has zero mean on that face. Opposite observers obtain identical Cartesian fluxes and opposite outgoing signs. The same three coefficients apply to all four absolute states. Uniform and linear controls use $(0,0,0)$ and $(1,0,0)$.

The signed combination of the four states is linear in these basis functions. A bounded ridge model minimizes plane H squared error against the historical cuts. Each training orientation contributes its mean squared error. The penalty equals 0.01 times the sum of diagonal Gram entries times the corresponding squared coefficients. All three coefficients are bounded to $[-2,2]$. The face training data include both assignments of all 11 training parents. The remaining parent contributes neither assignment. The training statistics, physical face weights and control results are in [patch weights](../results/patch_weights_160.csv) and [ablation results](../results/ablation.csv). No predictors use parent identity. The penalty and basis choices are retrospective.

For a single block of $N$ fine bulk nodes, take $s_i=\sum_f Q_f/N$ for each bulk node and zero on each sheet. Solve with one null coordinate removed and shift the solution to recover the archived coarse mean. We verified that the entire coefficient box keeps the local concentration bounded by propagating a worst-case absolute basis sum. The maximum 160³ equation residual across the basis solves was $3.20\times10^{-18}$ in normalized current units. Shared prescribed face mismatch was zero on 30,100 matched faces per orientation. This checks a local algebraic balance, not the derivative of a missing transient state.

## 3. Testing the artificial seams

For the uniform-current control, extrapolate the interface state from either side of the independently reconstructed blocks. Subtract the outgoing resistance drop through that half cell and the half jump resistance on a grain crossing. The mean of the per-orientation RMS mismatches was 75.28 mol m$^{-3}$ at 160³. Equal normal currents alone do not guarantee a compatible interfacial potential. This observation motivated the eight-cell tile test (`joint.py`).

A tile combines $2\times2\times2$ adjacent 32³ cells with a single connected graph including internal grain sheets. Each tile holds $8r^3$ bulk nodes plus its sheet nodes, $r=n/32$. Tile boundaries receive the held-out profiles above. The target is the common plane within the tile, just below $x=0$. Each orientation has 146 eligible disjoint tiles, giving 14,600 matched 160³ samples. Every comparison below uses the same support. Separate blocks were recomputed on this subset for a fair control.

**Fixed means.** Let $P$ return the eight means over bulk nodes. Solve the constrained flux problem

$$
\begin{bmatrix}L&P^\mathsf T\\P&0\end{bmatrix}
\begin{bmatrix}u\\\lambda\end{bmatrix}
=\begin{bmatrix}-q_{\partial}\\\bar u_{32}\end{bmatrix}.
$$

The sources $-P^\mathsf T\lambda$ then adapt to the means. This case gave 20.99% relative error, worse than 18.70% for the constant predictor. The result is consistent with an incompatibility between the imposed concentration averages and the inferred fluxes. These data cannot uniquely identify which approximation is responsible.

**Fixed net current.** Infer each coarse cell's integrated divergence $S_b$ from its six signed profile totals. Apply $S_b/r^3$ to each bulk node of that cell. Solve the joint graph with only the tile-wide bulk mean fixed. Internal face currents are solved on the connected graph. Individual coarse-face profiles inside a tile can redistribute. Their pointwise values are not all constrained simultaneously. The mean over all eight equally sized cells is exact. Per-cell concentration means may move. The maximum observed displacement was 558.14 mol m$^{-3}$ or about 0.885% of $c_*$. The largest balance residual was $5.25\times10^{-17}$ and the largest tile inventory discrepancy was $2.23\times10^{-16}$ in normalized units. The reconstructed absolute occupancies spanned 0.4207 to 0.6048. Occupancy bounds are checked on all reconstructed states, not on the signed difference.

| Matched 160³ plane method | All interior points | Grain-crossing faces |
|---|---:|---:|
| Constant 32³ field | 18.70% | 46.29% |
| Independently reconstructed blocks, learned faces | 13.72% | 36.06% |
| Joint tile, fixed means | 20.99% | 34.32% |
| Joint tile, fixed current, uniform profile | 12.76% | 26.28% |
| Joint tile, fixed current, linear profile | 12.32% | 25.70% |
| Joint tile, fixed current, learned profile | 11.84% | 24.01% |

The mean paired gain over linear face profiles was 0.48 percentage points, with a descriptive 95% parent bootstrap interval of 0.39 to 0.58 points and 12 positive parent differences. At grain crossings the corresponding gain was 1.69 points with 11 wins. The 128³ current-constrained result was 11.71%. Offsetting the 160³ tiles by one coarse cell in y and z gave 11.85% versus 18.55% for the constant baseline on the shifted support. That sensitivity test changes the sample and is not an independent replication. [Full paired results](../results/paired_patch.csv) and [physical checks](../results/constraints.csv) retain both resolutions.

Only the transport inside a tile has explicit shared sheet nodes. External tile faces still rely on an approximation. A tile solution can satisfy its equations without reproducing true transient mass transfer, surface reactions or inter-tile potential continuity. The finite resistance values come from the project model. No experimental value for the interface resistance was recovered. Joint tests were added after diagnosing the separate-block seam, so they are exploratory even with parent holdout.

## 4. What can be attributed

- **Representation.** Orthogonal variance partitioning and exact grid intersections identify the within-cell loss for a constant representation. Replacing the constant vector with a zero-mean correction changes only this term on the same full support.
- **Numerics.** The archived mesh and time-step differences and absolute allowance are kept separately. A different grid pair changes the overlap support. This is a sensitivity analysis, not a proof of continuum accuracy.
- **Closure.** The difference between fixed means and fixed net current is measured for identical geometries and supplied boundary estimates. It does not isolate error in the diffusion tensor, forcing history, surface exchange or grain-boundary coefficients.
- **Learning.** Uniform, linear and learned current profiles on identical tiles isolate the incremental predictive gain for the chosen basis. The larger difference versus the constant predictor includes the physics reconstruction. The archived series alone cannot establish experimental validity or a ranking of real materials.

## 5. Specification for a future 24K-B run

1. Use new parents outside the D01-D110 screening pool. Preserve all screening, exclusions and failed attempts. Preassign natural and count-preserving cohorts, parent IDs, forcing traces, mesh escalation and coverage rules. Hold both texture assignments together. Do not train on new fine outcomes.
2. On a seen pilot, compare 32³ direct transport, the existing reduced operator, 64³ direct physics, linear face reconstruction and a frozen learned face reconstruction. Freeze corrections and hashes before any corresponding fine labels are read. Register signed $\mathbf H$ at 900 s as primary, with separate near-slot qualification. Retain B and O, 800 and 850 s and absolute states as diagnostics. A representation bound at 64³ is not a 64³ physics forecast.
3. For **D48F, D51F and D56R**, the missing minimum for full-volume reanalysis is a complete M/Rb by B/O quartet of ordered bulk states at 128³ and 160³, and matching lower half-step states. Reuse the historical geometry and clocks. Compact cut arrays and summary tables cannot restore these interiors. Keep the D51F 192³ extension separate. Do not assume that a file absent from the known run directories is lost elsewhere.
4. For a **physical conservation test**, retain common face IDs, outward signs, internal and external face currents, sheet concentrations and tangential links, bath values, exact drive increments and the immediately preceding bulk concentration. Verify per-cell $V\Delta c/\Delta t+\sum Q=0$, zero sheet accumulation, opposite face cancellation, finite-contact jumps, slot insulation in B, the open-wall exchange law in O, total inventory and concentration bounds. Test across tiles, on irregular partial cells and at the slot. Repeat with overlapping tiles and an unpartitioned small witness. Do not deploy a tile method until these tests pass.
5. Keep the historical admission gates and the conservative bound. Record $R,e,a$, point errors, component biases, cosine, P90, hotspot overlap and coverage by network, both global and near. Require both orientations for a parent-level pass. Retain nonpositive room as a numerical failure. Use a finer pair or half-step only according to a frozen rule. Return all failures, including any with no reported score.
6. Use the [storage plan](Storage_and_reproduction.md). No time-integration driver or new GPU trajectory was run in B0. The implementation is a tested reconstruction and reduction library. Supplying archived solver face states and validating a globally coupled transient operator remain full-campaign work.
