# Keep the 24M-I poster and reserve 24P for the technical review

Keep the [existing poster story](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/d886e375228169cf8b226955fa4983860dd1c87a/results/ml/Checkpoint24/Review_24M_I_W/poster/24MI_Poster_Story.md) unchanged. Use the new [paired simulation](physics/orientation.pdf) as an appendix if needed, with the qualifier **synthetic grains, matched current and inventory, no measured orientation pair**. The [electrode comparison](kuhn/diagnostic.pdf) and [full-cell example](mj1/diagnostics/mj1.pdf) answer different questions.

## A defensible statement for a presentation

Changing the accessible surface altered the predicted voltage contrast between two assignments of diffusion axes. Three simulated networks had one sign under blocked access, and a fourth had the other sign. Electrical model choices and measurement resolution affected our ability to distinguish these differences. The experimental data do not demonstrate a transferable microstructure advantage.

## Keep the separate engineering limit visible

For a 5.1532 Ah cell, moving from 10% to 80% requires 3.60724 Ah. Even with perfect coulombic efficiency, 10 A sustained for 900 s can add at most 2.500 Ah. That leaves at least 1.10724 Ah unmet and caps the final state at 58.51%. Meeting the target in that time would require a mean of at least 14.42896 A. A voltage taper reduces delivery further. This is charge accounting for a separate design constraint. The experimental MJ1 records do not test this cell and the arithmetic does not recommend a charging current.

## Evidence that would change the decision

Run a blocked-versus-wetted comparison within each of two independently indexed orientation classes. Hold composition, active loading, starting lithium, temperature, fabrication batch and measured total wetted area fixed within each orientation comparison. Where opening a slot changes area, include a matched-area external-surface control and report both access and area. Record the actual 3D network, slot connectivity and interface chemistry separately. Keep electrodes, channels and runs identifiable.

Randomize the channel and pulse order. Cross two amplitudes with two durations, plus a matched-charge pair with a shared final segment. Prespecify the final loaded voltage, measured interruption time, bounds on the switch delay and recovery from +2 to +120 s. Retain +10 s as a sensitivity. Use synchronized current and voltage, a separate reference check, raw timestamps and independent counter integration. Include a no-change pair and repeated reference measurements. Test both a fine reading budget and the actual acquisition chain by injecting known differences before unblinding.

Estimate between-electrode and within-electrode variation on separately prepared pilot replicates. Use the measured paired dispersion and precommitted false-positive and detection goals to size a new cohort. One 2327 history and simulated noise cannot set the replication count. Freeze models before disclosing whole new specimens and compare predictive improvements against the strongest electrical and spherical controls.
