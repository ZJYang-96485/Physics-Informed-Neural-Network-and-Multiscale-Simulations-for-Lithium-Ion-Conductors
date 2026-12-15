# Physics-informed learning of lithium transport

## 1. From grain orientation to directional transport

How much does the placement of slow grains matter if the orientation distribution stays fixed? In one synthetic polycrystal, permuting the same tensors changed transport by a factor of 8.05 along x. We used finite elements to calculate this effect and a Gaussian process (GP) to correct the bias of a lower-order calculation on unseen microstructures. The target is a dimensionless steady-state transport factor.

### Crystal frame and specimen frame

We modeled each grain g as a homogeneous anisotropic solid. The columns of the orthogonal matrix R are the principal crystal directions in specimen coordinates. Let the largest principal diffusivity be the reference and let r be the ratio of the largest to the smallest. We normalized position by the box length L, and concentration by the imposed difference between the two terminals.

$$
\mathbf{K}_g=\frac{\mathbf{D}_g}{D_{\mathrm{ref}}}=\mathbf{R}_g\,\mathrm{diag}(\lambda_1,\lambda_2,\lambda_3)\,\mathbf{R}_g^{\mathsf{T}},\quad r=D_{\max}/D_{\min}.
$$

The normalized principal values were (1, 1, 1/r) for a layered grain, (1/r, 1/r, 1) for a channel grain and (1, 1/√r, 1/r) for an orthorhombic grain. The benchmark spans r = 8 to 800. Directional tracer measurements in lithium cobalt oxide motivate this distinction [1]. The ratios are simulation inputs.

For layered transport with slow unit axis **u**, the axial projection in the imposed direction **e** follows directly from the tensor rotation.

$$
\mathbf{K}_g=\mathbf{I}-(1-r^{-1})\mathbf{u}_g\mathbf{u}_g^{\mathsf{T}},\qquad k_g=\mathbf{e}^{\mathsf{T}}\mathbf{K}_g\mathbf{e}=1-(1-r^{-1})(\mathbf{e}\cdot\mathbf{u}_g)^2.
$$

### Conservation in the grains

The dimensionless concentration c and flux **j** satisfy Fick’s law and steady mass conservation. With s the normalized coordinate along the drive, the high terminal is at s = 1. The remaining external surfaces and internal pore walls admit no normal flux.

$$
\mathbf{j}_g=-\mathbf{K}_g\nabla c_g,\qquad \nabla\cdot\mathbf{j}_g=0,\qquad c(0)=0,\quad c(1)=1.
$$

In Fig. 1, 27 grains occupy a 9 × 9 × 9 grid. Reassigning entire orientation frames only among equal-volume grains preserves the volume-weighted texture. The mean axial projection stays at 0.503, yet the mean in the central slice falls to 0.030 in the interrupted case. The full tensor, including off-diagonal terms, enters the solver. The projected color alone cannot recover the flux.

## 2. Transport across and along grain boundaries

At a grain boundary, the bulk concentration may jump and lithium may move along the boundary. We treat these mechanisms separately. The dimensionless parameter β controls resistance to normal transfer. The dimensionless parameter τ controls diffusion within a sheet of zero geometric thickness. This is a mixed-dimensional interface model [2]. The coefficients below follow the project solver.

### Perfect contact and a resistive interface

Write the two one-sided concentrations on a shared face Γ as c⁻ and c⁺. For perfect contact, the solver merges the corresponding nodal values, and the opposing outward fluxes balance. When β is positive and τ vanishes, the signed flux from the minus side to the plus side obeys

$$
j_{-\to +}=\frac{c^- -c^+}{\beta},\qquad \mathcal{E}_{\Gamma}^{\mathrm{jump}}=\frac{1}{2\beta}\int_\Gamma(c^- -c^+)^2\,\mathrm{d}A .
$$

### Coupled boundary sheet

When both parameters are positive, the sheet has its own concentration b. With **n** the face normal, the projector removes the normal derivative. A positive exchange flux leaves its grain and enters the sheet.

$$
\nabla_\Gamma=(\mathbf{I}-\mathbf{n}\mathbf{n}^{\mathsf{T}})\nabla,\qquad \mathbf{j}_\Gamma=-\tau\nabla_\Gamma b,\qquad j_{\pm\to\Gamma}=\frac{2}{\beta}(c^\pm-b).
$$

The divergence of the sheet flux balances the two incoming exchange fluxes. Shared sheet nodes enforce continuity at junctions. Where a sheet meets a driven end, the same terminal concentration applies. Combining the grain and sheet contributions gives the quadratic functional minimized by the finite-element solution.

$$
\mathcal{E}_{\rm bulk}=\frac{1}{2}\sum_g\int_{\Omega_g}(\nabla c_g)^{\mathsf{T}}\mathbf{K}_g\nabla c_g\,\mathrm{d}V .
$$

$$
\mathcal{E}_{\Gamma}=\frac{1}{2}\int_\Gamma\left[\frac{2}{\beta}\left((c^--b)^2+(c^+-b)^2\right)+\tau|\nabla_\Gamma b|^2\right]\mathrm{d}A .
$$

At zero sheet conductance, minimizing over b gives b = (c⁻ + c⁺)/2. Substitution recovers Eq. (4), explaining the factor of two. The code eliminates the sheet in that limit. At β = 0 it uses continuity directly.

**Physical interpretation.** For the interrupted example in Fig. 4, resistance alone reduces the transport factor from 0.0534 to 0.0482. Adding sheet conduction at the same β raises it to 0.1915. A parallel path can bypass part of the constriction. These coefficients have no experimental calibration.

## 3. Finite elements and the reference response

We kept the voxel geometry fixed while increasing the interpolation order. A tensor product of one-dimensional Lagrange functions represents the concentration inside a hexahedron [3]. For equally spaced local coordinates ξ and node indices from zero to p, the basis is

$$
l_i(\xi)=\prod_{j\ne i}\frac{\xi-j/p}{i/p-j/p},\qquad N_{ijk}=l_i(\xi)l_j(\eta)l_k(\zeta),\qquad c_h=\sum_a N_a c_a .
$$

Each element has (p + 1)³ nodes. We integrated with p + 2 Gauss points per coordinate. The grain contribution and the surface mass matrix are

$$
A^e_{ab}=\int_{\Omega_e}\nabla N_a^{\mathsf{T}}\mathbf{K}_g\nabla N_b\,\mathrm{d}V,\qquad M^\Gamma_{ab}=\int_\Gamma N_a N_b\,\mathrm{d}A .
$$

A resistive face adds diagonal blocks M/β and off-diagonal blocks −M/β between grain traces. With a sheet, each grain couples to b using twice those blocks. The sheet stiffness integrates τ times the dot product of the two surface basis gradients. Assembly gives a symmetric matrix A. Subscripts f and d denote free and prescribed degrees of freedom.

$$
\mathbf{A}_{ff}\mathbf{c}_f=-\mathbf{A}_{fd}\mathbf{c}_d,\qquad \mathbf{r}=\mathbf{A}\mathbf{c},\quad Q_{\rm in}=\sum_{i\in d_1}r_i,\quad Q_{\rm out}=-\sum_{i\in d_0}r_i .
$$

### Flux, energy and acceptance

Terminal reactions include any conducting sheet at the terminals. The mean throughput Q is normalized by the entire box cross-section, including void area. In the dimensionless unit cube, the length, cross-section and imposed concentration difference are one.

$$
Q=\frac{Q_{\rm in}+Q_{\rm out}}{2},\qquad F=\frac{D_{\rm eff}}{D_{\rm ref}}=\frac{Q L_*}{A_*\Delta c}=Q,\qquad \mathbf{c}^{\mathsf{T}}\mathbf{A}\mathbf{c}\simeq Q .
$$

We used Q1 as the coarse solution C. The first comparison used Q2 and Q3. We divided their absolute difference by the Q3 value and required at most 2% change. Failed cases were checked again by comparing Q3 with Q2 on twice as many elements per axis. Both last solves needed a maximum free residual below 10⁻⁹ and relative terminal and energy imbalances below 10⁻⁸. The final response had to be positive and below the bound in Eq. (13), allowing 10⁻⁸ tolerance.

**Example.** The interrupted case in Fig. 2 gives 0.059994, 0.054410 and 0.053403. The last relative change is 1.89%. The Q3 maps in Fig. 3 evaluate c in the central plane and compute flux from Eq. (3) at voxel centers. Arrow length is fixed to expose changes in direction. The check addresses discretization on a fixed raster. It leaves the placement of real grain surfaces uncertain.

## 4. Building a physical estimate before fitting

We constructed a positive reference estimate P from grain tensors, available cross-section and interface connectivity. This estimate is an empirical model component. The upper bound U follows separately from the trial field with a uniform gradient.

### Directional averages and the upper bound

Let φ be the solid volume fraction and let the weights w sum to one over the solid. The directional Voigt value V uses the direct projection. The inverse-tensor estimate R and midpoint H are

$$
V=\phi\sum_g w_g k_g,\qquad R=\frac{\phi}{\sum_g w_g\,\mathbf{e}^{\mathsf{T}}\mathbf{K}_g^{-1}\mathbf{e}},\qquad H=\frac{V+R}{2}.
$$

Let S be the summed area of internal faces normal to the drive and T the area of faces parallel to it, measured in the normalized cube. A linear trial field has no jumps. Only the parallel faces conduct tangentially under this gradient. Minimization therefore gives

$$
U=V+\tau T,\qquad 0<F\leq U .
$$

The sheet term explains why 20 of the 574 held-out reference values exceed unity. For each cross-section j, let a be the solid area fraction and q the section mean of the axial projection, assigning zero to voids. The harmonic means penalize narrow or poorly conducting slices.

$$
A_h=\left\langle\frac{1}{\max(a_j,10^{-9})}\right\rangle_j^{-1},\qquad Q_h=\left\langle\frac{1}{\max(q_j,10^{-9})}\right\rangle_j^{-1}.
$$

### Constriction and accessible interfaces

We adjusted the two estimates for the number of interfaces encountered along the drive. Let f be the fraction of unique boundary vertices belonging to a connected sheet network that touches both terminals.

$$
G=\frac{H A_h/\phi}{1+\beta S H/\phi^2},\qquad W=\frac{Q_h}{1+\beta S Q_h/\phi^2}.
$$

$$
P=\mathrm{clip}\left(\min\{\sqrt{G W},V\}+0.40\,\tau T f,\ 10^{-11},\ U\right).
$$

The factor 0.40 is a fixed heuristic. Geometric access alone cannot determine sheet mobility. For the interrupted example, G = 0.26134, W = 0.10731 and τ = 0, giving P = 0.16747. The qualified transport factor is 0.05340. The coarse solve resolves spatial interactions missed by these averages.


## 5. Learning the correction to coarse FEM

The model uses two physical inputs at prediction time. P summarizes the microstructure, and the coarse calculation C resolves the same boundary-value problem at lower order. Motivated by multi-fidelity regression [4, 5], we first learned a global scaling and then fitted a GP to the remaining spatial variation. We used base-ten logarithms for transport ratios.

### Global scaling

Let F denote the qualified numerical response. We fitted the intercept a and slope adjustment b on 1,080 development cases. The ridge penalty shrinks the total slope toward one. It does not penalize the intercept.

$$
l_i=\log_{10}(C_i/P_i),\qquad u_i=\log_{10}(F_i/P_i)-l_i .
$$

$$
(a,b)=\arg\min_{a,b}\left\{\sum_i (u_i-a-b l_i)^2+0.30 b^2\right\},\qquad \rho=\mathrm{clip}(1+b,0.15,2.4).
$$

$$
B_i=\mathrm{clip}\left(P_i 10^{a+\rho l_i},10^{-10},U_i\right),\qquad z_i=\log_{10}(F_i/B_i).
$$

Fitting yielded a = −0.0396104 and ρ = 1.2766927. B is the scaled physical mean. In code, the coarse value is floored at 10⁻¹¹ and the exponent is limited to [−8, 6] before forming B. These numerical guards are separate from the physical bound U.

### Microstructure and loading variables

The 19 descriptors include cross-sectional minima and variability, terminal area, solid fraction, grain aspect ratio, volume dispersion, boundary area and accessibility, compatibility, orientation alignment and connected fast regions. The six loading and tensor variables are log₁₀ r, β, τ, two indicators for channel and orthorhombic symmetry, and the drive index (x = 0, y = 1).

We marked a voxel as fast if its grain projection exceeded the solid-volume median by more than 10⁻¹⁰. For the binary mask m with grid mean p, the normalized pair correlation at lag h was

$$
S_2(h)=\frac{\langle (m_i-p)(m_{i+h}-p)\rangle}{\max[p(1-p),10^{-10}]} .
$$

The axial lags were one and two voxels. We also counted uninterrupted fast segments of three and five voxels and the largest face-connected fast cluster as a fraction of the box. These features retain information about arrangement at fixed texture. The supplementary data list the complete feature order.

## 6. Gaussian process and prediction intervals

Each training fold supplied its own feature medians and population standard deviations. We used a scale of one for deviations at or below 10⁻⁹. For standardized spatial variables **g** and loading variables **t**, the two blocks contribute their mean squared distances. The exact Matérn 3/2 covariance [6] uses a length scale of 2.5.

$$
d_{ij}=\frac{1}{2.5}\sqrt{\frac{\|\mathbf{g}_i-\mathbf{g}_j\|^2}{19}+\frac{\|\mathbf{t}_i-\mathbf{t}_j\|^2}{6}},\qquad K_{ij}=s^2(1+\sqrt{3}d_{ij})e^{-\sqrt{3}d_{ij}} .
$$

We set s to the larger of 0.025 and 1.35 times the standard deviation of z. It was 0.05440 dex. Let Δ be the absolute change between the final two FEM responses, floored at 10⁻¹². The training diagonal is

$$
\eta_i=\max\left(0.009,\frac{\Delta_i}{F_i\ln 10}\right),\qquad \mathbf{M}=\mathbf{K}+\mathrm{diag}(\eta_i^2+10^{-10}).
$$

**A consequence of the numerical gate.** The 2% limit implies 0.02/ln 10 = 0.00869 dex. The floor therefore set every training noise scale to 0.009 dex. The archived fit confirms this. Refinement did not differentiate training weights in this benchmark.

### Prediction and simultaneous coverage

Let **k** contain covariances with the new case. We used a Cholesky solve and the training mean of z. The added variance floor is distinct from the training diagonal. The predictive mean is in log units. We exponentiate it and apply the physical bound to obtain a point prediction. Both endpoints of the interval use the same transformation.

$$
\mu_*=\log_{10}B_*+\bar{z}+\mathbf{k}^{\mathsf{T}}\mathbf{M}^{-1}(\mathbf{z}-\bar{z}\mathbf{1}),\quad \sigma_*^2=\max(0,s^2-\mathbf{k}^{\mathsf{T}}\mathbf{M}^{-1}\mathbf{k})+0.012^2 .
$$

$$
h_*(v)=\min\left(U_*,10^{\mathrm{clip}(v,-11,8)}\right),\quad \widehat{F}_*=h_*(\mu_*),\quad I_*=[h_*(\mu_*-q\sigma_*),h_*(\mu_*+q\sigma_*)].
$$

For calibration geometry j we took the largest standardized absolute error across its accepted cases. With 12 geometries, the nominal 90% finite-sample rank is 12. This gave q = 7.59097.

$$
s_j^{\rm cal}=\max_{i\in j}\frac{|\log_{10}F_i-\mu_i|}{\sigma_i},\qquad q=s^{\rm cal}_{(\lceil 0.90(12+1)\rceil)} .
$$

Every accepted case was covered in 29 of 32 test geometries. This grouped diagnostic [7] measures agreement with a numerical reference. A change in the distribution of geometries can change coverage.

## 7. What the correction changed

We held entire geometries together. Of 1,872 responses from 104 geometries, 1,867 passed the numerical checks. We used 60 geometries for development, 12 for calibration and 32 for testing. Three calibration and two test cases failed. We excluded the separate prospective acquisition cases. Four-fold grouped validation compared ten GP recipes. We kept the first assisted recipe within 0.0015 dex of the best assisted score.

### Worked example from the interrupted arrangement

For the x drive, perfect contact and r = 100 in geometry 331100, the finite-element sequence in Fig. 2 gives C = 0.059994 and F = 0.053403. The descriptors give P = 0.167466. Substituting the fitted intercept and slope in Eq. (19) yields

$$
B=0.167466\,10^{-0.0396104}\left(\frac{0.059994}{0.167466}\right)^{1.2766927}=0.041223 .
$$

The GP raised the estimate to 0.048632. Its log standard deviation was 0.013455 dex, giving the calibrated interval [0.038440, 0.061526]. The reference lies inside the interval. The global scaling alone overcorrected this case.

### Equal weight per geometry

The test set contained 574 responses and 526 distinct physical inputs. For geometry j with n accepted cases, we measured the mean absolute log error. The final score weights the N geometries equally.

$$
E_j=\frac{1}{n_j}\sum_{i\in j}\left|\log_{10}\frac{\widehat{F}_i}{F_i}\right|,\qquad \mathrm{MAE}=\frac{1}{N}\sum_{j=1}^N E_j .
$$

Mean error fell from 0.0567 dex for coarse FEM to 0.0284 after scaling and 0.0183 after the GP correction. The GP improved upon B in 25 of 32 geometries. The paired decrease was 0.0101 dex (95% bootstrap interval 0.0049 to 0.0160, 10,000 resamples of 32 geometries). This additional comparison describes the frozen test set.

### When does a better estimate change a design choice?

We compared the connected and interrupted arrangements at fixed drive and interface. A contrast counted as resolved when its magnitude exceeded the sum of the two final refinement changes.

$$
\Delta F=F_{\rm connected}-F_{\rm interrupted},\qquad |\Delta F|>\Delta_{\rm connected}+\Delta_{\rm interrupted}.
$$

Of 192 pairs, 48 had identical inputs and 52 were near ties. Coarse FEM and the assisted GP ranked the same 91 of 92 resolved pairs correctly. These pairs come from 23 geometries. The result supports more accurate transport estimates but gives no evidence of better ranking here.

## 8. From measured EBSD to simulated flux

The four EBSD figures trace one observed section of a layered NMC811 cathode. We used the 599 × 449 pixel electron backscatter diffraction (EBSD) scan of Site 5, BV-BIL-2, Specimen 1 [8, 9]. The overview shows the rightmost 449 columns at a pitch of 50 nm. W01 starts at (25.2, 6.0) µm and spans 72 × 72 native pixels. W03 and W05 are additional windows from this specimen. None entered the 3D GP fit or test.

### Orientation and registered grains

We read intrinsic ZXZ Euler angles in radians. For rotation R from crystal to specimen coordinates, the crystal direction of the sample normal is the third row of R. The orientation key folds that direction into the trigonal axial sector. We linked four-connected indexed neighbors at disorientations up to 5°. With the six proper rotations S of the trigonal symmetry group, we evaluated

$$
\omega_{ij}=\cos^{-1}\left(\mathrm{clip}\left[\frac{\max_{S}\,\mathrm{tr}(\mathbf{R}_i^{\mathsf{T}}\mathbf{R}_j S)-1}{2},-1,1\right]\right).
$$

Within each connected label, the principal eigenvector of the mean axial dyad gives a sign-invariant slow axis **u**. We kept every label and omitted unindexed pixels from the conducting domain. This masking choice can introduce insulating gaps.

### In-plane diffusivity and imposed concentration difference

We set the basal-to-normal ratio to five. Equation (2) gives **K** = **I** − 0.8 **uu**ᵀ. Partitioning the tensor into in-plane (p) and normal (z) blocks, we eliminated the normal gradient by requiring zero local out-of-plane flux.

$$
\partial_z c=-K_{zz}^{-1}\mathbf{K}_{zp}\nabla_p c,\qquad \mathbf{K}^{(2\mathrm{D})}=\mathbf{K}_{pp}-\mathbf{K}_{pz}K_{zz}^{-1}\mathbf{K}_{zp}.
$$

The third map shows the xx component of this reduced tensor. In the fourth, a Q1 solve uses β = 0.015, τ = 0 and an insulated top and bottom. Here c falls from 1 on the left to 0 on the right, reversing the 3D sign convention. The plotted magnitude is invariant to reversing this linear drive.

$$
\frac{|\mathbf{J}|L}{D_{ab}\Delta c}=\left\|\mathbf{K}^{(2\mathrm{D})}\nabla_p c\right\|.
$$

Subdividing each pixel into 3 × 3 cells yielded a 216 × 216 mesh. W01 gave F = 0.41723 versus 0.41901 at 144 × 144. W03 had a higher mean local projection (0.925 versus 0.726), yet F fell to 0.05970. At the narrowest column, just one native pixel belonged to an x-spanning component in W03, versus 51 in W01. This contrast depends on the mask. Only the orientations were measured.

## 9. Evidence, implementation and sources

### Scope of the comparison

The assisted model requires a coarse FEM solve for each prediction. The input-only comparator instead uses P, six additional grain-network descriptors and a Matérn 5/2 kernel. Its test MAE was 0.1011 dex. Figure 7 charges the assisted model for 574 coarse test solves in each matched budget. The budgets exclude GP training time. Figure 8 compares separate groups of eight geometries, with 5,000 paired geometry resamples per group.

The combined test changes void patterns, anisotropy and interface parameters together. Its error cannot identify which factor mattered most. The reference is a fixed-raster simulation. Predicting a particular cathode would require measured geometry, directional diffusivities and interface coefficients under matched temperature and lithium content. No cell-level performance or experimental accuracy follows from this benchmark.

### Implementation and verification

Checkpoint 23H supplies the tensor solver, descriptors and kernel. The 23I continuum, surrogate and evaluation routines set the numerical gates, fitted correction and scoring. The 23D EBSD, geometry and continuum routines define Eqs. (29) to (31). The sources below provide context for these project choices.

We replayed the two Q3 fields in Fig. 3, checked terminal flux against stored values and independently reconstructed the fitted GP with matrix operations. All 574 predictions and both interval endpoints agreed within 2 × 10⁻¹⁴ in absolute transport factor. The accompanying data include file hashes and verification results.

### References

[1] D. Uxa et al. Lithium-ion diffusion in near-stoichiometric polycrystalline and monocrystalline LiCoO₂. *Chemistry of Materials* 35, 3307-3315 (2023). [10.1021/acs.chemmater.3c00359](https://doi.org/10.1021/acs.chemmater.3c00359)

[2] V. Martin, J. Jaffré and J. E. Roberts. Modeling fractures and barriers as interfaces for flow in porous media. *SIAM Journal on Scientific Computing* 26 (2005). [10.1137/S1064827503429363](https://doi.org/10.1137/S1064827503429363)

[3] DefElement. Lagrange elements on hexahedra. [Element definition and basis functions](https://defelement.org/elements/lagrange.html)

[4] M. C. Kennedy and A. O’Hagan. Predicting the output from a complex computer code when fast approximations are available. *Biometrika* 87, 1-13 (2000). [10.1093/biomet/87.1.1](https://doi.org/10.1093/biomet/87.1.1)

[5] C. Chen et al. Learning properties of ordered and disordered materials from multi-fidelity data. *Nature Computational Science* 1, 46-53 (2021). [10.1038/s43588-020-00002-x](https://doi.org/10.1038/s43588-020-00002-x)

[6] C. E. Rasmussen and C. K. I. Williams. *Gaussian Processes for Machine Learning*. MIT Press (2006), chapters 2 and 4. [Book and chapters](https://gaussianprocess.org/gpml/chapters/)

[7] R. Dunn, L. Wasserman and A. Ramdas. Distribution-free prediction sets for two-layer hierarchical models. *JASA* 118, 2491-2502 (2023). [10.1080/01621459.2022.2060112](https://doi.org/10.1080/01621459.2022.2060112)

[8] J. Gott et al. [Battery Imaging Library](https://www.batteryimaginglibrary.com), EBSD NMC811 electrode, raw data. Zenodo (2025). [10.5281/zenodo.18037709](https://doi.org/10.5281/zenodo.18037709). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cropped, segmented and modeled here.

[9] R. Docherty et al. Battery Imaging Library. Multi-length scale and multi-modal synchrotron and laboratory battery imaging data for all. *Digital Discovery* (2026). [10.1039/D6DD00321D](https://doi.org/10.1039/D6DD00321D)
