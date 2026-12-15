# Equations, evidence and limits of the particle model

## What the two experiments measure

In a solid of bounding length $L$, use position $\mathbf x^*=\mathbf x/L$, time $t^*=tD_0/L^2$ and a linear, constant-susceptibility filling variable $c^*=(c-c_i)/\Delta c$. Dropping stars on dimensionless fields gives

$$
\partial_t c+\nabla\cdot\mathbf J=0,\qquad
\mathbf J=-\mathbf D_g\nabla c,\qquad
\mathbf D_g=R_g\,\mathrm{diag}(1,1,1/r)\,R_g^\top .
$$

$R_g$ maps crystal axes into specimen axes. For a channel control the principal values are $(1/r,1,1/r)$. The flux scale is $D_0\Delta c/L$. Here $D_0$ is a chosen fast bulk reference. A real chemical diffusivity may depend on state, temperature and thermodynamic factors. See [Crank, The Mathematics of Diffusion, ch. 4](https://people.bath.ac.uk/ensdasr/PAPERS/Crank-The-Mathematics-of-Diffusion.pdf#page=64) and [Van der Ven et al. on nondilute transport](https://doi.org/10.1103/PhysRevB.64.184307).

With a unit cap drop along $x$, set $c=1$ on the inlet and $c=0$ on the outlet, with other exterior faces insulating. $G^*=(Q_\mathrm{in}+Q_\mathrm{out})/2$ integrates the positive through-flow at the two caps over a unit bounding area. Shape, cap area and contact topology enter the response. It is not a single-crystal coefficient. The projected area $A_x/L^2$ counts x-normal grain-contact faces once and multiplies by $h^2$.

For uptake start at zero and exchange with a uniform bath at one. The outward current density is $\mathrm{Bi}(c_s-1)$ on exterior-connected faces, with no flux into sealed cavities. The stored amount is $I=h^3\sum_i c_i$, the active capacity $V_a=h^3 N_a$, the filling fraction $\bar c=I/V_a$ and $\sigma_c^2=N_a^{-1}\sum_i(c_i-\bar c)^2$. Use linear interpolation for $t^*_{80}$, the first time $\bar c=0.8$, and for $\sigma_c$ at 80%. Peak spread is the maximum sampled standard deviation over the uptake pulse through 92% filling. The field at 80% is linearly interpolated and then its standard deviation is computed. These two operations need not commute. The uptake values multiply by $L^3\Delta c$ to recover an amount in physical units once $\Delta c$ is specified. Surface exchange has no term in the cap experiment.

## Interfaces and numerical correction

Normal resistivity $R_n$ in s m⁻¹, surface exchange coefficient $k_s$ in m s⁻¹, and assumed sheet coefficient $P$ in m³ s⁻¹ give

$$
\beta=R_nD_0/L,\quad \mathrm{Bi}=k_s L/D_0,\quad \tau=P/(D_0L).
$$

For integrated outward cell current $q_{if}$, common face trace $z_f$ and wall value $w_{if}$ on side $i$, the half-contact law is

$$
w_{if}=z_f+\frac{\beta_f q_{if}}{2h^2},\quad
\sum_i q_{if}=\sum_j T_{fj}(z_f-z_j),\quad
T_{fj}=\frac{2\tau}{m}.
$$

The sum at a contact is the net current entering the joined sheet. The sum over $j$ runs across adjoining sheet facets at an edge of incidence $m$. Two opposed outward currents of equal magnitude and opposite sign give the full jump $\beta q/h^2$. An area factor belongs in the denominator. Ordinary faces have $\beta_f=0$. The thin-sheet motivation follows [Fisher (1951)](https://doi.org/10.1063/1.1699825). Joining sheets at edges, half-resistances and the voxel stencil are project choices.

Let $B$ have rows $-e_x,+e_x,-e_y,+e_y,-e_z,+e_z$ and $C=|B|$. With six local face values, define

$$
H=h(BD_gB^\top+C\,\mathrm{diag}(s)\,C^\top),\quad
q=H(c\mathbf1-w)=\left[H^{-1}+\mathrm{diag}\left(\frac{\beta_f}{2h^2}\right)\right]^{-1}(c\mathbf1-z).
$$

The original even-face penalty uses $s_i=D_{ii}$. For mixed derivatives larger than $10^{-11}$ the revised rule uses $s_i=\lambda_{\max}(D_g)$ on all three pairs. Aligned cells keep the original rule. The diagonal term penalizes pairwise deviations from linearity. For any affine field, $C^\top(c\mathbf1-w)=0$, so the change has zero flux contribution on affine data. For a general discrete field the difference at fixed walls is $hC\,\mathrm{diag}(s-\mathrm{diag}(D_g))\,C^\top(c\mathbf1-w)$. This changes high-curvature numerical response. The material tensor, jump, sheet current and caps are unchanged. Symmetric positive definiteness follows because odd and even face subspaces span all six directions and both quadratic forms are positive on their subspace. There is no general maximum principle. See the broader [mimetic and hybrid finite-volume framework](https://arxiv.org/abs/0812.2097). The spectral choice and tests here are specific to this implementation.

The cell equation is $\sum_f q_{if}+h^3(c_i^{n+1}-c_i^n)/\Delta t=0$ for backward Euler. The second term vanishes in steady state. Cell-center flux is $B^\top q/(2h^2)$. A measured sign or magnitude is never enforced by clipping. [Stencil derivation in code](../scripts/build_stencil.py) · [Current and storage](../scripts/loading.py) · [Independent reconstruction and locations](../scripts/orientw.py).

## Verification problem

Use a unit brick with an interface at local $x=1/2$. For the inclined test the laboratory rotation is the SciPy extrinsic z, y, x sequence $(31°,24°,-12°)$, applied to the brick, load, tensors and data. In local coordinates $D_j=U_j\,\mathrm{diag}(1,0.7,0.125)U_j^\top$ with rotations $(23°,37°,12°)$ and $(-15°,24°,43°)$ in the same convention. Write $b=(0,0.10,-0.06)$ and $m=0.5+b^\top(\mathbf x-0.5\mathbf1)$. With $q_n=0.085$, $\beta=0.14$ and $\tau=0.02$,

$$
c_j=m+(\tfrac12-j)\beta q_n+(x-\tfrac12)\frac{-q_n-(D_j b)_x}{D_{j,xx}},\quad j=0,1 .
$$

Impose exact exterior values and exact perimeter sheet values. The expected jump is 0.0119 and the tangential sheet current is $-\tau b$. This is an affine patch test on a fitted plane. It tests a fully rotated experiment with oblique material axes. It cannot establish convergence for a curved interface cutting through cells. The separate tetrahedral assembly uses six linear tetrahedra per cube, independent left and right nodes and a lumped exchange term on a triangular sheet. Its rows conserve net nodal current. The aligned independent finite-volume check shares voxel topology and assembles cell and sheet conductances separately. [Code](../scripts/patchtest.py) · [Errors](../data/Manufactured.csv).

## What the experiments can establish

The [Site 5 archive](https://doi.org/10.5281/zenodo.18037709) contains one section sampled at 50 nm. The original 449 × 599 map has 1,705 retained grains, of which 1,605 are interior. Bunge intrinsic ZXZ rotations are checked against archived c axes. The median of grain median angular deviations is 0.670°. This is a pattern-quality statistic. Registration error to a three-dimensional time series is unknown because no paired series was found. The reserved grain IDs are disjoint from historical assignments. Spatial positions of those grains are not registered to the simulated masks. Repeated draws do not increase the physical specimen count.

The [operando tomography deposit](https://doi.org/10.5522/04/25102538) indexes 13 stacks with 325 nm spatial resolution. The [optical particle dataset](https://doi.org/10.17863/CAM.89944) contains figure data for a voltage-driven single-crystal experiment. [Agglomerate reflectivity](https://doi.org/10.1038/s41565-023-01466-4) is a depth-dependent proxy. The [facet study](https://doi.org/10.1038/s41467-025-65068-5) reports about 1.50 versus 0.06 mA cm⁻² for two NMC811 facets. Mapping exchange current to a concentration Robin coefficient requires the local equilibrium derivative, unit conversion and area convention. [Operando muon measurements](https://doi.org/10.1021/acs.chemmater.2c03834) and [grain and crack comparisons](https://doi.org/10.1002/aenm.202506427) likewise leave the same-contact normal resistance unidentified. No physical particle was fitted. Reserve entire registered particles and a separate batch before fitting any future data. Reproduce the measured load, convolve the simulated field with the instrument response and compare both integrated uptake and spatial profiles. [Dataset decisions](../data/Evidence_Joins.csv) · [Metadata files](../data/Microscopy_Records.csv) · [Access failures](../data/Retrievals.csv).

