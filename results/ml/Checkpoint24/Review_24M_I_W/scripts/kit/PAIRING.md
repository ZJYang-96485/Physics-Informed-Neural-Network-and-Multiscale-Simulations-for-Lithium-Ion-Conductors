# 24M-I | Common physical conditions and exchange protocol

Run both assignments independently for at most 15 elapsed hours per device. This specification governs the integration run. The separation instructions in the older 24M-W and 24M-M prompts have expired. Read the published, pinned Windows packet on both machines now. Keep the v1 schema, sign and original tests intact. Keep new analyses outside all old packets. No overnight transfer or service between computers is assumed.

## 1. Reproducible starting point

Use a fresh working copy of this kit. Place your output in a new sibling run folder. Check local project instructions. Read the solver and scripts before execution. Record the clean or dirty status, HEAD, dependencies, machine, clock, disk, input hashes, new file list and scientific decisions. Preserve local edits. The [repository](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors) is the same on both devices. Locate existing clones by remote, without a full-disk scan.

| Prior record | Exact Git commit | What we have |
| --- | --- | --- |
| review/checkpoint-24m-w | 1755a13b3e46833e2b02b70e9df20db31e96c8a4 | W_to_I, four development particles, solver and test tables |
| review/checkpoint-24m-m | ae315587dfedc878ba1c3863c8db35e552f186fb | Aggregate tables and figures. Recover the Mac executable locally. |
| 24E measured export | 4b856e8d9058ccc9d4c4c560007df656586cfbae | Exposed historical traces, calibration and diagnostic evidence |

Use a local Python 3.10+ interpreter. Substitute its actual command for python. Run from the copied kit directory. The supplied startup tools use only the standard library. Scientific solvers need their own recorded environments.

~~~sh
python -B shared/verify.py
python -B inputs.py
python -B shared/packets.py check W W_to_I
python -B pilot.py --out common_run
python -B pair.py common_run
~~~

The importer verifies 13 files from source_ledger.csv. For a local clone holding the commits use `python -B inputs.py --repo "PATH_TO_CLONE"` instead of the network step. Another option is `--cache "PATH_TO_SHORT_NAME_FILES"`. A GitHub connection or a read-only export of individual blobs can populate that cache. Do not replace a mismatch with a branch tip. For a partial outage, use `--only-w` with the appropriate source and add `--skip-historical` to pilot.py and targets.py. The exact W archive is sufficient for the shared numerical work. Verify shared/MANIFEST.sha256 and retain raw bytes across OS line endings. Do not run imported code until reviewed. If a dependency is unavailable, keep independent work going and label the missing result.

## 2. Exact common cases

Use the four D48FB, D48FO, D48RB and D48RO particles from the sealed W archive. F/R are texture labels. B/O are the same void with blocked or fully accessible walls. These four arms use one exposed 32³ simulated parent. The separate six-parent 24³ study has different evidence. Neither a sphere nor the best arm can stand in for a measured texture assignment.

The kit's pilot.py is the reference. Implement your own side of the interface before checking its results. Use the exact header and row order from shared/bridge.py and pilot.py. Never copy expected results into the independent test.

- One artificial depth named mid, represented active solid volume 6.0e−7 m³, equilibrium c₀ = 0.7949617296261753 × 63104 mol/m³, seven zero memory states. Use 298.15 K and 450 contiguous 2 s intervals. No physical MJ1 loading is implied.
- Let a = wetted area / particle solid volume, k = −4000 d(c̄/cmax)/dt, j = k cmax F/(4000 a), I = j a Vsolid. Use F = 96485.33212 C/mol. Carry seven unnormalized nonnegative weights, τ = 4000 τ* seconds, r = a j/F. Advance c̄ by −r Δt and zᵢ by (4000 bᵢ r − zᵢ)(1 − exp(−Δt/τᵢ)). The wet solid trace is cₛ = c̄ − Σzᵢ.
- **Pulse25** uses k = 0.64 to 120 s, zero to 240 s, 0.32 to 480 s, then 0.48(720 − t)/240 to 720 s and zero to 900 s. Sample the ramp at interval midpoints. Leave V blank. Each arm extracts 0.0528 of the concentration scale and delivers 0.0535797715033 Ah. The exact equality is imposed by the current.
- **Loop25** uses k = 0.32 until the trial endpoint exceeds 4.2 V under the artificial law V = 4.03 + 2.5(c₀ − cₛ)/63104 + 0.20 I in SI. Solve inside [0, 0.32] for k at 4.2 V on each limited interval, then commit once. The whole interval is CV in that case. First CV interval ends are 420, 454, 366 and 432 s in FB, FO, RB and RO order. This law tests numerical feedback only. Keep it out of all experimental predictions.
- Check one unchanged reference and one independently computed copy. Test sign, time gaps, duplicated ticks, missing depths, swapped particles, invalid T, bounds, rest, failed roots and a halved step. Check the old two-depth fixture separately. A software pass does not qualify the direct fields.

## 3. Physical boundary and experimental eligibility

At each cathode depth, positive charging removes Li. Use outward molar flux **J** and Iₚ = F ∫ **J**·**n** dA = −F Vₚ d c̄/dt. An internal grain-boundary current cancels between neighboring grains. Include any genuine interfacial storage in the inventory explicitly. j = Iₚ/Awet and Iₗ = a j Vsolid,ₗ. The sum of represented Faradaic currents plus separately modeled side or capacitive currents must close to terminal current. Account once for the two coating faces, active fraction, area, populations and depth weights. Report the one-layer approximation if used.

Compute positive electrode OCP and reaction kinetics from the solid-side state and local electrolyte. Never convert |J|, a hotspot or RMS flux directly into volts. Reconcile the particle boundary law and cell kinetic law to avoid two copies of a film drop. Quantify the difference between averaging a nonlinear reaction over surface facets and applying it at the mean. Use the mechanistic cell model for voltage, negative electrode, electrolyte, contacts, heat and the CC–CV controller. A prescribed-current voltage replay and a free-running charge forecast answer different questions.

### Mandatory screen, before fitting

For each case and arm record first failing time and signed margin for every available check. Preserve unknowns. Check the whole path and prefix, including every depth and the initial 3D state.

1. Verify chemistry, stoichiometry endpoints, capacity basis, loading, porosity, area convention, current sign, protocol, reference electrode, cutoffs, initial rest and prior forcing, thermal boundary and measurement clocks. Match actual units. Cell SOC is distinct from positive-electrode lithium fraction.
2. D48 v1 has D₀ = 4e−15 m²/s, L = 4 µm, 298.15 K only, positive extraction or rest, maximum 900 s, Δt ≤ 10 s, known uniform equilibrium and the particle-specific j and c̄ ranges. Check provenance in addition to the evaluator. Fractional removal 0.0734 was covered in calibration and 0.0894 was reached on a previous test. Novel histories need their own direct check. No reset at 240 s, arbitrary memory, clipping, scaling, forced room temperature or arm-dependent volume.
3. Compare measured or predicted demand to both Imax = Σ a jmax Vsolid and Qmax = Σ F Vsolid (c₀ − cmin)/3600. These are necessary tests. For the illustrative J3 prior the screen should reproduce roughly 5.11 A and 0.635 Ah. The historical 3C export needs about 15.72 cm³ active material on average under v1 over 900 s. Validate each geometry source independently. A physical extension requires new coefficients, a distinct material ID, a temperature and state law, new direct reference and separate versioned code and validation. Never edit a v1 range to admit a trace.
4. Use the following priority order before observing prediction errors. First consider A, a harvested MJ1 cathode pulse in charge followed by relaxation. Then consider independently documented lower-rate experiments and E. D and the 24E export remain historical diagnostics. Use the full 3C traces for a support and error audit even if all D48 matches fail. If no support exists, export the required range by depth and the missing evidence, run the numerical pilots and keep the full-cell comparison conditional.

### Deterministic experimental candidate

Use A version 1.0.0 from the reading guide. Record dataset and member checksums, units and specimen identity. Sort original Parquet member paths lexicographically and each documented specimen's charge pulses chronologically. Assign IDs GITT0001, GITT0002, … across the ordered charge pulses **before** exclusions. Define a pulse from documented nonzero extraction onset through the following uninterrupted rest. Split at reversals. Reject clock or sign ambiguity, undocumented equilibrium or thermal assumptions for strict matching. Preserve the full native record. A shorter declared observation window can assess a specific transient only. It cannot remove incompatible prehistory or qualify a longer test.

Choose the first compatible complete pulse per specimen by metadata, support and forcing, without looking at voltage fit. Retain the earliest complete but incompatible pulse as a documented failed test if none qualify. On Windows extract only metadata and imposed drive for new experimental candidates. On Mac keep reserved outcomes separate. A related OCV fit can leak the same pulse. Mark all related or pre-exposed results as development. For a verified held full cell use only its protocol and allowed 0–240 s prefix to generate a forecast. Future measured T, I, V, Q, switch time and end-of-run summaries are private until predictions are fixed.

## 4. Morning exchange

Write MI_W on Windows and MI_M on Mac. Use the shared poster story as the standing editorial policy. No routine figures are required. Use distinct dated parent folders. Both contain run.json, PLAN.md, DECISION.md, sources.csv, exclusions.csv, support.csv, checks.csv, POSTER_DECISION.md, the current claim register, scripts/, REPLAY.md, pilot/ and a SHA256SUMS manifest covering everything except itself. Use portable relative paths, full-precision SI, UTF-8 LF and no credentials, sealed outcomes, raw licensed records or virtual environments.

- pilot/{Pulse25,Loop25}/{D48FB,D48FO,D48RB,D48RO}/ contains initial.csv, drive.csv, response.csv and cell.csv in pilot.py format. Include every case. Store direct outputs or actual physical forecasts separately. When independent implementation failed, flag the failure and label any saved reference copy.
- Generate proposals in the new packet with `python -B targets.py MI_W --extra proposals.json` or the MI_M equivalent, once. Omit --extra when there are none. It creates targets.csv and conditions/ including 12 exposed target definitions when available. Each extra list member has condition, proposed_tier and reason. See targets.py for exact required keys. Use nonempty strings and “unknown” when necessary. For A use source_version 15537295-v1.0.0, source_sha256 of the original Parquet member, specimen_id from the original metadata, segment_id equal to the assigned GITT ID, observable cathode_vs_Li and branch charge. Record the evidence for each field separately.
- Canonicalize physical numbers as SI strings with 12 significant digits via format(value, '.12g'). For a common imposed single-electrode drive use UTF-8 LF CSV with header t0_s,t1_s,I_A and interval means in the same format. Hash those exact bytes for drive_sha256. For future current generated by the cell controller use “predicted” and link the frozen drive hash in a separate ledger. A missing material, volume, state or waveform blocks a physical match even when strings agree.
- Write cases/ID/PARTICLE/ for each actual replay or forecast. Include case.json with the full physical conditions, eligibility, origin, source and parameter hashes, assumption flags and reference type. Use v1 headers for initial.csv, drive.csv and response.csv. Keep common depth labels and exact interval keys. Windows adds direct.csv and support.json. Mac adds cell.csv in the production schema from shared/24M-I.md, plus interval currents, thermal and controller logs. New models use a documented versioned subfolder. No silent fallback.
- Package a runnable script for the other side, a clean offline replay of the shared pilot and at least one independent scientific result. Record sha256 of the final archive externally. Run both sides locally if both packets already exist. Otherwise report joint replay pending and finish without waiting.

After both packets are available in the same working directory as the restored kit, verify their individual manifests first. Then run the following.

~~~sh
python -B pair.py MI_W/pilot MI_M/pilot --targets
~~~

This checks the two sets of numerical rows against each other and the reference and lists common input definitions. Human review is required for physical equivalence. For each mutually eligible case the Windows replay must consume the **actual Mac local current history** with identical initial conditions. Recompute the reduced trace from those drives, compare with direct 3D and propagate discrepancies into the Mac cell outputs. This one-way replay validates the particle approximation along that trajectory. Only a re-solved controller or verified feedback bound can assess the resulting change in taper and added charge. Keep new joint outputs separate from the two sealed originals.

## 5. Decision language

Report separate decisions for numerical compatibility, aggregate lag, local field, electrode relaxation, historical full-cell forecasts, independent full-cell transfer and registered microstructure attribution. Label unknown, unsupported, excluded and failed cases explicitly. Attach a claim to the highest demonstrated level only. For a causal spatial test require assigned orientation and observed wall access on the same specimen, synchronized electrochemistry, temperature and calibrated spatial lithium data. Full-cell voltage alone cannot validate local vectors.

Maintain the original 10% to 80% SOC in 900 s goal as a feasibility constraint. The distinct 5.1532 Ah design reference needs 3.60724 Ah or 14.429 A average even with unit coulombic efficiency. At 10 A its ideal ceiling is 58.51%. Keep this separate from the approximately 3.5 Ah MJ1 and from the artificial pilot. Use measured or documented capacity per test cell. No automated battery operation, change to charger settings, ranking of five microstructures, Bayesian design optimization or claim of a validated fast-charge design.
