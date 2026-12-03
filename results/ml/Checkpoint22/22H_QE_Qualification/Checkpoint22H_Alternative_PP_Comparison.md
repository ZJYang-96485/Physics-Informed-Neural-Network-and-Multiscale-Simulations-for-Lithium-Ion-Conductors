# Checkpoint 22H — Five coherent policy comparisons

**Recommend the exact SSSP 1.3.0 PBE efficiency quartet as the primary later-review candidate, with the author-suggested PSLibrary all-PAW quartet as an alternative. Neither is approved.** This recommendation prioritizes reproducible published identity and curated validation while retaining a resource tradeoff and a same-family comparator. It is not a selection of independent soft files or a claim of best oxide accuracy.

| set_id               |   maximum_wfc_Ry |   maximum_rho_Ry |   parent32_electrons |   pristine128_electrons |   defect127_electrons |
|:---------------------|-----------------:|-----------------:|---------------------:|------------------------:|----------------------:|
| PSL_original         |         102.512  |          410.047 |                  196 |                     784 |                   781 |
| PSL_author_suggested |          49.6807 |          324.738 |                  196 |                     784 |                   781 |
| SSSP130_efficiency   |          65      |          780     |                  196 |                     784 |                   781 |
| SSSP130_precision    |          90      |         1080     |                  196 |                     784 |                   781 |
| GBRV_PBE             |          65      |          780     |                  196 |                     784 |                   781 |

The original PSLibrary quartet is preserved as a source baseline. The author-suggested quartet replaces Li-s with Li-sl and Si-n with Si-nl, while retaining the recommended Mn0.3.1 and O1.0.0. Its max header values are about 49.68/324.74 Ry. Those are still atomic/header recommendations, not observed solid-state convergence. The author's explicit selection guidance supports the combination; lower cost alone does not establish transferability.

SSSP efficiency and precision contain **the same exact four files** in this comparison: GBRV Li1.4/Mn1.5, PSLibrary Si ultrasoft1.0.0 and O PAW0.1. Their exact MD5s were matched, including canonical recovery of the two same-name mismatches. Published recommendations give 65/780 and 90/1080 Ry respectively. A mixed PAW/ultrasoft combination is intentional within the published curated set; functional and relativistic details remain explicit. The retained record pins version1.3.0 and is not presented as an audit of every newer portal release.

The complete GBRV PBE quartet provides an independently documented ultrasoft-family comparator. Author notes describe a nominal 40/200 Ry high-throughput target with exceptions and later updates. The exact Mn1.5 file's SSSP recommendations are stricter. The table uses a **proposed conservative review floor 65/780**, not a fictitious nonzero legacy header or a validated monofamily oxide setting. Its Li/Si/O requirements still need material convergence.

The [member table](coherent_PP_set_members.csv) contains element-by-element hashes, ZVAL, relativity, cutoffs and evidence scope. Five policy rows represent four unique PP identity quartets; cutoff-policy changes are not extra independent PP validation. Do not compare absolute total energies across quartets or adopt a fallback without a new protocol identity and U assessment. Hardware/build verification and a future approved timing/convergence study must determine practicality before 127-atom work. No set is selected merely for the lowest cutoff or a generic precision label.
