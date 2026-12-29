# 24M-I Windows · Does a reduced particle model preserve the effect of wetting?

**On one simulated particle, opening an internal wall reduced the effect of grain orientation on surface lithium depletion by 64%.** The reduced response captured that change at 900 s and passed both full-length schedules. The short-pulse and spatial checks explain why we cannot yet use it to predict when a measured cell will taper.

[One-page decision](Decision.pdf) · [Full report](REPORT.md) · [Physics and equations](METHODS.md) · [Poster evidence](poster/24MI_Poster_Evidence.pdf) · [Review checks](REPLAY.md)

## What changed at fixed charge?

Surface lag is the concentration inside the solid averaged over its volume, minus the mean concentration at its wetted surface. In Pulse25, the same nine-grain solid received the same extraction history. F and R change its grain axes. Opening the wall increases wetted area by 20% while keeping solid volume fixed.

| Difference in lag at 900 s (mol/m³) | Direct 64³, placement 0 | Placement 0.5 | Reduced | Numerical range |
|---|---:|---:|---:|---:|
| F minus R with blocked wall | −87.29 | −87.20 | −84.10 | −89.08 to −85.40 |
| F minus R with open wall | −31.72 | −31.64 | −31.10 | −32.67 to −30.69 |
| Change on opening | **+55.58** | **+55.56** | **+53.00** | **+52.81 to +58.32** |

The predicted change falls inside the direct numerical range. The blocked-wall prediction falls outside its range. These ranges combine mesh, time-step and placement sensitivity. They do not estimate specimen variation.

[Paired effects](checks/interaction.csv) · [Direct contrasts](results/contrasts64.csv) · [Area and redistribution](results/access64.csv) · [Equal inventory, different history](results/matched_inventory64.csv)

## Which claims survived?

| Test | Decision | Review evidence |
|---|---|---|
| Two 900 s synthetic drives | All 8 arm–drive cases passed at both placements. Worst guarded error was 4.13% against 48³ and 3.71% against 64³. | [Original](results/scores48.csv) · [Refined](results/scores64.csv) |
| Withheld 24 s double pulse | The original and refitted models each passed 0/8 placement tests. Keep the new fit in development. | [Scores](FAST1/scores.csv) · [Protocol](FAST_PROTOCOL.md) |
| Local lithium flux | None of the 24 native comparisons had a resolved 96³ reference. No local flux map qualifies. | [Spatial checks](spatial/summary.csv) |
| Measured cell response | No physical match across 36 pulses in one electrode record or 12 earlier curves from four MJ1 cells. The independent Mac comparison is pending. | [Eligibility](ELIGIBILITY.md) · [Exclusions](exclusions.csv) |

## Why keep the existing poster?

On six earlier simulated networks, ridge lowered average curve error from 5.71% to 3.47% while the observed error in the orientation difference rose from 3.26 to 4.83 mol/m³. The paired 95% interval for the latter change includes zero. The model comparison shows why a design decision needs a direct check of the difference between candidates.

[Network means](history/by_network.csv) · [Paired intervals](history/bootstrap.csv) · [Poster decision](POSTER_DECISION.md) · [Claims](claims.csv)

**Next test.** Reserve a cathode pulse and rest on one indexed specimen with measured wall access, loading, equilibrium, temperature, reference potential and registered lithium imaging. Freeze predictions before revealing the response.

This branch contains a compact review. The complete Windows handoff, native fields and raw research inputs remain local. The [run receipt](CLOSURE.json) records verification of 3,600 intervals and a clean direct replay of the blocked and open F pair. The [review manifest](SHA256SUMS.txt) covers this folder only.

[Study plan](PLAN.md) · [Sources](sources.csv) · [Earlier Windows review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/1755a13b3e46833e2b02b70e9df20db31e96c8a4/results/ml/Checkpoint24/Review_24M_W)
