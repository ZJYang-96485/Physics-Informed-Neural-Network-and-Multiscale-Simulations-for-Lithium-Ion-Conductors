# What the cathode records can establish

**One measured family.** Kuhn et al. provide an NMC working electrode, composite graphite/silicon-oxide counter electrode and lithium-metal reference in a three-electrode coin cell. The [2327 charge member](https://zenodo.org/records/15537295) supplies working potential against lithium, so this comparison needs no modeled negative-electrode voltage. The record gives a measured potential and temperature history. A measurement ID alone cannot link that record to the D48 geometry, a complete electrode mass, or an independent cell population. All Zenodo records below are version 1.0.0 and carry CC BY 4.0. Derived tables use selected clocks, rescaled units and pulse differences. The local package excludes original records and workflow files.

## Calibration overlap

1. The [raw GITT deposit](https://zenodo.org/records/15536952) has a 272,569,809-byte 2327 CSV. The [preprocessing workflow](https://zenodo.org/records/15535256) reads time, voltage, current, temperature and Command from columns 1, 6, 7, 12 and 17, respectively, counting from zero. It applies a current multiplier of −1 to Charge and +1 to Pause and CalcOnce. Thus, on the structured charge branch, positive extraction equals minus the recorded current. This sign convention applies to this specific export. Keep the initial opposite-sign transient and do not smooth across interruption.
2. The [OCV extraction workflow](https://zenodo.org/records/15537438) names the same 2327 Parquet file. Its registered ep_bolfi v1.8 extraction uses `segments=[(3, None, 2)]` and `exclude=1800`. On the indexed record this selects the pre-pulse rest and subsequent odd-numbered rests. The [OCV outputs](https://zenodo.org/records/15537435) include the charge extraction JSON for 2327 and discharge JSON for 2321. Inventory and workflow provenance, without using any fitted voltage, establish the overlap. The empirical chronological test never uses these OCV outputs.
3. [The MJ1 parameter collection](https://zenodo.org/records/15496570) binds the main `lg_mj1.py` positive OCP and its derivative to functions explicitly named for 2327. Its positive concentration uses a 5.26 mAh cm⁻² capacity convention. The initial concentration function is explicitly a half-full placeholder. Its 18 mm disk comment, 74 µm coating, 0.23 positive porosity, active fraction multiplier 0.92, radius 2.375 µm and 298.46 K reference are priors. The separate positive diffusivity delithiation parameterization script names the 2321 discharge extraction and sets D initially to 10⁻¹³ m²/s for a logarithmic search from 10⁻¹⁶ to 10⁻¹⁰ m²/s. This initial value is not an identification result. All downloaded code was treated as text. A model using the 2327 positive OCP is necessarily a related-data sensitivity test, even if the material parameters are held fixed.

## Can an impedance run serve as a second relaxation experiment?

[The extra charge member](https://zenodo.org/records/15537285) contains 1,542,076 rows across 147 indexed groups in a 9,987,573-byte Parquet file. The metadata footer identifies six fields, covering index, elapsed time, current, voltage, temperature and Command. It records 36 Charge groups with **positive** currents, 73 Pause groups, 36 Set-Temp groups and two CalcOnce groups. Charge intervals span 814.93–2037.31 s by group timestamp extrema. A first charge group has index 5, followed by a Pause and then a Set-Temp. The current extrema on Pause and Set-Temp are zero. No column records AC amplitude, perturbation frequency, phase or a synchronized impedance flag.

The [raw impedance CSV](https://zenodo.org/records/15536942) has the same header as the ordinary GITT CSV. Its [different preprocessing workflow](https://zenodo.org/records/15535240) applies `flip-voltage-sign=true` and does not apply the 2327 Charge multiplier. The stored sign and timing conventions are therefore not interchangeable. These checks used only the two raw headers, verified workflows and the EIS Parquet footer via HTTP 206. No complete impedance Parquet download, checksum qualification of the full member or measured-voltage comparison was performed. Pause labels alone cannot exclude an impedance perturbation. The available metadata also do not establish a separate specimen. Exclude this branch from the scored population pending test logs and specimen lineage.

## Interpreting the earlier 0.032 mV

The [published Mac review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/161feedbf7728ab70aa7ebbecb0ca1f585d8f45e/results/ml/Checkpoint24/Review_24MI_M/README.md) reports a 0.032 mV prediction for the **first rest sample to 120 s**, excluding the interruption jump. Its [diffusion table](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/161feedbf7728ab70aa7ebbecb0ca1f585d8f45e/results/ml/Checkpoint24/Review_24MI_M/Diffusion.csv) covers the four synthetic D48 configurations. None of the five published files exposes a complete first-pulse solver, electrode state, radius, mobility, OCP slope, or first-sample treatment for the 2327 sphere. Preserve 0.032 mV as an archival scalar, outside the new 2–120 s predictive ranking.

A scale calculation shows why the scalar cannot recover the underlying law. Assume a uniform, initially equilibrated sphere and a rectangular 0.4994 mA extraction for 804 s. Use the disk prior above with volume $V=1.33397\times10^{-8}$ m³, capacity-equivalent swing $C=37,438$ mol m⁻³, and $r=I/(FV)$. At elapsed rest time $t$, the lag is

$$
\ell(t)=\frac{2r\tau}{3}\sum_{n=1}^{\infty}
\frac{1-\exp(-804\lambda_n^2/\tau)}{\lambda_n^2}
\exp(-t\lambda_n^2/\tau),
\quad \tau=R^2/D,\quad \tan\lambda_n=\lambda_n,\quad\lambda_n>0.
$$

Use the exact static sum at zero and 512 roots for decaying terms. With a local negative OCP slope, a voltage decrease of 0.032 mV would require the following slope magnitudes per capacity-equivalent lithiation fraction.

| Assumed D (m²/s) | Recovery 0–120 s (mol/m³) | Recovery 2–120 s (mol/m³) | Required slope for the 0–120 s scalar (V) |
|---|---:|---:|---:|
| 10⁻¹³ | 1.459 | 0.385 | 0.821 |
| 4 × 10⁻¹⁵ | 33.198 | 25.957 | 0.036 |

The two mobilities here are deliberately different reference scales. Neither radius nor capacity swing confirms a measured stoichiometric state. The implied slopes are algebraic requirements, never fitted model inputs. The same scalar admits very different mobilities and changes considerably with clock origin. No assumption in this illustration is attributed to the prior Mac code. The read-only scale calculation requires only NumPy and SciPy.

The [source checks](lineage.csv) distinguish full-member checks, inventory checks and partial byte ranges. Raw CSV header hashes cover UTF-8 header text without the delimiter newline. No voltage samples from the candidate impedance record are used.
