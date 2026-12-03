# Checkpoint 22H — Full pseudopotential qualification and pending WSL verification

**CONDITIONAL — source/PP and QE protocol preparation is completed; actual WSL2 environment verification is pending. No physical calculation is authorized.** The user postponed the diagnostic until tomorrow and requested that independent qualification continue. The [collector](collect_wsl_diagnostics.py), [return instructions](WSL_DIAGNOSTIC_INSTRUCTIONS.md) and [JSON importer](integrate_wsl_diagnostics.py) are ready. No remote connection, credential inspection, installation, SCF, atomic test, relaxation, NEB, phonon, MD/KMC, ML fit, commit or push was performed.

The actual starting HEAD is `c8c66c221e7d1bf73083330ddaf0e2f746a0745d`, with a clean worktree. CP17–22G remain unchanged. All new files are confined to CP22H; full UPFs are in its **ignored local cache**, with exact paths and full SHA256s in the [identity registry](full_PP_identity_registry.csv). No payload is staged or tracked.

**New source findings:** all four CP22G candidates now have complete identities and static radial/orbital/beta/augmentation audits. Fourteen complete file instances cover five full-set policies. Two same-name Si/O files from today's official QE server fail the published SSSP checksums. The exact canonical copies were recovered from a streamed SSSP 1.3.0 archive; its complete checksum and the retained individual-member checksums pass. Neither the full archive nor unrelated member payloads were retained. No source record was relabeled as equivalent from its filename.

The [author's PSLibrary recommendations](https://dalcorso.github.io/pslibrary/PP_list.html) favor Li-sl and Si-nl variants and retain Mn0.3.1; they explicitly warn about Mn1.0.0 magnetic moments in MnSi. The new author-suggested all-PAW set is a defensible alternative to the original high-cutoff set. [SSSP 1.3.0](https://archive.materialscloud.org/records/rcyfm-68h65) efficiency and precision use identical exact Li/Mn/Si/O files here, with different recommendations; they are not two independent PP validation datasets.

| set_id               |   maximum_wfc_Ry |   maximum_rho_Ry |   parent32_electrons |   pristine128_electrons |   defect127_electrons |
|:---------------------|-----------------:|-----------------:|---------------------:|------------------------:|----------------------:|
| PSL_original         |         102.512  |          410.047 |                  196 |                     784 |                   781 |
| PSL_author_suggested |          49.6807 |          324.738 |                  196 |                     784 |                   781 |
| SSSP130_efficiency   |          65      |          780     |                  196 |                     784 |                   781 |
| SSSP130_precision    |          90      |         1080     |                  196 |                     784 |                   781 |
| GBRV_PBE             |          65      |          780     |                  196 |                     784 |                   781 |

SSSP efficiency is the **best-supported primary candidate for later review**, because its exact files are linked to curated published validation. It is not selected merely for a low cutoff: 65/780 Ry lowers wavefunction cost relative to the original 102.5/410 policy but increases density-grid scale by about 2.62. The fully scalar-relativistic author-suggested PAW set remains an alternative cohort. Hardware practicality, oxide/+U transferability and numerical convergence remain untested; the proposal can be revised with explicit versioning after actual resource evidence.

Both candidate Mn files contain nonzero 3d atomic wavefunctions, l=2 beta projectors, and 3s/3p semicore states. This meets static prerequisites for an `ortho-atomic` proposal, not an actual QE/GPU force test. PBE control, Ueff 3 and 5 eV remain sensitivity cases. No VASP/QE U equivalence, ground-state proof, exact per-file ghost-free certificate or Li2MnSiO4 convergence is claimed.

The [frozen proposal](frozen_protocol_proposal.json) includes the exact four-file hashes, electron counts, dual cutoffs, spin aliases, meshes, SCF/smearing proposals and unchanged CP22G numerical acceptance. Actual binary/version/build, GPU/host memory, MPI, storage and execution approval remain pending. Neither the 32-atom benchmark nor 127-atom feasibility is qualified for execution tonight.

Review the [executed notebook](Checkpoint22H_Review.ipynb), eight reports,[source evidence](PP_validation_evidence_registry.csv),[tests](verification_tests.json),[preservation verification](preservation_verification.json) and [actual elapsed record](execution_summary.json). Stop for review. Tomorrow ingest the full WSL JSON and assess whether a bounded 32-atom benchmark can be requested; the importer cannot authorize it.
