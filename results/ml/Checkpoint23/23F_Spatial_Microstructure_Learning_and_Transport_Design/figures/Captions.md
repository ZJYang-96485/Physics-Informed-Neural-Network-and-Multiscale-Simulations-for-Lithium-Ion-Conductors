# Checkpoint 23F figure captions

Figures use original plots of qualified numerical outputs. All ten layouts were exported as vector PDF, editable SVG with live text, and 600 dpi PNG. The two flux images are native-grid raster fields embedded in the vector compositions. Scales, outlines and labels remain vector. The display preview files are for inspection. [Export manifest](Export_Manifest.json) · [Contact sheets](Contact_Sheets.pdf)

## Flagship Figure 3. Reconnecting fast grains increases solid-state lithium transport

**Report caption.** (a) A connected high-\(K_{ss}\) corridor and an interrupted corridor on the same irregular grain geometry. White grain outlines and the \(0.2L\) scale locate the corresponding regions in both views. Coordinates \(s\) and \(t\) lie along and transverse to the drive. (b) The identical volume-fraction histograms of projected local diffusivity corroborate the weighted orientation match. The donor and reassigned axes are the same multiset within each exact-volume class. Both simulations use the same \(r=7.635\), \(\beta=0.060\), and domain and boundary conditions. (c) Simulated steady flux magnitude normalized by \(D_{\rm ref}\Delta c/L\), with shared color limits and top-end saturation noted by the colorbar. The finite-element fields yield \(F=0.380\) (connected) and 0.265 (interrupted). (d) Each grey line is the mean of two direction/context contrasts within one independent 2D geometry parent, and the red line connects cohort means. The mean paired gain is 0.112 (95% parent bootstrap 0.094–0.131) and all 30 directional contrasts exceed their mesh-change envelopes.

**Presentation caption.** Reconnecting fast grains increased simulated transport by 0.112 across 15 fresh irregular 2D geometries at identical weighted texture.

**Takeaway and limits.** Distribution summaries miss the spatial interruption that redirects flux through slow grains. The example pair was selected nearest the median of resolved held-out pairs with a verified topology contrast. Simulated dimensions and flux are nondimensional. Layered anisotropy, scalar boundary resistance and the imposed drive condition limit transfer to measured particles.

**Provenance.** [Selection and case IDs](../data/Flagship3_Source_Cases.json), [paired verification](../data/Independent_Matched_Geometry_Contrasts.csv), [parent summary](../data/Independent_Intervention_Summary.csv), and the two retained fields named by case ID in the bundle. [Plotting script](../scripts/figures.py)

## Design 1. Boundary resistance weakens the benefit of a connected path

**Report caption.** (a) Parent-mean difference in normalized transport between connected and interrupted architectures across matched changes of intrinsic eigenvalue ratio \(r\) and resistance \(\beta\). Each cell pairs six independently generated irregular parents. Values are dimensionless. At \(r=8\), the corresponding 95% bootstrap interval decreases from [0.147, 0.182] at \(\beta=0\) to [0.055, 0.069] at \(\beta=0.20\). (b) Stepwise changes in interruption bias reassign the same grain orientation multiset. Grey lines identify individual parents and the red line marks their mean under \(r=8,\ \beta=0.02\).

**Presentation caption.** At \(r=8\), raising \(\beta\) from 0 to 0.20 reduced the reconnection gain from 0.166 to 0.062.

**Takeaway and limits.** Orientation architecture and interface transport interact. Benefits shrink where low anisotropy or resistant interfaces dominate. A positive effect persisted at every sampled setting. The bias score represents a numerical assignment control and its response can show local reversals.

**Provenance.** [Factorial map and intervals](../data/Connectivity_Anisotropy_Boundary_Design_Map.csv), [interruption trajectories](../data/Connectivity_Transition.csv), and [plotting script](../scripts/figures.py).

## Learning 1. Spatial descriptors distinguish otherwise matched geometries

**Report caption.** (a) Fresh 2D geometry parents from represented families, (b) a separate waisted geometry family, and (c) true 3D geometries withheld from all 2D fitting. The horizontal axis is the difference in MAE on \(\log_{10}F\) between Hill and the listed model. Positive values favor the listed model. Open points are parent-macro mean gains and horizontal bars give 95% paired parent-bootstrap intervals.

**Presentation caption.** Spatial information improves fresh 2D prediction. The graph prior was strongest for waisted geometries and the XGBoost benchmark led in the small 3D test.

**Takeaway and limits.** The effect of adding spatial descriptors is larger than the incremental difference between the two spatial GPs on fresh 2D. Axes span different ranges. The five-parent waist and eight-parent 3D sets limit inference, and predictive intervals must be judged separately from the uncertainty bars on mean MAE gains.

**Provenance.** [Predictions](../data/Independent_Predictions.csv), [metrics](../data/Independent_Metrics.csv), [direct paired ablations](../data/Direct_Paired_Model_Comparisons.csv), and [plotting script](../scripts/figures.py).

## Design 2. A connected architecture remains favorable across tested uncertainties

**Report caption.** (a) Best lower-tail score over seven directional-query bundles per policy over eight matched acquisition replays using qualified discovery meshes. Each bundle contains four solver evaluations. Shading shows the minimum and maximum across replays. (b) Higher-resolution fresh \(F\) for candidate 4 compared with matched mixed texture and conventional radial architecture. Grey lines connect architectures within each fresh geometry/physical scenario. Red diamonds give the mean of the two lowest scores per architecture.

**Presentation caption.** The connected design had the highest lower-tail score in fresh tests. The nominal objective and a connectivity heuristic produced the same arrangement.

**Takeaway and limits.** The architecture survived parameter shifts numerically. On these four verification scenarios the radial control won one case and the Bayesian gain over space filling was inconclusive across the replays. The figure shows an outcome over a fixed pool and gives no fabrication or deployment evidence.

**Provenance.** [Qualified replay trace and costs](../data/Robust_Qualified_Mesh_Replay.csv), [coarse trace](../data/Robust_Acquisition_Trace.csv), [fresh cases](../data/Robust_Independent_Cases.csv), [mesh-resolved comparisons](../data/Robust_Independent_Comparisons.csv), and [plotting script](../scripts/figures.py).

## Design 3. The preferred architecture depends on the intrinsic diffusion tensor

**Report caption.** (a) Connected-minus-interrupted \(F\) with Cartesian drive and tensor-class assumptions for a basal-layered, uniaxial-channel, isotropic or three-axis tensor. Points and intervals are means and 95% parent bootstrap intervals from six geometries at each class and resistance. The isotropic points equal zero within numerical precision. (b) A separate outer-to-inner annulus experiment illustrates how radial alignment favors transport under radial drive. Open points are means, lines connect anisotropy settings, and bands show the full range over the four geometry parents. The annulus uses its own isotropic reference.

**Presentation caption.** Texture can guide transport only when the tensor carries directional contrast. The driving geometry also controls which way to align fast paths.

**Takeaway and limits.** Changes in assumed network dimensionality and anisotropy alter the importance of alignment. These are normalized sensitivity classes with no specimen-calibrated phase tensors. The annular distributions have a small geometry-dependent raster mismatch and are a directional control separate from the exact Cartesian texture matches.

**Provenance.** [Tensor class contrasts](../data/Tensor_Class_Design_Contrasts.csv), [annular comparison](../data/Annular_Drive_Comparison.csv), [sensitivity case data](../data/Sensitivity_Spatial_Features_and_Transport.csv), [constitutive scenarios](../scripts/parameterization.py), and [plotting script](../scripts/figures.py).
