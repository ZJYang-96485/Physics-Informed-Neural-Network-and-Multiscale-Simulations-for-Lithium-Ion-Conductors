# Wall access changes the apparent texture effect

[PDF](Historical_surface.pdf) · [PNG](Historical_surface.png) · Editable SVG · [Plotted points](Historical_surface.csv) · Script

**Report caption.** Simulated surface-concentration lag at 900 s on previously exposed grain networks. Each point is a signed difference of two lags in mol m⁻³. Lag is the volume mean minus the solid-side surface concentration. Exterior means exclude slot faces. Wetted means include every face with nonzero exchange, weighted by its physical area. Negative F − R means that F has a smaller lag at the same wall condition. Both histories reach the same normalized lithium inventory at 800 s and receive equal increments thereafter. Only the earlier loading differs. The bars sum the absolute mesh and half-time-step movements of the two terms. They describe numerical sensitivity. They carry no sampling confidence level. The dashed line marks zero. The horizontal scales match within each row.

- **a** Changing from the blocked F texture to open R changes both orientation and access. In D48 the corresponding exterior difference, FB − RO, crosses zero under a geometry change. The wetted difference stays positive. With access held fixed, F has less lag than R for both blocked and open walls.
- **b** Six archived networks under history M show the dependence on access. Five have smaller F lag at an open wall. D115 reverses that trend. The redrawn geometry uses the registered late mesh selection, including escalation of D114.
- **c** D48 uses the original geometry, only repeated grain labels, only a repeated solid and slot mask and both repeated. The selected exterior contrast changes most when the outline is fixed. The larger mesh pair leaves the redrawn sign unresolved.
- **d** In D115, the selected open-wall F − R difference under M is +42.91 [2.25, 83.56] mol m⁻³. Under Rb it is +38.83 [−0.71, 78.37] mol m⁻³. The larger pair resolves a positive Rb value. The registered smaller pair remains unresolved.

**Presentation caption.** Holding access fixed exposes a texture effect that varies by grain network. On D115 the open-wall sign reverses relative to the other five networks.

**Interpretation.** A universal texture ranking would miss the D115 example. The results are retrospective simulations with two artificial texture assignments per parent and no experimental counterpart. Episode counts, numerical refinements and the two textures add no independent specimens.

**Provenance.** `surface_pairs.py` reconstructs the contrasts from archived 24K-B and 24L-W events using the 24L-W surface definition and admission tables. `history_plot.py` reads `surface_pairs.csv`. The source manifests are recorded in `surface_check.json` and `figure_log.json`. All three final exports were inspected.
