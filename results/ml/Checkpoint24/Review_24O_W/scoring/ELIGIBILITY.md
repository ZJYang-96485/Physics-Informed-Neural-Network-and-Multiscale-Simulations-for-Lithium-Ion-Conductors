# P2 eligibility audit

**No second positive-electrode charge record qualified in these sources.** The registry check found one previously screened synthetic geometry and a second proposed identifier with no matching historical entry. This audit used only local metadata, prior methods, code and registries. It generated no geometry, opened no new target voltage or transport trace, and made no network requests.

## Electrode and protocol

The 24G and 24H source maps contain 306 and 141 entries. Title searches for GITT and galvanostatic intermittent titration gave 88 and 44 matches, with the same 12 distinct cathode titles in each map. They cover ordinary GITT, GITT with impedance measurements, and derived features, OCV and parameter records. Multiple DOI entries for one title provide no independent specimen count. In the 24E recalculation cache and 24M-I cache, the only file ending in `.parquet` was the existing 2327 charge record.

| Candidate | Decision from local evidence |
|---|---|
| Kuhn et al. v1.0.0, [15537295](https://zenodo.org/records/15537295), CC BY 4.0 | The 13-member inventory lists 2327 charge and 2321 discharge. The latter reverses the protocol and lacks proof of a different specimen. The raw 2327 export and its processed version share a measurement. |
| Kuhn [15537435](https://zenodo.org/records/15537435), [15496570](https://zenodo.org/records/15496570) | Derived OCV and model sources reuse data from the same branch. The earlier workflow audit identifies 2327 as an input. Exclude them from predictions and independent validation. |
| Kuhn [15537285](https://zenodo.org/records/15537285) GITT with EIS | The 24N audit inspected only the last 96,372 bytes of the 9,987,573-byte Parquet, plus separate workflows, raw headers and metadata. Sign handling differs, electrode independence is unresolved and Pause tags alone cannot establish that no AC perturbation occurred. No verified complete member was found in the checked caches. |
| Kim initial and aging workbooks, [short-pulse study](https://doi.org/10.17632/p5vbbytz3x.1), earlier 24J VTC6 and 25R traces | These are terminal-cell measurements. The 10 s pulse archive has additional reference-clock and preparation ambiguities documented by 24E. None isolates the positive-electrode potential against lithium under the target charge protocol. |
| [Xu optical data](https://doi.org/10.17863/CAM.89944), [Pandya archive](https://doi.org/10.17863/CAM.96940), [NMC111 microscopy](https://doi.org/10.1038/s41467-025-64068-9) | Earlier reviews describe optical contrast or spatial heterogeneity. No co-registered wet-area, grain-axis and lithium response on the 2327 specimen was established. The single-crystal relaxation series also lacks the paired grain-network intervention. |

A qualifying transfer record needs a specimen and harvesting ledger proving independence, electrode and lithium-reference identification, a complete checksum-verified time base with signed calibrated current, temperature, voltage, charge and pause commands, prehistory, interruption timing and confirmed impedance-free scoring windows. Reserve its outcomes until predictions and controls are locked. A physical assignment further requires active mass and geometry, starting lithium inventory, independently constrained equilibrium and kinetics, reference drift checks, indexed axes, wetting and registered spatial measurements. A terminal or optical series alone cannot supply those inputs.

## Synthetic parent history

**D57 was screened previously.** 24J lists 66 candidates D45–110. Its methods and issue script identify D57–110 as screened only, with no transport labels in that screen. The roster and geometry results cover D45–56. D57 appears at mechanism position seven, selected false, with no assigned challenge F orientation. 24K-B explicitly excludes it from a new test for prior screening. The 24M geometry ledger recomputes nine grains, random axes `020201022` and natural F axes `102021211` from seeds 24160057 and 24170057. Its cut fingerprint `6ba9e0a483fa69a87ac77b2649a7b6c452d7a8da55f1ae77890cab1853951d75` agrees with 24J and 24K-B. The earlier 24M training list uses 48 and 111–118, with tests on 119–124. No D57 transport solve was identified in these records. Retain the prespecified D57 as a second-parent sensitivity with prior geometry exposure.

**D240415 has no matching historical entry in the screen.** The proposed parent maps to center seed 24400415 and random-axis seed 24410415. An initial loose text match produced spurious D57 hits in checksum strings. Repeating with alphanumeric token boundaries gave five D57 files and zero D240415 files, including checks for the bare parent integer, prefixed name, arm suffixes and derived seeds. This supports an additional exploratory simulation if declared before generating its outputs. Its geometry was not generated here. Numeric identifiers alone cannot rule out duplicate discretized geometries, equivalent rotations, arrays with implicit IDs or unpublished use elsewhere. No synthetic parent increases the number of tested electrodes.

## Reproduction and sources

The read-only `eligibility.py --root <prior-run-parent> --prior <24N-review>` uses designated prior windows from 24E through 24N and a shallow list of subfolders. It checks selected manifests, methods, parent registries and scripts under 3 MiB. Job `sEligibilityTokens` checked 724 files with catalog SHA-256 `c455ca3f8104ca603b00145ad1564126c0d552f620984a602d2b7eb336e5bf60`. The catalog hashes sorted relative names followed by a space, content SHA-256 and LF. It excludes 24O, unpublished work, archive contents and general disk searches. This scope supports a local eligibility decision only.

Paths below use checkpoint keys from the script. MI denotes the Windows 24M-I cache and run, MW the Windows 24M study, and N the 24N review. The linked identifiers are from archived local records.

| Source | SHA-256 |
|---|---|
| `MI/cache/A.json` | `eba4e4baf75eabc4bc0532219055996a71a128e4d7143a20f8c09753ade1b849` |
| `MI/cache/B.json` | `8661ce08cd2869e82fff7229f47473b63b435a000b0a511524533a51b1b7e4cc` |
| `MI/cache/C.json` | `57a1abd25b3cd707c3cbab329ee85580ca326cdd6daee38e87c4094063a1e201` |
| `MI/cache/EAdditional_tests.md` | `1c44802870ae2f5a5f6db61aa9f2a959f8521a5c0bb412254a9e5979060a186a` |
| `MI/MI_W/sources.csv` | `25f4af99dd1bcf5c5cad77e41b3626229b74d0b6e21e7fc66d65906fd2264816` |
| `MI/MI_W/eligibility/members.csv` | `2dfc38f198aec2f4e7fc2d16c8146d749ccaae492d55b9afb7b6a3cf2c111091` |
| `N/electrode/lineage.csv` | `5915b252eb83760466b16ac54c675f5c0b637fe727a5d773efe6129e00a5a85e` |
| `N/electrode/lineage.md` | `21aff017eb9d72e256c7a53224e759dfb4b1d2669f095208cc6926676acda4d4` |
| `G/results/Source_screen.csv` | `ad9683aeace54abc1ca1af99b623c048e767b5ab360ba33b39502cd6a18b2320` |
| `H/results/Source_screen.csv` | `15e99f24b039df3832e29708a0864a5e9c3abd062691929f7098cd2aef23ddc7` |
| `J/reports/Measurements.md` | `1ce93deb356755e22a6f594c53be52cd5e81ea2258693b7a3c75e0f8972f0d49` |
| `J/reports/Methods.md` | `24da9804324fef5ea724b3d6a6c8796bea7f656493ee1664b96e4def74595e53` |
| `J/results/Candidates.csv` | `d40dd97126cd1ce3ccd685b3f85ac583e09ce890654a6e32a52a2ce00269b6d3` |
| `J/results/Geometry.csv` | `87190d1f2ab257c30a9bd89416f90a448d984862ea793b5e85ef9d154b3e1675` |
| `J/roster.csv` | `90fe51c0971683e83e2b1c416decf6b95561052596033f37e3e152989de8aed0` |
| `KB/results/exposure.csv` | `0a873df889f92b0c6049b027832c03c71948ee08725d01f369a95a62c1eaa617` |
| `LW/parent_decisions.csv` | `3303f36c25a1dcff1ea412ed5e31ff01e59ae6cdb9de2b8fc92517cd7eef55df` |
| `MW/history/geometry_lineage.csv` | `8be96945dd3a5db5c187fd821eec0ef1a6a893a342bab97c078d2a57061e1433` |
| `MW/history/screen.py` | `701bc63288d6dae0ec38e9149aaf6818292878f9b988f803067b82fd6d7cfe2f` |
| `MI/MI_W/history/input/fresh_lock.json` | `a4f6f9ce79fb541c1dd4c2fb9fddb3830c59b0c997e64af16db705845ced4874` |
| `MI/MI_W/scripts/kernel/shape.py` | `f8fcee1b6fdc32cfd7e6fd5f239a47a0e42a4009ab715916fb9492c252dfa9e3` |
| `N/exposure.csv` | `bb6b92ef5144cb6f406e4530af7138881739b0b7b20aff5f390aceecbcbff7dc` |
| `J/scripts/issue.py` | `45b9c894cc014b0b6ae0317d16cd89caa8973613e61b028f73ce97814823b4c6` |
