# From a grain network to a voltage transient

The intervention changes the assignment of diffusion axes and the accessibility of one internal slot. The same particle volume, starting occupancy, transport coefficients and applied history are used for every member of a four-arm block. This is a test of an imposed numerical law. Neither electrode indexing nor material-specific interfacial rate constants were measured for these particles.

## Geometry and registered inputs

[Protocol](../protocol.json) · [Generator](shape.py) · [Parameter definitions](fv.py) · [Kinetics](solver.py) · [History driver](experiment.py) · [Origin hashes](sources.json)

Coordinates are scaled by $L=4$ µm. The solid occupies $|x|\le 0.5$, $|y|^{2.4}+|z|^{2.4}<0.485^{2.4}$, with the slot $|x|<0.375,\ y>-0.0625,\ |z|<0.03125$ removed. Mesh edges include the slot endpoints. Shift tags 0 and 1 mean zero and half a nominal cell. The superellipse uses clipped cross-sectional areas, face centroids and 32-point angular quadrature on split arcs. The external area is 74.8432 µm². The slot adds 14.9781 µm² of accessible area when wetted. Active volume is 48.6652 µm³ in both cases.

Nine jittered sites use seed $24160000+p$ for parent $p$. The nearest site to each cut-cell centroid is found in coordinates scaled by $(0.45,1,1)$. **F** assigns each grain's slow axis along the coordinate of its site closest to zero in absolute value. **R** draws one Cartesian axis per grain at seed $24170000+p$. Actual assignments and center fingerprints appear in [exposure.json](exposure.json) and can be regenerated with `sites`. **B** blocks slot reaction, **O** wets the slot. These settings are discrete model inputs. F and R do not measure a continuous crystallographic orientation distribution.

## Balance and transport

Let $X$ be fractional solid occupancy, $C=63104$ mol m⁻³ and $\mathcal F=96485.33212$ C mol⁻¹. The diffusion tensor has eigenvalues $D_0,D_0,D_0/8$ with $D_0=4\times10^{-15}$ m² s⁻¹. Positive molar flux is outward on a surface and in the indicated positive coordinate direction on an internal face.

$$
\mathbf J=-C\mathbf D\nabla X,\qquad
C\partial_t X=-\nabla\cdot\mathbf J,\qquad j_n=\mathcal F\,\mathbf J\cdot\mathbf n.
$$

For a cell with volume $v_i$, the backward Euler update satisfies $Cv_i(X_i^{k+1}-X_i^k)/\Delta t+\sum_f A_f J_{if}^{k+1}=0$. The conductances below use dimensionless geometry and normalized diffusivity. Same-grain links use $w=A/(r_i+r_j)$ with $r_i$ the distance to the face divided by relative normal diffusivity. A boundary adds a massless sheet. Each side connects with $A/(r_i+0.03)$. Edge incidence weights are $h_i=0.006\,\ell_i/b_i$ with incident edge length $\ell_i$ and host tangential width $b_i$. Elimination produces $h_i h_j/\sum_k h_k$ between incident sheets. A full host width is used for clipped sheets. Sheet storage is zero. The two side currents can differ because lateral flow redistributes lithium. These coefficients are fixed modeling assumptions.

Current scale $K=\mathcal F C D_0/L$. For a dimensionless link $w$, $j=K w (X_i-X_j)/A$. The signed value is a component at its physical face. For a reacting exterior face, extrapolate from the owner $X_f=X_i-r_i j_f/K$. Define $U=4\,{\rm V}+s(X_0-X_f)$ with $X_0=0.7949617296261753$, $s=1$ V per fraction. The solid voltage $V_s$ is the common unknown enforcing the current constraint.

$$
g(X)=2\sqrt{X(1-X)},\qquad
j_f=2 i_0 g(X_f)\sinh\left[\frac{\mathcal F (V_s-U(X_f))}{2 R T}\right],\qquad
\sum_{f\in\text{wet}} A_f j_f= I(t)\,V_p/V_a.
$$

Here the areas in the current sum have SI units, $i_0=1$ A m⁻², $T=298.15$ K, $R=8.31446261815324$ J mol⁻¹ K⁻¹, particle volume $V_p$ and $V_a=\pi(0.009\,{\rm m})^2(74\times10^{-6}\,{\rm m})\,0.77\,0.92$. Blocked faces have $j_f=0$. Under interruption the area integral vanishes while both signs of local current can persist. This is internal redistribution through a common bath, conditional on the assumed uniform bath potential.

## History and solution

A supplies 1.00, 0.25 and 0.50 mA for 90, 90 and 60 s. B interchanges the first two currents. Both remove 0.1425 C and have identical final 60 s forcing. With $q=\int I\,dt/(\mathcal F C V_a)$, mean occupancy is $X_0-q=0.793207237128465$ at interruption. Solve in deviations from the moving mean to limit cancellation. The first zero recomputes the algebraic boundary without changing stored bulk lithium. The other rest samples follow actual evolution.

The coupled solver updates the inverse hyperbolic sine boundary tangent and the current constraint together. It uses diagonally scaled sparse conjugate gradients, relative tolerance $2\times10^{-12}$ and a relative boundary defect below $2\times10^{-8}$. Tightening uses $3\times10^{-14}$ and $2\times10^{-10}$ respectively. A failed step can bisect up to four levels. The audit retains rejections and counts. The [independent implementation](independent.py) uses an incidence matrix, the forward boundary law and rank-one bath elimination. It shares the geometry, constants and forcing. Agreement tests algebra and integration on the same mesh. It does not validate the grain geometry.

The [area sphere](sphere.py) uses $r=3V_p/A_{\rm wet}$ and $D_0$. The positive roots of $\tan \alpha=\alpha$ give $\tau_i=r^2/(D_0\alpha_i^2)$. Its lag sums 256 filtered rates with weights $2\tau_i/3$ and applies the unused steady coefficient $r^2/(15D_0)-\sum_i 2\tau_i/3$ instantaneously. For the legacy Robin comparator the slot or exterior transfer weight is $\eta A/(1+\eta r_i)$, with access $\eta=0$ or 1. Voltage is observed afterward with the mean surface occupancy and area-weighted exchange factor. This boundary differs from the coupled reaction solve. Tangent runs in the historical archive retain their own exchange setting.

The unused tail of the sphere resets at the first zero. At 0.5 mA the tail alone accounts for a 1.539 µV blocked or 1.069 µV wetted change in the linear equilibrium term. This approximates unresolved fast modes. Interpret the direct particle interruption using the fixed bulk-state check. The stored solver field `law` repeats the link arithmetic and serves as bookkeeping. More informative checks are the independently reconstructed boundary law, cell and sheet residuals, inventory, jump and surface current balance.

## How to read the arrays and tables

- [FB](FB.npz), [RB](RB.npz), [FO](FO.npz) and [RO](RO.npz) contain double-precision sparse D48 samples at 32³, placement 0, history A. Use `numpy.load(path, allow_pickle=False)`. Prefixes `load`, `zero` and `two` mark 240 s loaded, the same bulk state at zero current, and +2 s. Positions below are in µm. Concentrations are mol m⁻³. Current densities are A m⁻². Molar flux is mol m⁻² s⁻¹. Grain and axis indices start at zero, with x, y, z indexed 0, 1, 2.
- `*_outer` columns are x, y, z, area in m², grain, slow axis, slot flag, surface concentration, signed outward current density and signed outward molar flux. It retains the entire planar +x end and slot faces whose global exterior row index is divisible by seven. Integrating only these samples will omit the rest of the surface.
- `*_bulk` gives x, y, z, grain, slow axis, volume in m³, concentration. The sample keeps cell indices congruent to 2 modulo 4 along all three axes. `*_same` gives face x, y, z, axis, grain, area in m², signed current density and signed molar flux for positive-axis same-grain links from those owners. Components occupy different positions.
- `*_sheet` gives x, y, z, source grain, sheet ID, area in m², owner and sheet concentrations, current density and molar flux **toward the sheet**. Both sides of every 43rd sheet are retained. The bulk, same-grain and sheet samples at the first zero would duplicate the load snapshots and are omitted.
- [Cases](cases.json.gz) contain all nine events, full-surface integrals, surface lag, voltage and solver audit for every kept run. Area-weighted surface concentration equals $C(X_0-q)-\mathrm{lag}$. The first-zero net current uses the full mesh. [Checks](checks.json.gz) contain historical comparisons, independent runs, snapshot controls and job counts. [Audit](audit.csv.gz) gives one row per case.
- [Effects](effects.csv.gz) retain each placement and step separately. Voltage columns give changes from 4 V in µV or differences in µV. Lag uses mol m⁻³. `jump` means load minus first zero. `decay2` and `decay10` subtract +120 s from +2 and +10 s respectively. `decay30` means +2 minus +30 s. `interaction` is $(FO-RO)-(FB-RB)$. The A−B mean uses equal arm weights.
- [Screen](screen.csv.gz) reports the two 64³ estimates, the mesh, temporal, placement and algebraic components, their sum, and a conservative sum using separate endpoints. A sign of zero means unresolved. The [reduction](reduce.py) compares the largest 64³ to 48³ nominal change across shifts, the largest 48³ half-step change, and the largest placement change over the three settings. The minimum algebraic allowance per reading is 0.001 µV or 0.0001 mol m⁻³, enlarged by a larger replay or tight-solve discrepancy. All components are summed with absolute contrast weights. Signs require agreement and both magnitudes strictly above the allowance. These finite differences do not bound the continuum error rigorously.
