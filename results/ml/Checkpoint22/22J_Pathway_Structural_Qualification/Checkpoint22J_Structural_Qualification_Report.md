# Checkpoint 22J — Li₂MnSiO₄ pathway geometry and structural qualification

**Decision: all four pathways are qualified with limitations for further structural/DFT input preparation. None is ready for directional NEB or physical barrier interpretation.** All source identities, endpoint correspondence and canonical periodic vectors are verified independently. No current path is rejected as a duplicate or an inconsistent endpoint pair; no equilibrium, saddle, energy, force or kinetic evidence is manufactured.

| Decision category | Number of pathways |
|---|---:|
| Structurally qualified without outstanding limitations | 0 |
| Qualified with limitations | 4 |
| Not qualified | 0 |
| Insufficient information for geometric identity | 0 |

Definitions are frozen in [the scope file](qualification_scope.json). “Qualified with limitations” means useful, traceable geometric inputs exist, while unrelaxed structures and initializer-only paths prevent physical acceptance. Missing energetic evidence is listed separately from missing geometric identity. Start with the [executed review notebook](Checkpoint22J_Review.ipynb) and [readiness matrix](DFT_readiness_matrix.csv).

## 1. Preservation and source inspection

The starting HEAD is `0a15b69911153199280777998f621bcc91ad0c53`, with a clean working tree. The fresh [baseline](preservation_baseline.json) includes inherited and tracked CP18–22I artifacts, frozen models/datasets and ignored PP identities. Prior reports and notebook narratives were inspected without executing their training or simulation cells. All new outputs are isolated in CP22J; [preservation verification](preservation_verification.json) and [source hashes](source_provenance_manifest.csv) document the boundary.

Exact CP22I endpoint requests are recovered from their frozen hashes, then converted into eight [reviewable structure JSONs](structures/) without changing coordinates. The CP18 parent, G native/supercell mapping, CP18 linear and IDPP files, F six-orbit index and I accepted image clarification provide independent cross-checks. No formula-only correspondence or unmatched structures are substituted.

## 2. Exact identity and the original-plan discrepancy

| candidate_id   |   native_parent_target | parent_image   |   vacancy_FS_site | supercell_vacancy_image   |   hop_length_A |
|:---------------|-----------------------:|:---------------|------------------:|:--------------------------|---------------:|
| CP22I_P08      |                      2 | [0, 0, 0]      |                 8 | [0, 0, 0]                 |       3.176655 |
| CP22I_P16      |                      4 | [0, 0, 0]      |                16 | [0, 0, 0]                 |       4.463047 |
| CP22I_P18      |                      4 | [1, 0, 0]      |                18 | [0, 0, 0]                 |       4.463038 |
| CP22I_P25      |                      6 | [0, -1, 0]     |                25 | [0, -1, 0]                |       4.399257 |

All endpoints contain the same ordered 127 atoms, Li31Mn16Si16O64, in one common cell. Vacancy motion is 0→target, while the sole moving Li travels oppositely. CP18 stored the reverse convention: Li 0→target, vacancy target→0. CP22I exchanged the endpoints and preserved the same Li atom UID; an atom identity is not the identity of its currently occupied site. Species-aware site assignment independently recovers vacancy 0 initially and vacancy 8/16/18/25 finally.

The original 22I brief paired supercell target 18 with image (1,0,0). That translation is already embedded in site 18. Literal addition would give a 13.147476 Å edge instead of 4.463038 Å. The user explicitly approved parent 0→4 image (1,0,0) → supercell 0→18 image (0,0,0) during CP22I. CP22J verifies and preserves that resolution; it introduces no new correction. See [plan reconciliation](screening_plan_reconciliation.json), [fractional/Cartesian vectors](pathway_identity_geometry.csv) and [atom correspondence](atom_correspondence.csv). The proposal suffixes 00/01/02/03 map to source-cell orbit IDs SCF00/SCF02/SCF03/SCF05; those naming schemes are not interchangeable.

With row-vector cell convention and supercell matrix M=diag(2,2,1), Lₛ=M Lₚ and a supercell image nₛ lifts to parent image t_target−t_source+nₛM. Both bases reconstruct the same Cartesian vacancy vector; its negative matches the requested Li vector. This explicitly handles 0→25 crossing the b boundary as well as the clarified 0→18 edge.

## 3. Endpoint structural checks

| candidate_id   | endpoint   |   nearest_O_distance_A |   O_CN_2.5A |   O_CN_3.0A |   O_CN_3.5A |   four_O_CV |   four_O_angle_RMS_from_tetrahedron_deg |
|:---------------|:-----------|-----------------------:|------------:|------------:|------------:|------------:|----------------------------------------:|
| CP22I_P08      | initial    |               1.966885 |           4 |           4 |           6 |    0.011825 |                                2.339541 |
| CP22I_P08      | final      |               1.967164 |           4 |           4 |           6 |    0.011772 |                                2.345019 |
| CP22I_P16      | initial    |               1.967115 |           4 |           4 |           6 |    0.011741 |                                2.345484 |
| CP22I_P16      | final      |               1.967164 |           4 |           4 |           6 |    0.011772 |                                2.345019 |
| CP22I_P18      | initial    |               1.967115 |           4 |           4 |           6 |    0.011741 |                                2.345484 |
| CP22I_P18      | final      |               1.967164 |           4 |           4 |           6 |    0.011772 |                                2.345019 |
| CP22I_P25      | initial    |               1.967158 |           4 |           4 |           6 |    0.011776 |                                2.345309 |
| CP22I_P25      | final      |               1.967164 |           4 |           4 |           6 |    0.011772 |                                2.345019 |

Every endpoint has a minimum interatomic distance of approximately 1.653053 Å (Si–O) and nearest moving-Li–O distance about 1.967 Å. No coincident atoms are found. Nonmoving atoms agree with the pristine parent-derived site positions to source serialization precision, confirming that these vacancy configurations have **not** undergone defect relaxation. All moving Li have four O neighbors at 2.5 and 3.0 Å, and six at 3.5 Å; coordination therefore retains its stated cutoff.

The four-nearest-O radial CV is about 0.0117–0.0118, with six-angle RMS deviation about 2.34° from the ideal tetrahedral angle. These are descriptive geometric measures, not force convergence, oxidation states, equilibrium proof or bond assignments. Nearly identical endpoint shells do not imply equivalent migration edges.

## 4. Independent periodic and symmetry audit

A new periodic-image search uses a singular-value completeness bound rather than assuming fractional rounding is exact. If reduced fractions lie in [−1/2,1/2], every unsearched offset outside [−R,R]³ is at least σ_min(L)(R+1/2) away in Cartesian length. R is chosen so that this bound exceeds all initial candidates. Pair distances are independently compared with pymatgen's periodic distance implementation for all **64** endpoint/initializer structural images; maximum difference is **4.44e-15 Å**. The independent endpoint values agree with CP22I, so no corrected historical descriptor file is needed. See [PBC validation](periodic_distance_validation.csv) and [descriptor comparison](comparison_to_CP22I_endpoint_descriptors.csv).

Full-species symmetry operations use bijective Hungarian site correspondence and explicit integer image lifts, with no inherited orbit/topology routine. At the retained 0.01 Å convention, 32 operations reproduce all six source-cell orbits and all 320 directed 4.5 Å candidate edges. The four screened representatives are pairwise distinct, including reversal/symmetry checks, at every tested tolerance. 0→16 and 0→18 have nearly equal lengths but are not duplicate finite-cell geometric paths. Each candidate endpoint vacancy belongs to the same ideal site orbit at 0.01 Å; this does not certify relaxed/electronic basin or forward/reverse kinetic equivalence. Only 0→8 has its reverse in the same directed operation orbit at that convention.

**Additional limit:** operations increase from 4 at 0.0001/0.001 Å, to 8 at 0.003 Å, to 32 at 0.01 Å. Orbit sizes and expanded-network winding closure consequently change. This is numerical symmetry sensitivity of the unchanged coordinates, not evidence of a phase transition. [Pairwise path relations](pairwise_path_symmetry.csv), [site equivalence](endpoint_vacancy_site_symmetry.csv), [full operation/image mappings](full_species_symmetry_maps.json) and [tolerance/network sensitivity](symmetry_tolerance_network_sensitivity.csv) retain the details. Re-enumeration after an accepted relaxation is essential before physical event/rate reuse.

## 5. Available intermediates and potentially problematic contacts

| candidate_id   | trajectory_kind   |   minimum_Li_O_contact_A |   minimum_all_pair_distance_A |   maximum_nonmover_displacement_from_IS_A |
|:---------------|:------------------|-------------------------:|------------------------------:|------------------------------------------:|
| CP22I_P08      | linear            |                 1.263859 |                      1.263859 |                                  0.000000 |
| CP22I_P08      | IDPP_only         |                 1.724755 |                      1.595918 |                                  0.307309 |
| CP22I_P16      | linear            |                 1.492450 |                      1.492450 |                                  0.000000 |
| CP22I_P16      | IDPP_only         |                 1.897471 |                      1.557372 |                                  0.362856 |
| CP22I_P18      | linear            |                 1.556022 |                      1.556022 |                                  0.000000 |
| CP22I_P18      | IDPP_only         |                 1.939039 |                      1.586027 |                                  0.368829 |
| CP22I_P25      | linear            |                 1.638924 |                      1.638924 |                                  0.000000 |
| CP22I_P25      | IDPP_only         |                 1.938283 |                      1.586667 |                                  0.361478 |

There are seven existing linear and seven existing IDPP-only images per path, with five interior configurations in each. The stored order is reversed solely to align with the CP22I vacancy direction. Common cells, atom ordering, endpoint agreement and the accumulated moving-Li image displacement are checked throughout. No new intermediate is interpolated or optimized.

Linear images compress moving-Li–O contacts to about 1.264–1.639 Å, versus about 1.967 Å at the endpoints. The existing IDPP configurations increase those contacts to about 1.725–1.939 Å, but other atoms move by up to about 0.307–0.369 Å and the minimum overall contacts become Si–O, about 1.557–1.596 Å. Both the moving-ion neighborhood and framework therefore need future physical review. No universal rejection bond length or barrier is inferred from these distances. The [concern registry](structural_concern_registry.csv) separates short contacts, surrogate distortions, unrelaxed endpoints and symmetry limits.

The inspected files contain no electronic energies or DFT force arrays. IDPP's historical surrogate stopping metric is not DFT force convergence. No transition-state structure or highest-electronic-energy image is established for these four missing orbits; a geometric midpoint cannot supply it. The two archived DFT reference paths belong to different orbits and are not substitutes. See [image-by-image diagnostics](existing_image_geometry.csv), [trajectory qualification](existing_trajectory_geometry.csv) and [availability](intermediate_structure_availability.csv).

## 6. DFT priorities under the two retained assumptions

| candidate_id   | assumption                    |   base_winding_rank |   after_winding_rank |   base_components |   after_components |
|:---------------|:------------------------------|--------------------:|---------------------:|------------------:|-------------------:|
| CP22I_P08      | exact_archived_only           |                   0 |                    0 |                30 |                 14 |
| CP22I_P08      | archived_orbits_geometry_only |                   2 |                    2 |                 2 |                  2 |
| CP22I_P16      | exact_archived_only           |                   0 |                    2 |                30 |                  6 |
| CP22I_P16      | archived_orbits_geometry_only |                   2 |                    2 |                 2 |                  2 |
| CP22I_P18      | exact_archived_only           |                   0 |                    2 |                30 |                  6 |
| CP22I_P18      | archived_orbits_geometry_only |                   2 |                    2 |                 2 |                  2 |
| CP22I_P25      | exact_archived_only           |                   0 |                    1 |                30 |                  6 |
| CP22I_P25      | archived_orbits_geometry_only |                   2 |                    3 |                 2 |                  1 |

Under **exact-reference coverage**, 0→16 and 0→18 remain the shared highest tier: their ideal candidate-orbit additions raise rank 0 to 2 relative to the four literal archived directed events. Structure does not resolve this pair. CP22I's tiny model-disagreement tie-break is preserved as history, not used as a structural ordering.

Under **geometric archived-orbit expansion**, 0→25 remains the leading missing link at 0.01 Å: it joins two components and raises rank 2 to 3. No structural integrity failure changes either registered tier. However, these priorities are conditional on their symmetry-expansion assumptions. The third-direction closure is not reproduced across all tighter tolerances, and even the primary scenario assumes ideal expansion of the new candidate orbit. Integer winding rank is checked exactly, but no physical rates, energies or symmetry transfers are accepted. The full unweighted geometric graph is not a qualified kinetic network.

The [ranked investigations](ranked_investigations.csv) preserve both scenarios independently: top pair → 0→25 → short 0→8 for exact references; 0→25 → the paired long paths → short 0→8 for ideal orbit closure. No lowest-ML-range selection, new model result or relative runtime estimate is introduced.

## 7. Readiness and next investigation

| candidate_id   | structural_qualification_status   | geometric_input_preparation_possible   | independent_DFT_stable_endpoints_available   | transition_state_available   | directional_NEB_ready   |
|:---------------|:----------------------------------|:---------------------------------------|:---------------------------------------------|:-----------------------------|:------------------------|
| CP22I_P08      | Qualified with limitations        | True                                   | False                                        | False                        | False                   |
| CP22I_P16      | Qualified with limitations        | True                                   | False                                        | False                        | False                   |
| CP22I_P18      | Qualified with limitations        | True                                   | False                                        | False                        | False                   |
| CP22I_P25      | Qualified with limitations        | True                                   | False                                        | False                        | False                   |

All four are meaningful, independent geometric candidate edges and suitable for further **input preparation with limitations**. Reliable directional barriers require accepted common-cell defect minima, endpoint energies/forces, consistent electronic/magnetic/polaron branches and an accepted saddle/path. Current endpoints alone do not supply these quantities. CP22H's archived QE/build qualification remains pending; no WSL2 probe, installation, configuration or physical job occurs here.

The next scientific investigation is to qualify the parent/electronic cohort, then independently establish the intended vacancy basins in one common accepted cell after separate authorization. Track occupancy, force convergence, local distortions and electronic states; rebuild atom/image/symmetry maps if relaxation changes them. Only then propose directional NEB and compatible reverse barriers. No phonon, mobility, conductivity or synthesis-stability label is generated in this checkpoint.

All changes are documented in the new executed notebook and full [source/artifact manifests](artifact_provenance_manifest.csv). [Tests](verification_tests.json) and [actual work time](execution_summary.json) record the scope. Previous frozen checkpoints remain unchanged. **Stop for review.**
