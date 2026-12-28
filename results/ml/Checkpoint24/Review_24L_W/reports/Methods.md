# 24L-W | From a rate-controlled particle to an image

## Scope and evidence

The two senior-design goals are predicting effective lithium transport and identifying oriented microstructures worth testing. We first ask whether an **interaction** between wall access and extraction history can be predicted with the correct vector signs. Its concentration counterpart defines an independently testable imaging target. All particle outcomes here are simulated. DFT migration pathways, MD kinetic extrapolations and phase-field growth laws inherited from prior design work do not determine a unique diffusivity, interface resistance or boundary geometry for this test. No parameters are transplanted from another chemistry. No experimental cell is linked to a simulated particle.

## Governing equations

Let $L=4\,\mu\mathrm{m}$, $D_0=4\times10^{-15}\,\mathrm{m^2\,s^{-1}}$ and $c_*=63104\,\mathrm{mol\,m^{-3}}$. In grain $i$ the slow axis $\mathbf a_i$ is a Cartesian unit vector. Assume linear diffusion with

$$u=c/c_*,\qquad \mathbf D_i=D_0(\mathbf I-7\mathbf a_i\mathbf a_i^\mathrm T/8),\qquad
 \mathbf J=-c_*\mathbf D_i\nabla u,\qquad c_*\partial_t u=-\nabla\cdot\mathbf J.$$

The data order is $(x,y,z)$ in the centered physical frame. The cross section satisfies $|y|^{2.4}+|z|^{2.4}<1.94^{2.4}$ with positions in µm. The slot removes $|x|<1.5$, $y>-0.25$, $-0.125\le z<0.125$. A blocked slot remains void. Nine centers are sampled from a 16³ lattice with the original jitter and seed $24160000+b$ for parent $b$. Closest center after scaling $x$ by 0.45 defines the grain. R uses seed $24170000+b$ for random slow axes. F chooses the smallest absolute component of the center vector. Each texture pair shares its geometry. The prospective unit is a complete parent. Meshes, time steps, wall states and grain-level or voxel-level repeats give no additional independent parents.

Define $\hat t=D_0t/L^2=t/4000$, $\hat V_i=V_i/L^3$ and $Q_*=c_*D_0L=1.009664\times10^{-15}\,\mathrm{mol\,s^{-1}}$. The physical rate $Q_{ij}=Q_*q_{ij}$ is positive outward from $i$. Implicit storage and a symmetric conductance enforce

$$\hat V_i(u_i^{k+1}-u_i^k)/\Delta\hat t+\sum_jq_{ij}^{k+1}=0,
\qquad q_{ij}=g_{ij}(u_i-u_j),\qquad q_{ji}=-q_{ij}.$$

The faces use dimensionless areas $A$. A bulk half-cell resistance is $r_i=h_i/(2A d_i)$ where $h_i$ is the dimensionless width and $d_i=D_{kk}/D_0$ in the normal direction. Same-grain neighbors use $g=(r_i+r_j)^{-1}$. Across grains, each side independently couples to a zero-storage sheet $s$ with $g_{is}^{-1}=r_i+\beta/(2A)$ and $\beta=0.06$. Thus the solid trace $u_i-r_i q_{is}$ differs from $u_s$ by $\beta q_{is}/(2A)$. The sheet balance is

$$-q_{is}-q_{js}+\sum_\ell g_{s\ell}(u_s-u_\ell)=0.$$

For a common edge with $m$ incident square sheets, $g_{s\ell}=2\tau/m$, $\tau=0.003$. For non-square sheets eliminate the common potential of the half-links $k_s=2\tau\,l_{\mathrm{edge}}/w_s$ to give $g_{s\ell}=k_s k_\ell/\sum k$. The two normal sheet rates may differ because the sheet conducts laterally. A surface uses $g_{ib}^{-1}=r_i+1/(\eta A)$ to the **same** scalar bath everywhere, with zero conductance at $\eta=0$. Exterior $\eta=1$. Slot B, Q and O set $\eta=0,0.25,1$ respectively. Q is an exposed sensitivity. These are assumed effective parameters.

The control is cumulative normalized loss from the original D17R record, $q_{Rb}(t)$, with $u_0=0.7949617296261753$. For $t<800$ s define $x=q_{Rb}(t)/q_{Rb}(800)$ and $q_M=q_{Rb}+0.8q_{Rb}(800)x^2(1-x)^2$. Both use $q_{Rb}$ from 800 s onward. $q(800)=0.2512555477668181$ and $q(900)=0.2830484609181938$. The last incoming increments at 800 s differ. Subsequent increments and the inventory at each common late clock agree. The bath equation is $\sum_i q_{ib}=(\sum_i\hat V_i)\Delta q/\Delta\hat t$. Removed moles are $c_* L^3 q\sum_i\hat V_i$. A changed active volume changes that extensive amount even at equal nominal inventory fraction. The force is the same fractional schedule. There is no fitting to voltage.

## Interface test and numerical verification

For local interiors $I$ and shared unknowns $\Gamma$ including the bath, the synthetic coupled solve eliminates the interiors by sparse LU and solves

$$(A_{\Gamma\Gamma}-A_{\Gamma I}A_{II}^{-1}A_{I\Gamma})u_\Gamma=b_\Gamma-A_{\Gamma I}A_{II}^{-1}b_I.$$

Recover $u_I=A_{II}^{-1}(b_I-A_{I\Gamma}u_\Gamma)$. Independent comparisons include the eliminated one-dimensional resistor slab, an unpartitioned domain, a separate geometry assembler, and the inherited CUDA operator with prescribed removal. Nonuniform tensor-product partial volumes and staircase inclined interfaces test patch transitions. The 24³ endpoint for mixed refinement is a finite control. Matched cases require occupancy agreement below $10^{-9}$. A trajectory feeds back its own preceding state. A single step with the unpartitioned previous state or a crop pinned to archived surroundings is an oracle diagnostic. Displaced cuts and shared collars test artificial seams. Rate laws, traces and storage are recomputed in SI. Normalize local defects by peak absolute rate, using a zero-relative equilibrium for the no-drive control. Check inventory drift below $10^{-6}$, relative balance below $10^{-3}$, normalized local defects below $10^{-6}$ and $-10^{-7}\le u\le1+10^{-7}$. No clipping is applied.

On actual exposed particles the coupled diagnostic solves the union of all 2×2×2 child blocks with the 64³ labels expanded exactly to 128³. Full implicit coupling of neighboring blocks, sheet nodes and bath provides a reference for what a patch implementation could converge to. It carries the cost of a global fine solve. For each coarse through-face, half-contact, wall or outer face, sum four child rates once. For lateral sheet edges sum the two subdivided links with consistent orientation. The frozen-donor residual is $\max_f|\sum_{k\subset f} Q_k-Q_f^{64}|/\max_f |Q_f^{64}|$. Any residual at or above $10^{-6}$ disqualifies this as a fixed-donor reconstruction. Self-consistency at a new mesh does not guarantee exact old totals. Failure precludes training a new conservative residual here.

## Factorial control and registered decision

D112F, D111R, D48F/R and their remaining paired textures are development data. The two predictors use unchanged 64³ physics and the globally coupled diagnostic. References either rasterize the same planes at every mesh or exactly repeat 32³ solid, grain and slot labels. That second test preserves one voxelized geometry under refinement. It isolates discretization within a coarser particle description. A secondary direct 64³ solve uses those same 32³ labels after the D112F discrepancy was seen. This separates geometric mismatch from within-description numerical error. No conforming continuum limit is asserted. A later cross-state comparison uses exterior lag, $c_*(\bar u-\bar u_{\rm exterior\,trace})$, and the sum of both arms' mesh and time movements. Ordering requires a nonzero signed interval after admission.

The positive-axis Cartesian component at a cell averages its two oppositely oriented outward face densities after multiplying each by the outward normal sign. Flux units are µmol m⁻² s⁻¹, with scale $10^6 c_*D_0/L=63.104$. Arithmetic on saved float32 states and Cartesian vectors is promoted to float64 before differencing. The independent targets are $\mathbf J(M,O)$, $\mathbf D_w^{J}=\mathbf J(M,w)-\mathbf J(Rb,w)$ and $\mathbf H=\mathbf D_O^{J}-\mathbf D_B^{J}$. The analogous concentration interaction uses $c$ in mol m⁻³. Norms are taken **after** the signed differences.

Nominal time steps of 5 and 2.5 s shorten at the original knots 100, 144, 800, 850 and 900 s. For each wall, history and texture, compare 96/128 and 128/160 nominal mesh pairs and each lower grid against its own half step. Apply the historical overlap-weighted admission test. Vector, concentration, resolved component and hot-region motion errors must each be below 10%, both hot and cold overlaps at least 0.5. The component resolution scale is 0.063104 µmol m⁻² s⁻¹. A failure, vector/component error at least 9.5%, or overlap below 0.52 on the smaller pair for any arm or late event triggers the larger pair for **all** late events of that parent. Keep both fixed pairs as sensitivities. The chosen pair still needs admission at the event.

For the common score intersect 32, 64 and both reference solids using exact separable cell overlaps. Average signed vectors on that physical intersection in 32³ bins with weights $v_i$. The historical support omitting 64 is kept separate. The near region includes bin centers at Euclidean distance at most 0.25 µm from the rectangular slot. With $\|Y\|_v^2=\sum_i v_i|Y_i|^2/\sum_i v_i$,

$$R=\|H_h\|_v,\quad e=\|\widehat H-H_h\|_v,\quad m=\|H_h-H_l\|_v,\quad s=\|H_{l,\Delta t/2}-H_l\|_v,\quad a=m+s+0.0063104.$$

The conservative ratio is $(e+a)/(R-a)$ for $R>a$. Passing requires admission, $R>a$, and $e<0.1R-1.1a$ in **both** full and near regions. Nonpositive room is unresolved. A parent must pass both textures. The movement allowance is a numerical sensitivity screen without a statistical confidence interpretation.

## Native prediction and information loss

The baseline projects 64³ piecewise constants to 128³. Vector slopes use centered differences, one-sided fallback or zero without neighbors. The same-grain control excludes neighbors across contacts. Subtract the weighted mean subcell displacement before applying the slope to conserve the coarse mean. The 16-vector Krylov forecast is a separate registered baseline. A restricted child test reproduces the frozen 24K-B transfer using the signed low-grid ledger, coefficient vector (0.8223311, 0.2087761, 0.1477612) and the exact features in `src/children.py` and `protocol/transfer_control.json`. It tests homogeneous eligible child blocks separately. Physical qualification precedes any utility claim.

For cell averages $\bar y$ on the joint mask, mean squared vector error decomposes exactly into mean error squared plus the variance of the within-cell residual. Report native component RMSE and bias with weak signals included. Angular statistics require both magnitudes above 0.063104 µmol m⁻² s⁻¹. The qualified fraction is recorded. Rank $|\mathbf J(M,O)|$ on the same eligible 128³ voxels for each broad method and separately on grain-adjacent voxels. A top fraction $f$ takes $k=\lceil fN\rceil$ points, distributing remaining membership equally across exact threshold ties. Overlap is the dot product of membership weights divided by $k$. Amplitude recovery is summed predicted magnitude divided by summed reference magnitude at the true hot set. Conditional child counts differ. Physical model error against a real particle remains unidentifiable.

## Imaging and finite sensitivity

In the $(y,z)$ plane, integrate amount $A=\int_{\rm solid} c\,dx$ and path length $T=\int_{\rm solid}dx$ along $x$. The stored length is in µm and amount in µm mol m⁻³. Multiply both by $10^{-6}$ for SI. Apply a unit-sum Gaussian $G$ with FWHM 100 nm, zero exterior, then shift both along $+z$ using linear interpolation $P_d$. Use $C(d)=P_d(G*A)/P_d(G*T)$ only on valid support. The fixed unshifted mask requires $T\ge2$ µm. The distance is $\rho^2=\max(-0.25-y,0)^2+\max(|z|-0.125,0)^2$. Take $\rho\le0.25$ µm for near and $\rho\ge0.75$ µm for far. The intermediate band is excluded.

$$S_w(d)=(\langle\cdot\rangle_{\rm near}-\langle\cdot\rangle_{\rm far})[C(M,w,d)-C(Rb,w,0)],\quad \Delta S=S_O(d_O)-S_B(d_B).$$

At 800, 850 and 900 s use 160³ nominal versus 128³ nominal and 128³ half step. Each wall has $a_w=|S_h-S_l|+|S_{l,\Delta t/2}-S_l|$. For shared and independent offsets from 0, ±5, ±10 and ±25 nm, minimize $\operatorname{sign}(\Delta S_0)\Delta S-a_O-a_B$. A positive minimum divided by three is a provisional maximum standard error on the **combined** contrast. The reference frame stays fixed. The finite grid cannot establish continuous offset robustness, noise statistics, detector calibration or observability. Time persistence compares RMS at 900 and 800 s on each explicitly named support.

## Sources and boundaries

Pinned [24J methods](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/c475d18b57a6ecd913c6d7d23f7788cf44832a40/results/ml/Checkpoint24/Review_24J/reports/Methods.md), 24J measurements and scope matrix, [24K-B methods](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/0248be6964edc35834c558a448ed2147a7fb7f69/results/ml/Checkpoint24/Review_24K_B/reports/Methods.md), [24K-C scores](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/6c04edd48743729d8111360723185b03b25bfe5b/results/ml/Checkpoint24/Review_24K_C/Key_results.csv), original D17R schedule, sealed local 24K-B geometry, ledgers and solver sources. Exact review branches, paths and digests are in the input ledger. The Mac workstream is independent.

The 5.1532 Ah reference requires 3.60724 Ah from 10 to 80% SOC. At 10 A for 900 s the ideal maximum is 2.50 Ah, reaching about 58.51% SOC. The arithmetic lower bound of 14.429 A average ignores taper and losses. This is a feasibility calculation only. The separate 9 A laboratory cell and prescribed-rate particle cannot establish a faster charge. Voltage, current, thermal and capacity validation at matched usable inventory are still required.
