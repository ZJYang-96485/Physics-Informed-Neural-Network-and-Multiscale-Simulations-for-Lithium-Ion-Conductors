# What the signed field measures

**Question.** Can the model locate the change in lithium flow caused by admitting electrolyte to an existing internal wall after two different extractions? Both access conditions contain the same slot. An intact particle is outside this comparison. The fields are simulated, with prescribed total extraction. No interaction between the Mac cell data and the particle model was fitted.

## Material, geometry and trajectory

The side length is $L=4\ \mu\mathrm m$. A center is inside the uncut cross section if $|y|^{2.4}+|z|^{2.4}<1.94^{2.4}$ in micrometres. Remove $|x|<1.5$, $y>-0.25$, $-0.125\le z<0.125$. Assign each remaining center to the nearest of nine seed points after multiplying the x coordinate by 0.45. Seed generators use offsets 24,160,000 for centers and 24,170,000 for R. F takes the coordinate axis of smallest absolute seed coordinate. This is a controlled reorientation, with no assumption that counts are conserved. Geometry files preserve centers, labels, rotations, slot mask and units. Natural parents are the units of generalization. Changing wall, texture, forcing or time within a parent does not create an independent microstructure.

Write $u=c/c_*$, $c_*=63{,}104\ \mathrm{mol\,m^{-3}}$, $D_0=4\times 10^{-15}\ \mathrm{m^2\,s^{-1}}$. For a cardinal slow axis $a$,

$$D=D_0(I-7aa^T/8),\qquad J=-D\nabla c,\qquad \partial_t c=-\nabla\cdot J.$$

The slow-axis mobility is one eighth of the other two. The scales for time, density and integrated current are $L^2/D_0=4000$ s, $10^6c_*D_0/L=63.104$ µmol m⁻² s⁻¹ and $Q_*=c_*D_0L$ mol s⁻¹. J is an outward lithium molar flux at the surface, with interior vectors reported on the positive Cartesian axes. These are inherited model assumptions.

The initial occupancy is 0.7949617296261753. The D17R reference loss $q(t)$ defines Rb. With $a_0=q(800)=0.2512555477668181$ and $x=q/a_0$, set $q_M=q+0.8a_0x^2(1-x)^2$ before 800 s and $q_M=q$ thereafter. The step ending at 800 s differs. Every subsequent increment agrees exactly in the archived schedule. At 900 s, $q=0.2830484609181938$. On mesh $n$, the removed moles are $c_*qN_s(L/n)^3$, using the actual count of solid centers $N_s$. The 100, 144, 800, 850 and 900 s outputs use actual step endpoints. The native integration step is 5 s or 2.5 s, shortened to event knots. See [drive](../results/Drive.csv) and [independent forcing check](../results/forcing.csv).

## Which currents balance

Let $h=1/n$, $d_i=D_{kk}/D_0$ for a face normal to axis $k$. A single oriented edge carries $Q_{ij}=Q_*g_{ij}(u_i-u_j)$. Through a same-grain face $g=h d_i$. A grain boundary has a zero-capacity sheet node with two distinct contacts, each with resistance

$$g_{is}^{-1}=(2hd_i)^{-1}+\beta/(2h^2),\qquad \beta=0.06.$$

Every pair of the $m$ sheets meeting along a grid edge has $g=2\tau/m$ with $\tau=0.003$. Unequal normal rates across the sheet feed lateral flow. Equating the two would erase that mechanism. A surface uses $g^{-1}=(2hd_i)^{-1}+1/(\eta h^2)$ with $\eta=1$ on the exterior and open slot. For a blocked slot $g=0$. The shared bath potential enforces the total loss. This is an effective exchange law. No experimentally measured wall resistance is inferred.

$$\frac{(Lh)^3(c_i^{k+1}-c_i^k)}{\Delta t}+\sum_j Q_{ij}^{k+1}=0,\qquad
\sum_j Q_{sj}^{k+1}=0,\qquad
\sum_{i\in\partial\Omega}Q_{i,b}^{k+1}=c_*|\Omega|\Delta q/\Delta t.$$

The exterior sum ranges over faces. Density uses area once. At a bulk center, add the two outward signed face rates weighted by Cartesian normal sign and divide by twice the face area. The local ledger retains the 895 and 900 s bulk states, new sheet potentials, bath, imposed loss, time, geometry hash and integrated rates. The node ID is the position in C-order solid indices, then sheets by axis and positive lower-side solid index. Edge groups follow `src/grid.py` in order of through, each contact, lateral and outer faces. Coordinates and $n$ determine all areas and volumes. The check recomputes both contact half drops and opposite traces from potentials. It uses a separate bath-inclusive sparse direct solve at 8³. The 8³, 12³ and 16³ manufactured slot is one voxel wide for testing, so these are operator controls only.

The native checks require occupancy within $[-10^{-7},1+10^{-7}]$, relative mass and balance below 0.001 and local defects below $10^{-6}$. Occupancy drift must be below $10^{-6}$. No clipping is applied. Per-step measurements appear in the trace tables under `fields`. The SI replay scales local rate errors by the largest magnitude rate in each ledger. At zero loss, the exactly uniform state is verified in bath-relative variables. The stock zero-drive solve is retained separately because dividing roundoff by its small floor can fail the relative test.

## Registered prediction and mesh uncertainty

Subtract aligned signed vectors in float64 before any norm. $D_w=J(M,w)-J(Rb,w)$ and $H=D_O-D_B$. The second target is absolute $J(M,O)$. The historical fields use float32 snapshots after a float64 solve. A fixed-exterior concentration gap is $L_e=\bar c_\mathrm{bulk}-\bar c_\mathrm{exterior}$ using the original surface trace convention. $T_w=L_e(F,w)-L_e(R,w)$, $A_s=L_e(s,O)-L_e(s,B)$. The signed interaction $T_O-T_B$ and contraction $|T_B|-|T_O|$ answer different questions. The cross comparison is $L_e(F,B)-L_e(R,O)$. Its envelope sums absolute mesh and time movements over contributing arms. Differences inside that envelope have unresolved sign.

A reference component must be resolved on the inherited 0.063104 µmol m⁻² s⁻¹ scale. Relative concentration, vector, resolved component and high-decile motion must each be below 10%. Both decile overlaps must reach 0.5. A failure, vector or component motion of at least 9.5%, or overlap below 0.52 triggers the upper comparison. The reference for 800, 850 and 900 s is chosen together across all eight trajectories. Retain both sensitivities. The 128³ comparison uses 96³ at both step sizes. The 160³ comparison uses 128³ at both. Reference admission alone does not qualify a predictor.

Intersect 32³, lower and upper active masks, adding 64³ for the common comparison. Form compatible masks first on 128³, then integrate the other grid exactly with a tensor product of one-dimensional interval overlap matrices. This preserves the 2.5 ratio at 64→160. Use 32³ bins with volume weights $v_i$. Distance to the slot box is evaluated at each bin center with near defined by at most 0.25 µm. The discarded inventory column gives capacity at $c_*$, distinct from material loss at the specified occupancy.

$$\|x\|_v=\sqrt{\frac{\sum_i v_i\,x_i\cdot x_i}{\sum_i v_i}},\quad
R=\|H_h\|_v,\quad e=\|P-H_h\|_v,\quad
a=\|H_h-H_l\|_v+\|H_{l,1/2}-H_l\|_v+0.0063104.$$

Require admitted references, $R>a$ and strictly $e<0.10R-1.10a$. If this right side is nonpositive the precision is insufficient even for an exact forecast. Report $(e+a)/(R-a)$ separately from $e/R$. The historical table column `allow` denotes $a$, whereas `room` here denotes the allowable error. The retrospective best scaling uses the true target, giving $\sqrt{1-\cos^2(P,H_h)}$. It diagnoses direction and location loss and is excluded from predictive methods.

## Reconstruction and identifiability

The reduced forecast is a 16-vector Krylov operator at 32³ with its original fractional event-step rule. Direct baselines solve full 32³ and 64³ graphs. Spatial slopes use centered differences with one-sided fallback or zero where a direction has no neighbor. A same-grain control excludes cross-grain differences. Child offsets are centered on the joint overlap so that the forecast mean remains unchanged. The exact weighted squared error splits into error of the cell means plus within-cell residual variance. Mesh and time movements are sensitivity terms. Without measured interior fields, constitutive and experimental discrepancy remain unidentifiable.

For paired through-faces of area $A$, let $j=10^6Q/A$, $s$ be the neighboring tangential slope averaged across both sides, $t$ the child offset in coarse widths, and $\kappa=(0.5/d_i+0.5/d_j+\beta n I_\mathrm{cross})^{-1}$. On the 64³ donor grid set

$$r=\theta_0 t\cdot s+(\theta_1j-\theta_2\,0.064\,\Delta c)(\kappa-\bar\kappa),\quad
j_f=j+r_f-\bar r,\quad Q_f=10^{-6}j_f A_f.$$

The bars denote area means and $\Delta c$ is high-side minus low-side concentration in mol m⁻³. Flat uses zero coefficients and linear uses $(1,0,0)$. Frozen B0 coefficients are $(0.8223311,0.2087761,0.1477612)$ from D45–56 at a different scale. See [full precision](../predictions/transfer_control.json). D48 was in training. Where all eight children are homogeneous and all outer subfaces retain their original type, mobility contrast vanishes. The local transfer there tests slope shrinkage. A second test uses actual D48F fine currents on complete through-faces with mobility variation. No coefficient was estimated from the new runs.

For each compatible block, estimate the prior child state from 895 s coarse same-grain gradients with zero mean correction. Evolve all eight children by backward Euler using the three alternative splits of the same native face rates. This is conditional on a reconstructed prior. Compare the resulting local storage to an assumed uniform allocation. Keep coarse sheet links and both contact totals distinct. Compare inferred half-face potentials across seams, the implied sheet potential to the parent sheet and each surface rate to its exchange law. Rejection at any of these checks disqualifies a conservative fine-field claim. No child storage or flow is supplied on unmatched faces. Independent local solves lack an equilibrated fine sheet network.

Rank the magnitude of $J(M,O)$ only on matched equal-volume native 128³ voxels sharing a face with another solid grain. The broad cohort requires active 32³ and 64³ parents. The local subset requires a complete compatible parent. At $k=\lceil fN\rceil$ split boundary ties fractionally so both memberships sum to $k$. Overlap is $\sum p_i q_i/k$. Amplitude at true hotspots divides predicted by reference magnitude sums weighted by reference membership. Use 5%, 10% and 20%. A hotspot location gain does not repair a failed current law.

## Evidence and limits

The [verification record](Verification.md) links the archived review commits. These are numerical verification tests in a model family with fixed parameters. The two prospective parents give feasibility evidence only. No isotropic rescaling, registration, instantaneous prediction or particle polarization can establish cell charging performance.
