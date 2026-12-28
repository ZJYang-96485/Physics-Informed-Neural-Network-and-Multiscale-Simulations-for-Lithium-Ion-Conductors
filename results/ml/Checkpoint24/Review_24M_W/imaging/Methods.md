# D116R | How a camera constrains redistribution

This is a retrospective challenge on one simulated, slotted particle. The 24L-W archive already showed D116R losing the nominal open-minus-blocked sign at opposing 25 nm offsets. The new work repeats the projection independently from its stored inputs, perturbs the measured denominator, and solves weaker wall exchange on the **same** particle. All clocks, images, histories, offsets and grid sizes are repeated calculations on one exposed network.

## Transport and exchange

The direct calculation reuses the hash-verified 24J geometry routine and 24L-W original D116R grain and slot labels. The 4 µm domain contains nine grains with diffusion tensor $D_0(I-7aa^\mathsf{T}/8)$, $D_0=4\times10^{-15}$ m² s⁻¹, storage scale $c_*=63104$ mol m⁻³ and $t_D=4000$ s. The initial fraction is 0.7949617296261753. These are simulation priors. The historical orientations give diagonal tensors, allowing normal two-point differences. Off-diagonal tensors would require a different discretization. The historical raster can change the physical outline and slot area when the grid changes. The sensitivity accounts for observed numerical movement but does not certify continuum convergence.

Let $h=1/n$, $d_i=D_{kk,i}/D_0$ in the face-normal direction, $\beta=0.06$, $U$ the vector of occupancies and $\lambda$ the common bath occupancy. The dimensionless rate $q_{ij}=g_{ij}(U_i-U_j)$ is positive outward from $i$. Multiply by $D_0 L c_*=1.009664\times 10^{-15}$ mol s⁻¹ for one link. Within one grain $g_{ij}=h d_i$. For a grain-face contact to its zero-storage sheet $s$,

$$g_{is}^{-1}=(2 h d_i)^{-1}+\beta/(2 h^2),\qquad U_{i,f}=U_i-q_{is}/(2 h d_i).$$

Each sheet edge links all incident sheet pairs with conductance $2(0.003)/m$ for $m$ incident faces. The two normal currents can differ because the sheet also carries lateral current. At an exposed boundary, $g^{-1}=(2hd_i)^{-1}+(\eta h^2)^{-1}$. The exterior has $\eta=1$. The slot has $\eta=1$ for O, $0.25$ for Q and $g=0$ for B. Q has the full open slot area. It changes the Robin conductance on that area. A quarter rate is not assumed.

The linear system is solved in double precision with diagonal preconditioning. Let $A=K+M+\operatorname{diag}(b)$, where $K$ is the symmetric graph Laplacian for internal contacts, $b_i$ the sum of wet conductances incident on $i$, and $M$ diagonal with $m=h^3t_D/\Delta t$ in bulk and zero on sheets. Centering at the old bulk mean $\mu$ avoids subtracting large constants. For prescribed extraction fraction increment $\Delta q$ and $N$ actual bulk voxels,

$$p=A^{-1}M(U^n-\mu),\quad z=A^{-1}b,\quad \lambda-\mu=\frac{b^\mathsf{T}p-Nm\Delta q}{\sum_i b_i-b^\mathsf{T}z},\quad U^{n+1}=\mu+p+(\lambda-\mu)z.$$

Thus the inventory command scales with actual solid volume at each resolution. Histories advance independently with the exact D17R-derived Rb and M increments retained in 24L-W, including the shortened intervals around 144 s. Each removes 0.2512555477668181 of full capacity by 800 s and 0.2830484609181938 by 900 s. Every positive time step reevaluates normal, sheet and film currents from the solved states. Absolute divergence plus storage is divided by the maximum link-current magnitude. Integrated balance is divided by the target rate, and inventory error is in occupancy units. The replay tests the predeclared limits on every trajectory. The equilibrium fixture is not a source of imaging data.

## Projection and bias

In the $y,z$ plane, let $T=\int_{\text{solid}}dx$ in µm and $A_c=\int_{\text{solid}}c\,dx$ in µm mol m⁻³. The 24L-W archive retains these two arrays for each clock, wall and history. They were calculated from float32 native occupancy and then accumulated in float64. They are sufficient to repeat the camera operation. They cannot recover a full 3D concentration field. An absolute error $\epsilon$ in the estimated path is introduced after blur and alignment.

$$C_{h,w}(d,\epsilon)=\frac{P_d(G*A_{c,h,w})}{P_d(G*T)+\epsilon}.$$

$G$ is a unit-sum discrete Gaussian of 100 nm full width at half maximum, zero outside the image. The separable kernel rounds its half-width to the nearest integer to $4\sigma$. The shift $P_d$ uses linear interpolation along $+z$. Rb is fixed. Only M moves, by $d_w$ within each wall state. The reference mask remains at the original location. Require $T\ge2$ µm before convolution, with

$$\rho^2=\max(-0.25-y,0)^2+\max(|z|-0.125,0)^2.$$

Near pixels have $\rho\le0.25$ µm and far pixels $\rho\ge0.75$ µm. Let $L$ be the unweighted pixel mean in the near region minus the corresponding far mean. For $w$ equal to O or Q,

$$S_w=L[C_{M,w}(d_w,\epsilon_{M,w})-C_{Rb,w}(0,\epsilon_{Rb,w})],\quad\Delta S=S_w-S_B.$$

Dimensions of $S_w$ and $\Delta S$ are mol m⁻³. Each profile is recalculated using its own physical support under refinement. Both images of a paired history use the same mask at a given grid size. The numerical allowance is

$$a_w=|S_{160,5}-S_{128,5}|+|S_{128,2.5}-S_{128,5}|,\quad
m=\operatorname{sign}(\Delta S_{0,0})\Delta S-a_w-a_B.$$

Subscripts on $S$ are grid size and time step in seconds. The sign reference is aligned and unbiased. Minimize $m$ over the chosen finite set of offsets, using either the same shift in both wall experiments or independent shifts on the Cartesian grid. Report $m>0$ as retained sign only for tested points. Grid and time movement are descriptive numerical allowances. They supply neither a confidence interval nor a detector-noise distribution. A coarse sensitivity uses 64³/5 s, 32³/5 s and 64³/2.5 s. Missing 32³ edge paths invalidate the corresponding coarse margin, even if the 64³ point estimate exists.

In the shared additive calibration model all four $\epsilon$ take the same value, either sign of the selected magnitude. In the differential model, both Rb images stay exact and the two M images take both signs independently. Each magnitude is a separate discrete scenario. A common multiplicative bias $T_\mathrm{est}=(1+f)T$ instead scales every contrast and allowance uniformly by $1/(1+f)$ for $f>-1$, preserving the sign with fixed masks. No test here accounts for mask drift, detector nonlinearity, correlated reconstruction errors or a changing point-spread function.

## Why direction is unidentified

Even a noiseless projection eliminates depth. Let $\phi$ be smooth and compactly supported inside a grain. Then $\delta c=\partial_x\phi$ integrates to zero along every x ray, leaving the same projected concentration. Moreover, adding a compactly supported circulation $\delta\mathbf J=\nabla\times(\psi\mathbf e_x)$ preserves $\nabla\cdot\mathbf J$ and all exterior normal fluxes, while it may reverse a transverse component. This is a kinematic counterexample. It supplies no constitutively admissible alternative under a fixed, known tensor and exact initial data. A projected concentration test therefore constrains redistribution. Independent material laws and additional spatial evidence are required to establish local vector directions.
