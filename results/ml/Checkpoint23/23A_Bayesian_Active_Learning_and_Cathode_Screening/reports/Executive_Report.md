# Checkpoint 23A executive report

**December 8, 2026 · Consolidated for review**

Both archived benchmarks reproduced. The AIGINN sampled-profile-range predictor reached **0.2469 eV** host-balanced MAE across the three locked folds. The protocol-specific XGBoost predictor reached **0.1455 log₁₀** curve-balanced MAE across the two held LG M50 cells. Checkpoint 23A retains both production families.

## Research conclusions

- **Structural acquisition improved the fixed-group comparison.** At 120 acquired hosts, host-balanced IVR reduced AIGINN error from 0.2946 to 0.2703 eV compared with random. The paired difference was −0.0243 eV with a conditional 95% host-bootstrap interval of [−0.0336, −0.0145] eV. IVR revealed about 456 paths versus 344 and covered 194 versus 166 framework groups. The advantage depends on the budget unit.
- **At matched path ceilings, results varied.** At 150 archived pathways, per-path IVR reached 0.3125 eV compared with 0.3238 eV for random. At 200, per-path IVR reached 0.2961 eV and random 0.2953 eV. These are actual refits that respect whole groups.
- **Transport IVR did not reliably improve XGBoost.** The mean normalized learning-curve area was 0.1639 log₁₀ for IVR and 0.1633 for random. The sign reversed between the two donors. An XGBoost composition–temperature interaction variant gave 0.1448 log₁₀ at full budget versus 0.1455 for the paired baseline and performed better on held temperatures within the same study. The two-cell evidence does not warrant adopting it.
- **New evidence expanded the archive.** Six checksum-verified LG MJ1 parameter tables yielded 189 source rows and 63 distinct branch positions across three reductions. Different models fitted to the same observations produce much larger shifts than the internal LG M50 predictor errors. The MJ1 rows remain in a separate observable class. Three solid-composite tomograms now have directional two-point descriptors. Same-specimen 3D geometry with qualified transport observations remains unavailable.
- **The five provisional structures remain NMC811 Mukherjee-v2, LFP Devi275, LCO Devi520, LMO Devi310 and LMSO mp-559240.** LNMO remains the strongest reserve. Two neutron-refined average LNMO structures passed crystallographic geometry checks. Their occupations, composition and phase history are specific to the sources. Exact explicit vacancy configurations and phase-matched ionic measurements remain open.

## Qualification

| Result | Status | Supported scope |
|---|---|---|
| Scalar, correlated batch and grouped acquisition | **GO** | Exact finite-reference Gaussian conditioning, tested against direct Schur updates |
| Retrospective data efficiency | **CONDITIONAL** | AIGINN at matched host counts in the original source. Matched path results vary. XGBoost IVR has no repeatable benefit across the two cells |
| XGBoost reliability | **CONDITIONAL** | Forward inference for apparent LG M50 positive-electrode GITT diffusivity in the supported branch, temperature and Li-fraction envelope |
| AIGINN reliability | **CONDITIONAL** | Fixed frozen-feature readout for the archived Li sampled-profile-range benchmark |
| Microstructure contribution to prediction | **NO-GO** | Geometry computation is usable. Matched independent labels and validation remain absent |
| Independent physical validation and electrical mobility | **NO-GO** | No new compatible independent target labels, phase-matched carrier density or validated response conversion |
| Candidate-selection reliability | **CONDITIONAL** | Provisional Li-first investigation portfolio with exact saved structures and explicit evidence gates |
| Prospective acquisition readiness | **CONDITIONAL** | Ranked requests and analytical checks are prepared for review. Directional and specimen-level prerequisites remain |

For the presentation, show the group-budget curve beside the pathway-budget comparison, the transport learning curves for each held donor, and the difference between LNMO average structural evidence and a specimen-registered transport model. Start physical follow-up with independent NMC811 geometry–GITT pairs, LNMO phase qualification, and the LMSO common-reference and span check.

[Technical report](Technical_Report.md) · [Figure captions](../figures/Figure_Captions.md) · [Reproduction instructions](../REPRODUCE.md)
