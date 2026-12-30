# 24O | What does 3D transport add to a charging curve?

**Keep the electrical and spherical controls. Keep the 24M-I poster.** A simulated particle retains a memory of earlier current. Its voltage signal has yet to demonstrate reliable predictive value on a physical specimen.

[Main comparison](figures/02_Loaded.pdf) · [Figure overview](figures/Contact.png) · [Report](REPORT.md) · [Equations](METHODS.md) · [Claim index](claims.csv) · [Replay](REPLAY.md)

| Decision | Candidate error | Comparison | Control error minus candidate error |
|---|---:|---:|---:|
| Charging voltage under measured current • unresolved | Coupled 3D 3.214 mV | Area sphere 3.289 mV | +0.0749 mV, sensitivity ±0.1063 |
| Rest, drop from 2 to 120 s • no joint win | Coupled 3D 0.2909 mV | Area sphere 0.2569 mV | −0.0340 mV, sensitivity ±0.6040 |
| Rest, integrated waveform • unresolved | Coupled 3D 0.2676 mV | Area sphere 0.3010 mV | +0.0334 mV, sensitivity ±0.2779 |
| Free 3C charge and taper • no gain | 37 modes 63.38 mAh, 0.736 A | Area 63.38 mAh, 0.736 A | Zero to numerical precision |
| Same 3C forecast, historical control | 37 modes 63.38 mAh, 0.736 A | Same-rate mean 7.72 mAh, 0.084 A | −55.65 mAh, −0.652 A |
| 3C excluded from calibration • no transfer gain | 37 modes 82.85 mAh, 0.962 A | Area 82.85 mAh, 0.962 A | Zero to numerical precision |

**Charged electrode.** One previously examined 2327 working electrode contributed 12 later pulses, all beyond the 18-pulse training range. The fitted 3D term beat the selected sphere on 10 of 12 loaded pulses. Most of that difference arose in the first third of charge. Terminal errors were 5.933 and 5.935 mV. Even against the electrical-only 3.345 mV, the 0.131 mV gain was inside ±0.782 mV. These are paired changes under specified perturbations. They carry no confidence level.

**Recovery.** The observed mean drop was 2.209 mV. The prescribed coupled calculation gave just 0.488 mV. Fitting an amplitude of 4.45 alongside electrical polarization brought the mean to 2.264 mV. The electrical terms already explain 97.70% of this candidate's training feature energy. Constraining each recovery curve to the same predicted electrical drop at 120 s reverses the apparent waveform advantage. Neither the magnitude nor the fitted gain identifies a real grain network.

**Whole cell.** Eight previously examined MJ1 cells supplied four development and four evaluation cells. The empirical filter is equivalent to RC memory. Its extra fitted gain reached zero. Against the same-rate mean, paired 95% whole-cell bootstrap intervals were −63.09 to −43.13 mAh and −0.717 to −0.531 A. These describe four cells. The same-rate comparison is ineligible when 3C is excluded from training. The two experiments have no specimen linkage.

**Fastest falsification.** Even after the voltage controller reaches its target, it overdelivers about 61.7 mAh during shared 3C taper alone. Clamped voltage cannot validate the current law.

**Next experiment.** Reserve independent electrodes with indexed orientations, blocked internal access, measured active loading and wetted area. Cross current and duration, then compare equal-charge history pairs at matched starting inventory with an independent reference. Freeze both predictions first. Prioritize the +2 to +120 s drop, with the timing and voltage budget in the [report](REPORT.md#decisive-measurement).
