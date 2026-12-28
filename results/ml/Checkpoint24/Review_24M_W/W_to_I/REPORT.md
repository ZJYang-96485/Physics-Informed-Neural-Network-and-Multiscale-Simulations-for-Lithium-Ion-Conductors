# Windows particle response for later integration

**Development only.** D48 is one exposed, simulated nine-grain network. The four entries share its solid, with paired F/R slow axes and a blocked B or open O slot. The data describe a single linear material assumption at 298.15 K. There is no assignment to a measured electrode, no thermal law and no forecast of terminal charge. No joint cell run is included.

## What the entries support

Each entry was calibrated on a small step, a short pulse and a multipulse history with up to 3200 s of rest. The coefficients were frozen before direct evaluation on a ramp with decay and an interrupted drive. Both histories start at equilibrium. The packet includes the latter at its actual 210 interval endpoints. The engineering test passed on both grid placements for these four arms. The worst conservative relative lag error was 4.15% or less and the worst absolute nominated endpoint including numerical allowance was below 270 mol/m³. These are repeated numerical tests on one network.

The signed fields require their own numerical and physical checks. Treat the response as a sensitivity at the stated discretization. Do not use it to rank designs. The independently generated toy values in `smoke` have no material meaning.

Calibration reached a maximum fractional removal of 0.0734 of the full concentration scale. The held interrupted profile tested extrapolation to 0.0894. The sealed bulk range ends there, allowing 10⁻⁸ mol/m³ for roundoff. A history inside the scalar ranges may still differ materially from the two tested profiles. The ramp uses midpoint samples held for each interval. No continuous ramp is implied.

Wet exterior and optional slot areas enter the particle current once. Apply a commanded layer current per represented solid volume through $j=I_\ell/(aV_\ell)$ with $a=A_w/V$. Positive current extracts lithium. The trace used for kinetics is the wetted solid-side concentration before a film drop. A Robin contact has already affected the split of exchange. Do not charge for that same drop again. Zero net extraction can permit simultaneous local inflow and outflow.

## Reproduction

Check the delivered manifest and unmodified shared kit first. Run the following from the parent of `W_to_I` and `shared`, using new output paths. The supplied Python uses UTF-8 and requires Python 3.11 or later.

~~~sh
python -B shared/packets.py check W W_to_I
python -B shared/bridge.py --particle W_to_I/particles/D48FO/particle.json --initial W_to_I/particles/D48FO/initial.csv --drive W_to_I/particles/D48FO/drive.csv --out reference.csv
python -B W_to_I/reduced.py --particle W_to_I/particles/D48FO/particle.json --initial W_to_I/particles/D48FO/initial.csv --drive W_to_I/particles/D48FO/drive.csv --out reduced.csv
python -B W_to_I/replay3d.py --particle W_to_I/particles/D48FO/particle.json --initial W_to_I/particles/D48FO/initial.csv --drive W_to_I/particles/D48FO/drive.csv --out direct_FO
~~~

The reference and independent reduced evaluators use the standard library. The independent command enforces the joint support for this handoff. The bridge checks schema and individual ranges. Apply the joint checks before using an external schedule. Use the Windows environment pinned in `requirements.txt` for the direct solver. Regenerate the graph with `shape.make(32,0,48,texture,wall)`. Its digest includes the active-face mask and numerical geometry. The direct command checks this strict digest and can reject platforms with different floating-point implementations.

- Supply a uniform equilibrium at the stored initial concentration with zero modal memory, a complete time-major prefix, identical depth clocks starting at zero and the stored layer order. Seven arbitrary memory values cannot specify the initial three-dimensional field.
- Use positive-duration intervals of at most 10 s to at most 900 s. Each command is a constant interval-mean Faradaic current density. Subdivide any underlying varying drive before export. Use only the individual ranges in the particle JSON. Only the two reported shapes have been tested.
- The direct command selects all depths for up to three, otherwise first, middle and last. It writes the 32 nominal direct trajectory, step and mesh comparisons against independent 32 half-time and 48 trajectories, physical step audit, support metadata and full signed snapshots with coordinates and grain IDs. Its `admitted` flag covers nominal conservation and state checks only. See `provenance.json` for aggregate tests. Sensitivity tables and raw archives remain on Windows.

The fixed seven coefficients are dimensionless, ordered by the seven shared poles, and need not sum to one. Retain the full memory through an observation prefix. Other chemistries, initialization, temperatures, aging and unobserved access patterns require separate validation.
