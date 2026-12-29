# Where does obliqueness enter D48?

This supplementary numerical study asks whether the original exterior face law alone could materially change the surface recovery on the exposed Pulse25 drive. Its output is a sensitivity on one simulated solid. It has no held waveform labels, new material fit, specimen assignment, or local-field qualification.

## 1. Distinguish three effects

The shape generator keeps the slow axis of each grain along a coordinate direction. In units of the fast diffusivity its tensor is $K=I-(7/8)aa^\mathsf{T}$, with $a$ equal to one of the coordinate unit vectors. A boundary face of the voxelized grain network can look oblique in a rendering while every elementary face is Cartesian. For all such normals $n$, including the grain interfaces, end caps and internal slot, $(I-nn^\mathsf{T})Kn=0$. That makes the omitted *tensor* contribution to normal flux exactly zero there. A generic rotated slow axis would give a different result.

The archived manufactured control used the rotated axis $(0.3,0.4,\sqrt{0.75})$, $n=(\cos 0.62,\sin 0.62,0)$ and gradient $0.4n+0.9(-\sin 0.62,\cos 0.62,0)$. The exact dimensionless outward density is −0.2637444061. Keeping only the normal derivative gives −0.3205058265. The control tests a possible failure of the generic approximation. This difference cannot be assigned directly to the actual D48 geometry.

Two effects remain in D48.

- The curved y–z exterior has normals oblique to the axes. For a slow y or z axis its tangential part of $Kn$ can be nonzero. The maximum magnitude is 0.4375 in units of the fast diffusivity.
- The centroid of a cut cell need not lie on the normal through its face centroid. A two-point difference can mix tangential concentration variation into the normal derivative even if $K$ is diagonal. This geometric effect can occur on clipped Cartesian links as well. The diagnostics count same-grain links with nonorthogonal centroid separation and cell-to-sheet incidences with tangential offsets exceeding $10^{-11}$ in length units of the 4 µm domain size. They are separate from the tensor test.

This experiment changes **only the curved exterior closure**. The two-point bulk links, sheet transfer and lateral conductance, slot, end caps, solid volume and grain identities remain fixed. The experiment cannot rule out bias from a stair-stepped interface or skewed interior link.

## 2. Exact local identity for an affine field

All derivations here use the original dimensionless coordinates $x/L$, time $t/t_D$ and concentration $c/c_\mathrm{max}$. The physical scales are $L=4$ µm, $t_D=4000$ s and $c_\mathrm{max}=63104$ mol/m³. The physical current density equals the outward dimensionless molar flux density times $F c_\mathrm{max}D_\mathrm{fast}/L$.

For one extruded arc of area $A$, set $\rho n=A^{-1}\int n_\mathrm{local}\,dA$ with $|n|=1$. The area centroid is $x_f$. Set $r=x_f-x_i$ from the owning cut-cell centroid, $h=r\cdot n$ and $d=n^\mathsf{T}Kn$. The original quadrature supplies both the integrated area vector and $x_f$. For a constant tensor and affine concentration with gradient $g$, the area-averaged outward density is $q=-\rho n^\mathsf{T}Kg$. Consequently the exact area-averaged solid trace is

$$
u_f=u_i-\frac{h}{\rho d}q + (S+T)^\mathsf{T}g,\qquad
S=r-hn,\qquad T=h\left(n-\frac{Kn}{d}\right).
$$

Both $S$ and $T$ are tangential. The first accounts for the centroid displacement and the second for anisotropic transport. With the unchanged exchange law $q=\eta(u_f-u_b)$ and one common bath $u_b$, the face rate is

$$
Aq=\frac{\eta A}{1+\eta h/(\rho d)}
       [u_i-u_b+(S+T)^\mathsf{T}g].
$$

The arc has $\eta=1$. In each selected face, $S$ and $T$ have zero x component. The code fits y and z derivatives to same-grain face-connected neighbors on the same x slice. It minimizes the sum of squared differences between concentration increments and fitted increments divided by squared neighbor distance. It uses the smallest connected neighborhood of one, two or three rings with a rank-two design and condition number at most 10. Unsupported faces retain $\rho$ with zero fitted gradient correction. Their area fractions are reported. No material crosses a grain interface as a result of stencil construction.

| Variant | Mean normal factor | Gradient correction |
|---|---|---|
| `original` | 1 | 0 |
| `arc_skew` | ρ | S |
| `arc_tensor` | ρ | S + T |

The change from `arc_skew` to `arc_tensor` isolates the added tangential tensor term including its feedback into the evolving state. The change from `original` to `arc_skew` combines centroid skew and the mean normal factor. These comparisons are model-form sensitivities under the fixed numerical law. The corrected face identity is exact on supported locally affine stencils. It does not establish global tensor consistency of the whole solver.

## 3. Conservation, stability and the comparison

The arc incidence operator deposits each signed rate at the owning cell and its negative at the shared bath. The gradient operator annihilates constant states. The new operator is generally nonsymmetric. The implementation solves the backward Euler equations using diagonally scaled BiCGSTAB with a GMRES fallback. Every accepted step rechecks signed incidence against the assembled operator, solid and sheet balances, grain-boundary and Robin jumps, bounds including the reconstructed surface, cumulative removal and the imposed current. Tolerances and near-zero scales are inherited unchanged from the project. There is no clipping. Meeting the occupancy gates on these traces does not prove monotonicity for arbitrary inputs.

As a separate manufactured check, the code applies four affine gradients, reconstructs the normal flow from the concentration difference and a per-face manufactured bath consistent with the exact outward density, then tests the fully corrected law and reports the area-weighted RMS density error. This manufactured bath differs by face only in that verification. Each transient uses one common bath. Full affine accuracy is required to within $5\times10^{-12}$ on supported stencils. All-face RMS includes unsupported faces. The flux test units are dimensionless.

All four arms use the same exposed Pulse25 drive on nominal grids 32³ and 48³ at placement zero. Each run has 450 2 s steps. Positive extraction uses $k=0.64$ through 120 s, zero through 240 s, $0.32$ through 480 s, then $0.48(720-t)/240$ at interval midpoints through 720 s and zero thereafter. Total removal is 0.0528 of the concentration scale. The reported recovery on either rest is the lag at stop +2 s minus the lag at stop +120 s, since mean concentration is fixed. Direct 48³ baseline recoveries must agree with the original supplied audit within $10^{-6}$ mol/m³. The optional full trace check applies the same bound at all 1,800 endpoints against `reference/compact/pulse.csv`. The prior 64³ interval uses the original interface law and both placements. It supplies a comparison scale only.
