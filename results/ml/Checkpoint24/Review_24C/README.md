# Checkpoint 24C | Can a particle slot shorten fast charging?

**The open slot shortened the modeled charge by 36–48 seconds in two new particle geometries. Both still needed about 20 minutes to reach 80% state of charge from 10%.** Neither study establishes a design that meets the 15-minute target. The next experiment should compare fully wetted 0.25 µm slots with blocked slots and intact particles at matched usable capacity, with independent measurements of wetting and heat loss.

[One-page decision](Integrated/START_HERE.pdf) · [Integrated report](Integrated/reports/Illustrated_report.pdf) · [Electrochemistry report](Electrochemistry/reports/Illustrated_report.pdf) · [Numerical margins](Integrated/results/Final_margins.csv)

[![Held slow-charge curve, simulated particle flux, voltage shift and charge at the deadline](Integrated/figures/14_Poster.png)](Integrated/figures/14_Poster.pdf)

## What the evidence supports

| Question | Finding | Limit |
| --- | --- | --- |
| Can we predict a measured charge curve? | On [32 additional cells](Integrated/results/Extra_summary.csv), correcting the initial voltage reduced full-curve particle-model mean absolute error from 24.45 to 6.01 mV. The lookup gave 2.30 mV. | These were 0.5 A charges from [one study](https://zenodo.org/records/10637534). There was no measured slot geometry for these cells. |
| What limits the reference cell? | The [16 A simulation, case F11](Electrochemistry/results/Rate_cases.csv), reached 4.2 V after 227 s. Current tapered and the cell reached 64.70% at 900 s, 0.788 Ah short. | This reference uses spherical particles. Only matched pairs within the coupled model isolate the geometry change. |
| Does the opening help the particle? | [Five of six original geometries](Electrochemistry/results/Particle_pairs.csv) passed the primary screen. P07 failed the flux comparison. | The imposed particle waveform alone cannot establish a full-cell charging time. |
| What survives coupling? | At 900 s, [intact → open](Integrated/results/Final_margins.csv) gave 69.75 → 70.69% for P13 and 70.11 → 70.81% for P14. The open twins ran 2.91 and 2.22 K hotter. | The time gains exceeded the numerical margins. The small state-of-charge gains did not. P14 also failed its [primary particle flux check](Integrated/results/Fresh_particles.csv). |

Multiplying electrolyte conductivity and diffusivity by 2.5 produced a hypothetical time crossing. Only P13 separated the intact and open cases across the target after numerical margins. Doubling heat loss brought both new open cases back below 80%. The model also flagged negative anode potential differences. [See the sensitivity analysis and exclusions](Integrated/reports/Results.md).

## Review both studies

| Review material | Electrochemistry and particle screening | Coupled calibration and inverse design |
| --- | --- | --- |
| Decisions | [One page](Electrochemistry/START_HERE.pdf) · [Results](Electrochemistry/reports/Results.md) · [Decisions](Electrochemistry/results/Decision_register.csv) | [One page](Integrated/START_HERE.pdf) · [Results](Integrated/reports/Results.md) · [Decisions](Integrated/results/Decision_register.csv) |
| Figures | [Poster](Electrochemistry/figures/24_Poster.pdf) · [24 figures](Electrochemistry/figures/Contact_sheets.pdf) · [Captions and downloads](Electrochemistry/reports/Figure_guide.md) | [Poster](Integrated/figures/14_Poster.pdf) · [14 figures](Integrated/figures/Contact_sheets.pdf) · [Captions and downloads](Integrated/reports/Figure_guide.md) |
| Methods | [Protocol](Electrochemistry/Protocol.md) · [Equations and sources](Electrochemistry/reports/Methods.md) | [Protocol](Integrated/Protocol.md) · [Equations and sources](Integrated/reports/Methods.md) |
| Checks | [Executed notebook](Electrochemistry/notebooks/24C_Review.ipynb) · [Verification](Electrochemistry/reports/Verification.md) | [Executed notebook](Integrated/notebooks/24C_Review.ipynb) · [Verification](Integrated/reports/Verification.md) |
| Interactive fields | [Prescribed waveform](Electrochemistry/Flux_explorer.html) | [Local coupled flux](Integrated/Local_flux_explorer.html) |

For either interactive field, select **Download raw file** on GitHub and open the saved HTML in a browser. Both viewers work offline. To rerun the notebook checks, keep each study’s results folder beside its notebooks folder and launch the notebook with Python, NumPy and pandas.

## Scope and provenance

This review contains the two 16 December 2026 runs, selected derived tables, original figure exports and their source records. Raw cell files, solver workspaces, scripts and the full replay bundle remain in the research archive. Figure source lists identify the archived inputs and plotting scripts, including files outside this review. The verification reports describe the original runs. Both share the same compute ledger.

**Review correction.** The [32-cell mean](Integrated/results/Extra_summary.csv) for the unmodified Doyle–Fuller–Newman model is 40.54 mV. The archived results text used the [31-cell text-only mean](Integrated/results/Strict_text/Extra_summary.csv) of 40.48 mV. The review text uses the complete cohort following [binary verification](Integrated/results/Binary_recovery.json). The ranking is unchanged.

[Review manifest](Review_manifest.csv) records published and original SHA-256 hashes. Review copies of the Markdown files use portable links. Run `python check_review.py` from this directory to verify the files and recompute the headline comparisons. [Earlier review covering 23Z through 24B](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/9edb0d1f12674ad1a02c945230a10750554dbdd7/results/ml/Checkpoint24/Review_23Z_to_24B).
