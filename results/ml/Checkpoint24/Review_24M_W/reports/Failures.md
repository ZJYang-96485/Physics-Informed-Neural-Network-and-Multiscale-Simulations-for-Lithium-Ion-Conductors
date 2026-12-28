# Negative evidence and changes to the analysis

## Which conclusions from earlier work survive

- The historical 24L matched comparison improves the median 900 s registered error from 13.28% to 7.36%. Repeated labels change the physical question. They hold a discretized geometry fixed across meshes. Only that control passed for all six historical parents, and **0 of 144** profile controls earned physical acceptance. See the [pinned replay](../history/Historical_reassessment.md).
- D48 originally compared F with a blocked wall against R with an open one. That changes orientation and active area together. Even the sign depended on the raster if only the exterior was averaged. All-wetted and exterior observables can disagree on the same simulated field. At fixed access the paired texture contrast is interpretable within the assumed model. The historical D115 open case cautions against imposing a universal sign.
- A high voxel count can preserve the wrong area. The [geometry audit](../geometry_audit/Report.md) quantifies excess exposed area and internal contact area separately. Cut surfaces correct the exterior integral. Internal sheets remain stepped, so even an algebraically converged solution has a model error. The [area sensitivity](../gb_sensitivity/Report.md) cannot establish the correct interfacial law.
- The earlier cell data lack registered wall access and orientation. The synthetic models cannot validate an experimental charging benefit. Correcting a forecast by the observed transition time would leak the outcome. A fixed common bath at rest permits exchange between faces. Zero net extraction alone does not imply locally closed boundaries.

## Initial failures and recovery

The ledger retains launches, source fingerprints and nonzero exits. These are implementation incidents, separate from rejected physical comparisons.

| Original log in logs/ | Failure | Recovery and scope |
|---|---|---|
| shape_181993384.txt | Cross-section centroid sanity check | Corrected the geometric construction before core runs. Confirmed registered apertures at every fine grid and both placements in [28 area checks](../results/apertures.csv). |
| test_182096394.txt | The isolated junction assertion failed | Reran the plane and inclined tests against the pinned junction implementation. The [saved controls](../results/controls.json) report the accepted inputs. These are manufactured tests. |
| parents_182786500.txt | A physical length was used as a filesystem path | Qualified the ledger namespace before freezing any fresh forecasts. |
| score_183331063.txt | Duplicate Arrow registration during import | Retried in a clean interpreter and checked forecast hashes. |
| paketcheck_183406968.txt | A NumPy reduction was applied directly to a pandas Series | Used arrays. Repeated every direct replay from a clean directory. |
| evidence_183726056.txt | A lookup used the shortened interval as a run identifier | Track actual interval and nominal series separately at 144 s. All shortened steps remain in the trajectories. |

## Additional checks after seeing development data

1. The first global sign injection did not preserve the preceding state. A rejection without a clean matched step cannot validate a detector. [Paired tests](../results/paired_faults.csv) use the correct previous state at drive and rest across two placements and five wall controls. All 20 valid steps passed. All 80 faults were rejected. A closed circulation retained balance and violated the constitutive law. The area fault represents dropping one active face's contribution.
2. P assigns contact by face center. At half-grid shifts, a face can span the physical boundary. The initial P outcomes stay in the primary tables. [Exploratory split faces](../results/split_face.csv) restore 7.489054 µm² of contact and keep the forecasts fixed. The B/O comparison has no such contact split.
3. The early composite-mesh intersection calculation encountered an ill-conditioned centroid. Independent chord integration requires only the positive overlap areas. Aperture and volume closure tests remain mandatory.
4. [Two admission calculations](../Comparison_addendum.md) expose a difference between averaging before scoring and retaining variation inside each coarse cell. The second calculation adds a source-alignment test. Neither threshold was lowered. Step changes are measured on the same mesh.
5. The pre-lock filename guard for fresh data did not cover every possible grid/parent combination. The recorded time order and file receipts, checked separately, govern this run. Each 16³ and 24³ calibration uses the relevant test geometry. Performance with these pulses cannot establish geometry-only prediction.
6. The initial scoring mask covers seven designated times and the following intervals where available. An extra check includes every stored endpoint, including onset. The RMS floor is an engineering allowance. It was not estimated from experimental noise.
7. The initial unsealed draft allowed removal up to 0.10 of full concentration. Prior to sealing, the support review reduced it to the largest test value, 0.0894. The three calibration commands reach at most 0.0734. Coefficients and stored forecasts are unchanged. Support in temperature, duration and current does not imply validated waveform transfer.
