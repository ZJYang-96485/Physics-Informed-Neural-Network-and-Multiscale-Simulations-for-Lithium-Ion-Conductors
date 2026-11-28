# Checkpoint 10 — Descriptor Integrity and DFT–UMA Linkage Audit

## Decision

The Checkpoint 9 descriptor values used for the five-path pilot remain valid after an exact triclinic minimum-image audit. The original rounding rule fails for some non-nearest atom pairs, but it does not change any reported hop distance, nearest-anion distance, endpoint coordination number, or highest-energy-image coordination number. No corrected descriptor CSV was needed.

None of the five UMA paths can be linked to the existing 284-record DFT inventory. They provide mechanistic examples but **zero direct DFT training-data expansion**. UMA and DFT barrier labels remain separate.

## 1. Periodic-distance integrity

### Method

For fractional displacement \(\Delta f\) and lattice matrix \(L\), the robust implementation minimizes

\[
d=\min_{n\in\mathbb{Z}^3}\lVert(\Delta f-n)L\rVert_2.
\]

The rounded fractional image supplies an initial upper bound \(r\). If \(\sigma_{min}\) is the smallest singular value of \(L\), every better integer image must satisfy \(\lVert\Delta f-n\rVert_2\le r/\sigma_{min}\). The script exhaustively enumerates that finite set. This makes the search exact for the supplied lattice and coordinates rather than relying on a fixed image cube.

All atom-pair distances were compared in all 35 images: 302,421 comparisons. The simple fractional-rounding result differs by more than \(10^{-9}\) Å for 44,711 pairs. Those differences occur for longer/nonlocal pairs in three paths and confirm the concern about triclinic cells.

| ICSD/path | Pair-distance maximum difference (Å) | Hop change (Å) | Nearest-anion maximum change (Å) | Endpoint CN changed? | Highest-image CN changed? |
|---|---:|---:|---:|---|---|
| 39648/19 | 5.286204 | 0.000000 | 0.000000 | No | No |
| 73276/6 | 0.000000 | 0.000000 | 0.000000 | No | No |
| 59023/13 | 5.670029 | 0.000000 | 0.000000 | No | No |
| 260875/22 | 4.264982 | 0.000000 | 0.000000 | No | No |
| 45802/52 | 0.000000 | 0.000000 | 0.000000 | No | No |

The migrating-ion identity is unchanged for all paths. Coordination counts and species memberships are unchanged at both endpoints and at the actual highest-energy image. Minimum mobile-ion–framework distances and all total, anion, cation, and species-specific relaxed-image contraction terms also change by 0.0 Å. Thus, every Checkpoint 9 descriptor derived from periodic pair distances is independently reproduced by the robust search.

### Voronoi validation

Voronoi geometry was checked separately because it does not call the Checkpoint 9 pair-distance function. Each mobile-ion Voronoi cell from the original 3×3×3 periodic replication was recomputed with a 5×5×5 replication for all 35 images. The maximum path-level volume difference is \(2.49\times10^{-14}\) Å³, numerical roundoff only. All target regions are bounded, and the minimum/highest-image Voronoi values remain unchanged.

The Checkpoint 9 source file and CSV were preserved. The new script contains the robust distance method; no corrected descriptor output was created because no reported descriptor changed.

## 2. Pre-feature availability audit

The `pre_` prefix means **available before the barrier target calculation**, not necessarily available from an arbitrary equilibrium crystal structure alone.

| Feature | Required structure | Endpoints required? | Relaxation required? | UMA required? | Available for a new candidate before NEB? | Equilibrium-structure-only? |
|---|---|---|---|---|---|---|
| `pre_initial_position_frac` | Structure containing the selected initial mobile-ion site | Initial site must be identified | A consistently relaxed equilibrium/defect structure is required to reproduce this value | No | Yes, after selecting a site | No; a site identity is also required |
| `pre_final_position_frac` | Structure/lattice containing the proposed final site | Yes | Same structural state as the initial endpoint | No | Yes, after endpoint enumeration | No |
| `pre_hop_distance_A` | Lattice plus both endpoint coordinates | Yes, both | Relaxation is not mathematically required, but a relaxed, fidelity-consistent structure is needed for a comparable physical descriptor | No | Yes | No |
| `pre_initial_coordination_number_radial_gap` | Initial endpoint structure and selected mobile ion | Initial site | Yes for the reported relaxed geometry | No | Yes | Only after the relevant mobile-ion site is identified |
| `pre_final_coordination_number_radial_gap` | Final endpoint structure and selected mobile ion | Final site | Yes for the reported relaxed geometry | No | Yes | No |
| `pre_coordination_number_difference` | Both endpoint coordination values | Yes, both | Yes for the reported geometry | No | Yes | No |
| `pre_initial_coordination_environment` | Initial endpoint structure, atom identities, selected mobile ion | Initial site | Yes for the reported geometry | No | Yes | Only after site selection |
| `pre_final_coordination_environment` | Final endpoint structure, atom identities, selected mobile ion | Final site | Yes for the reported geometry | No | Yes | No |

Therefore, these are candidate-ready **pre-target path descriptors** once a migration graph or endpoint-enumeration procedure exists. They are not all bulk equilibrium-structure descriptors. Only initial-site coordination/environment can be obtained from one equilibrium structure without identifying a second endpoint, and even those require choosing which mobile-ion site is being described.

## 3. UMA–DFT cross-reference

The audit compares each UMA record with all 284 DFT records using exact parsed composition, normalized whole composition, normalized host composition after removing Li/Na, and mobile-ion identity. It then checks whether shared structure/path identifiers are available.

| UMA ICSD/path | Formula | Ion | Exact formula matches | Normalized host matches | Classification |
|---|---|---|---:|---:|---|
| 39648/19 | LiTaSiO5 | Li | 0 | 0 | 4. No match |
| 73276/6 | Li2MgBr4 | Li | 0 | 0 | 4. No match |
| 59023/13 | Na2ZnSnS4 | Na | 0 | 0 | 4. No match |
| 260875/22 | Na3TaF8 | Na | 0 | 0 | 4. No match |
| 45802/52 | NaNbWO6 | Na | 0 | 0 | 4. No match |

The DFT CSV has 175 Li and 109 Na paths, but it contains no ICSD ID, Materials Project ID, CIF/structure ID, endpoint coordinates, or native migration-path identifier. Its `source_record_id`, `system_name`, and `framework_key` do not cross-reference the UMA ICSD/path keys. No exact or normalized composition candidate exists in this case, so structure, endpoints, and paths cannot be compared further.

The permitted linkage classes were applied conservatively:

1. Exact structure and path match: 0.
2. Potential structure match requiring verification: 0.
3. Composition-only match: 0.
4. No match: 5.

Formula similarity alone would not have established a record-level link even if a candidate had been found.

## 4. Descriptor transferability to the DFT inventory

The DFT inventory has complete `hop_length_A`, cell volume, mobile-ion count, nominal number density, atomic fraction, composition, mobile ion, and framework key fields for all 284 rows. It does not contain the atomic structures or endpoint coordinates needed to reproduce the Checkpoint 9 local descriptors.

| Descriptor block | Present applicability to 284 DFT paths | Additional requirement | UMA calculation required? | Recommendation |
|---|---|---|---|---|
| Mobile-ion identity/composition | Directly available | None | No | Retain as baseline features |
| Existing `hop_length_A` | Directly available as a source field | Verify its source definition before claiming equivalence to the robust endpoint distance | No | Usable with definition caveat |
| Checkpoint 9 endpoint coordinates | Not available | Matched DFT endpoint structures | No | Do not impute |
| Endpoint CN/environment/difference | Not available | Initial/final structures, atom mapping, and consistent relaxation | No | Compute only after structures are recovered |
| Path minimum anion distance/CN/Voronoi volume | Not available | Full matched pathway images | Yes, if UMA is chosen as the low-fidelity pathway generator | Exclude from current DFT baseline |
| Relaxed-image contraction | Not available | Full matched pathway and species mapping | Yes for an UMA→DFT workflow | Exclude until paired paths exist |
| Published UMA post-target descriptors | Unsuitable | Same UMA target pathway | Already target-derived | Never use for predicting the same UMA barrier |

The five UMA trajectories do not add DFT labels, independent frameworks, or verified UMA–DFT pairs. Their useful role is limited to descriptor-method validation and examples of what could be calculated after recovering DFT structures/endpoints. A future multi-fidelity dataset would need explicit structure and path correspondence before UMA descriptors could predict DFT barriers.

## 5. Repository review support

`.gitignore` now keeps the lightweight audit evidence reviewable: Checkpoint reports/scripts/CSVs, the DFT inventory used here, Figshare metadata, the manifest, and the 35 selected structures. Full ZIP source bundles remain ignored so a large archive is not committed accidentally. Credentials, environments, caches, and the original source data remain protected or unchanged.

## Completion checks

- All 35 images and 302,421 pair distances audited.
- Hop, nearest-anion/framework, endpoint/highest-image coordination, species environments, and contraction descriptors independently validated.
- Voronoi replication checked separately for all images.
- Five UMA paths compared with all 284 DFT records.
- Five records classified as `4. No match`; direct training expansion = false.
- No source dataset or Checkpoint 9 output modified.
- No model trained and no new data downloaded.
