# Checkpoint22B — Scientific decision and22C handoff

**GO:** retain the bounded normalized pore-transport feasibility result and the validated scale-specific numerical tools. **NO-GO:** representative electrode material coefficients,real-material charge mobility,calibrated grain/particle predictions or PFM evolution with the current inputs. Stop at22B;no22C campaign is launched.

## Answers to the ten scientific questions

1. **Defensible pore factor?** Yes,for explicitly defined finite source ROIs with calibrated voxels,verified phase masks,unit-normalized intrinsic pore coefficient and declared reservoir/side BC. Central omega0.01 factors are0.238(z),0.270(y),0.252(x). No independent D0 is supplied,so no absolute D or measured conductivity follows.
2. **Sensitivity?** Registered omega0.99 reconstruction lowers factors17–21% with a small porosity change;periodic side faces increase factors3.1–7.2%;pore-like CBD instead of impermeable CBD increases factors52–63% under that conditional comparison. One-voxel stress and location effects are large. Nine of12 predefined RVE checks fail. These are scenario effects,not confidence intervals or independent samples.
3. **Enough Li2MnSiO4 physics for mobility?** No. Parent/source geometry and vacancy normalization are verified,but accepted rates,state free energies,prefactors,stable basins and finite-SOC validity are missing.
4. **What blocks the atomic target?** At4.5Å,four ofsix geometric orbits lack source paths;only4/320 directed events have exact archived references and none has an accepted rate. The referenced graph has winding rank0. Geometric3D connectivity cannot replace common-state kinetics,magnetic/polaron treatment,saddle spectra or closure.
5. **Can quantitative orientation be recovered now?** Not from the current verified inputs. The raw slice directory contains one compressedUP2 member and no separate small calibration/indexing files;the member's internal metadata is uninspected. Processed area2 contains RGB images only. Acquire calibrated patterns or numeric orientations,phase/symmetry,PC/tilts,conventions,confidence and registration before indexing/grain reconstruction.
6. **What connects grain anisotropy to particles?** Typed local transport tensors at matched phase/T/SOC,proper crystal-to-particle rotations,registered grain/particle geometry,GB partition/transfer,crack/phase behavior and surface kinetics. Rotation alone does not homogenize a particle.
7. **Which CP18 tools can be reused?** TST/mode conventions,detailed-balance identities,guarded KMC,periodic graph/corrector and unit/carrier/target contracts passed39 unchanged tests. Their physical acceptance gates remain mandatory;test success does not certify material inputs.
8. **Ready/conditional/blocked interfaces?** Finite-ROI scalar pore operator is numerically validated. Absolute electrolyte/representative electrode transport is conditional on missing material/sampling evidence. Atomic real-material mobility,orientation-driven particle transport and PFM material evolution are blocked. Tensor rotation and PFM dimensional contracts are mathematical specifications with synthetic verification.
9. **Highest-value next calculations?** First same-condition larger-ROI/refinement/segmentation studies under resource limits and independent CBD/saturation evidence;then electronic/vacancy-basin protocol and a minimal converged IS/TS/phonon reference for the atomic pilot. Do not launch all missing mechanisms before establishing that protocol and cost. Indexed orientation/GB evidence precedes material particle calculations.
10. **How does this affect models?** Preserve existing atomic XGBoost/AIGINN pipelines and controlled comparisons. Do not retrain on artificial cross-scale joins or promote a conductivity head. Future pore-transport prediction is a separate same-specimen task requiring RVE-qualified labels and independent specimen validation.

## Prioritized22C plan

| Priority | Work package | Acceptance criterion |
|---|---|---|
| P0 | Preserve typed input/output and missing-data gates | No label conversion or cross-scale join without phase/specimen/T/SOC/quantity evidence |
| P1 | Same1-UNCAL RVE and numerical qualification | Larger native ROIs/whole representative domain if resource-feasible;predeclared size/location/BC/refinement thresholds;report failures |
| P1 | CBD and segmentation evidence | Paired source variants grouped as one specimen;independent constraints on CBD permeability and wetting;separate reconstruction effects from porosity |
| P2 | Atomic minimum physical reference | Confirm stable defect/SOC/electronic/magnetic basins and common protocol;converged endpoint/saddle modes and costs before expanding rates |
| P2 | Quantitative orientation access | Obtain numeric indexed data or a calibrated small raw subset;validate indexing/conventions/confidence and slice registration |
| P3 | Conditional grain/particle verification | Only after typed local tensors,GB/surface rules and orientations exist;test layered/anisotropic conservation and mesh limits |
| P4 | Independent specimen/experimental validation | Reserve unseen source/specimen groups;establish electrolyte properties and matched electrochemical context before material-level claims |

If the larger ROI remains nonrepresentative,retain the finite-volume study and its limits. Do not expand to all seven NLR conditions until the first condition passes the relevant gates. A PFM implementation and any new ML training require a separate reviewed scope.

## Execution boundaries and outputs

The main pore pilot executed69 cases in144.6s,of which66passed all numerical gates. Three loose-tolerance diagnostics were intentionally preserved as rejected;local mesh and RVE failures are reported separately. Existing synthetic CP18 tests and new analytical tests were run without material parameter invention. The EBSD probe fetched30,519bytes;the only added image was a4.1MB same-condition CBD reconstruction. No full EBSD archive or extensive dependency installation was performed.

All CP17–22A files remain unchanged. Exact overall elapsed wall time,tests,source/output checksums,versions and no-commit status are in `execution_summary.json` and provenance manifests. The review notebook documents every workstream and points to all settings/results. No XGBoost,AIGINN/ALIGNN,BVSE pretraining,DFT/NEB,real-material KMC,MD or complete PFM run was performed. No commit/push was made.
