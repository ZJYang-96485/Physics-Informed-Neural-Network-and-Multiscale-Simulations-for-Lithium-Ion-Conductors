# 24Q Windows | Does surface location matter at fixed area?

**Yes in the forward model. Experimental validation is still open.** The predicted voltage changed when the same amount of reactive area moved. The gap between orientation assignments usually narrowed under distributed masking. A localized mask could reverse that conclusion, even on an unseen network. Real measurements lack the matched microstructure and access labels needed to test it.

Start with the **[one-page decision](DECISION.pdf)** or [text version](DECISION.md). The [numerical report](RESULTS.md) gives every paired primary result and the numerical uncertainty. The [worked example](BRIDGE.md) follows a measured NMC811 grain from its pole through a rotated diffusion tensor to signed lithium flux and predicted voltage. [24R measurement plan](experiment/MEASUREMENT.md) explains which observation could change the decision.

[Preview all ten figure pages](figures/Overview.png)

## Review in evidence order

| Question | Figure | Evidence |
|---|---|---|
| What was held fixed? | [Particle, grains, dimensions and areas](figures/01_structure.pdf) | [Materials, state, provenance and assumptions](MATERIALS_AND_STRUCTURE.md) |
| Where did the current move? | [Matched 3D surfaces](figures/02_surface.pdf) | [Patch integrals](simulation/faces.csv) and [voltage accounting](simulation/components.csv) |
| How did the interior respond? | [Signed cross sections, Li and pulse traces](figures/03_section.pdf) | [Plane summaries](simulation/planes.csv) and [transport equations](simulation/METHODS.md) |
| Did the effect survive other masks? | [All eight networks and both histories](figures/04_location.pdf) | [Margins](simulation/margins.csv.gz), [arm shifts and shams](simulation/locations.csv.gz), [resolution terms](simulation/endpoints.csv.gz) |
| What comes from measured crystallography? | [Four Site 5 plates](ebsd/Site5.pdf) | [Section calculations and limitations](ebsd/EBSD.md), [archive records](materials/sources.csv) |
| Can a voltage measurement distinguish it? | [Blind synthetic observer](figures/05_detection.pdf) | [Noise model](detection/METHODS.md), [performance and failure modes](detection/RESULTS.md) |
| Do available experiments establish transfer? | [Kuhn pulses and Kim MJ1 cells](experiment/experiments.pdf) | [Experimental controls](experiment/README.md), [pulse omissions](experiment/pulse_omissions.csv), [cell scores](experiment/cells.csv) |

**Keep the units of evidence separate.** Eight synthetic networks include four new draws. One observed section underlies all measured-orientation patches. Two histories, multiple meshes, individual grains, windows and repeated draws are not additional specimens. The Kuhn electrode, the Kim full cells and the 5.1532 Ah design are separate physical systems. No inverse charging optimization or alteration to the prior poster is part of this work.

## Verify offline

From this directory with Python, NumPy and SciPy installed, run

```powershell
python -B verify.py
```

This checks the [manifest](SHA256SUMS.txt), plan hashes, scheduling coverage, all compact ledgers, voltage reductions, spatial snapshots and observer simulations. Add `--sample` to repeat representative forward solves. See [reproduction](REPRODUCE.md) for independent reference replays and the optional original-data checks. The [failure record](FAILURES.md) includes interruptions and omitted calculations. [Execution record](provenance/runtime.json) · [configuration](plan.json) · [registration](registration.json) · [source pins](sources.json)

This directory is a local review release. It contains sparse fields, executable verification and primary numerical tables. Native archives and full solver histories remain outside the package.
