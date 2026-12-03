# Checkpoint 22E — Minimum physical mobility reference

**Retain Pmn21 Li2MnSiO4/mp-559240 for minimum-reference preparation, with 0 accepted physical rates.** The [candidate comparison](mobility_candidate_comparison.csv) also considers experimentally reconstructed LiFePO4 and the I-43m Li3NbS4 alternative. LiFePO4 is practically relevant but has unresolved source-cell/SOC correspondence; the matched Li3NbS4 parent lacks a matching barrier path. Neither currently offers a more complete locally qualified rate network.

The CP22B audit provides a 127-atom Li31Mn16Si16O64 source reference, 31 modeled Li and 32 ideal vacancy positions in a 2 × 2 × 1 parent supercell. Nominal vacancy fraction 1/32 is not verified experimental SOC. At 4.5 Å, there are 320 proposed directed events in 6 geometric undirected orbits; 2 orbits have source references and 4 do not. The exact-reference graph has winding rank 0. All source endpoint basins, free energies and rates still fail physical qualification. The 2 archived references are initializers, not accepted saddles.


\[
k_{ij}(T)=\frac{k_BT}{h}\exp[-(G^\ddagger_{ij}(T)-G_i(T))/(k_BT)],\qquad
\frac{k_{ij}}{k_{ji}}=\exp[-(G_j-G_i)/(k_BT)].
\]
\[
\mathbf D_\sigma=\lim_{t\to\infty}\frac{\left\langle
(\sum_a\Delta\mathbf r_a)(\sum_a\Delta\mathbf r_a)^T\right\rangle}{2Nt},\qquad
\boldsymbol\mu=\frac{|q|\mathbf D_\sigma}{k_BT},\qquad
\boldsymbol\sigma=\frac{nq^2\mathbf D_\sigma}{k_BT}.
\]


Here N is the explicitly modeled ion count and n=N/V uses the same carrier convention. Collective charge diffusion includes correlations and differs from tracer diffusion and chemical diffusion. The TST free-energy expression assumes a consistent saddle partition convention; alternatively reuse CP18 classical Vineyard products with matching energetic conventions, without double counting vibration factors. Explicit basin degeneracies must enter the detailed-balance convention consistently.

The [14-step calculation queue](minimum_mobility_calculation_queue.csv) specifies inputs, outputs, dependencies and acceptance criteria for phase/SOC/charge compensation, magnetic/electronic state, defect cells, stable endpoints, missing orbits, directional NEB, modes, prefactors, balance, network closure, rates, KMC, collective diffusion and conversion. Proposed 0.01 eV/Å endpoint force and 0.02 eV energetic sensitivities are future acceptance proposals, not values reported for existing calculations. The old source endpoint forces around 0.0756–0.0971 eV/Å are not promoted to stable-basin proof.

Reuse the existing src/transport CP17–18 TST, periodic geometry, configuration network, KMC clock/corrector and quantity-conversion modules. New code only audits their interfaces/tests; no physical rates, guessed 10^13/s prefactors, DFT, MD or real-material KMC is generated. The old conditional full-Hessian plan remains 10668 displaced-force evaluations, with 3048 for one IS-plus-TS two-size reference; these exclude relaxation and NEB cost and assume later-verified reuse. Hardware time is unknown.
