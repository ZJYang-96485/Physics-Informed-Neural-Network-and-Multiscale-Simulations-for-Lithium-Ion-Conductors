"""One explicit, source-linked target-readiness note per planned candidate."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    verify();data=pd.read_csv(R/'checkpoint18_dft_mobility_feature_dataset.csv')
    candidates=pd.read_csv(R/'checkpoint18_cathode_pilot_candidates.csv').set_index('material_id')
    calcs=pd.read_csv(R/'checkpoint18_calculation_manifest.csv')
    design=json.loads((R/'checkpoint18_feature_set_manifest.json').read_text())
    features=design['feature_sets']['combined_available_structural_proposal'];records=[]
    for mid,g in data.groupby('material_id',sort=False):
        row=g.iloc[0];candidate=candidates.loc[mid];requests=calcs[calcs.material_id.eq(mid)]
        missing=[f for f in features if not np.isfinite(pd.to_numeric(g[f],errors='coerce')).all()]
        name='checkpoint18_candidate_'+mid.replace('-','')+'_target_readiness.md'
        text=f'''# Target readiness: {mid}

**Status: NOT_READY_TARGET_GENERATION_INCOMPLETE.** Accepted mobility labels: **{int(g.target_valid.sum())}** of {len(g)} planned condition rows. These rows are not independent material families.

- Parent formula: {candidate.parent_formula}; planned vacancy formula: {row.formula}.
- Phase identity: {row.phase_identity}.
- Selection: {candidate.selection_status}.
- Experimental parent-coordinate correspondence verified: {bool(candidate.parent_experimental_coordinates_verified)}. This does not verify the vacancy state's operating stability or mobility.
- Primary cathode population eligible by current parent-role screening: {bool(row.primary_cathode_population_eligible)}; physical target approval remains absent.
- Archived DFT paths: {int(candidate.DFT_path_count)}. A path barrier is not a material mobility label.
- Declared source electronic cohort: {row.protocol_id}; exact protocol acceptance remains pending.
- Planned vacancy fraction: {row.f_vacancy_fraction:.8g}; structure atom count: {int(row.atom_count)}.
- Temperatures planned: {', '.join(f'{x:g}' for x in g.f_temperature_K)} K; condition validity is not experimentally established here.
- Configuration/ensemble identity: `{row.configuration_or_ensemble_id}`.
- Target physics model: `{row.target_physics_model_id}`; harmonic approximation: `{row.target_harmonic_approximation}`.
- Combined proposed numerical feature block: {len(features)-len(missing)}/{len(features)} finite; missing: {', '.join(missing) if missing else 'none in this numerical block'}. Geometry/protocol acceptance and the separate strict full-site network block remain unresolved.
- Optional electronic features: three unavailable proposals, excluded from primary inputs.
- Calculation/review requests prepared for this candidate: {len(requests)}; jobs launched: 0. Requests are conditional and do not establish a complete accepted kinetic network.

Before a target is accepted, verify the phase/configuration and electronic/cell cohort; establish stable basins, appropriate saddles and converged spectra; justify the mechanism network and rates with global balance; validate collective transport and its all-modeled-ion normalization; and document uncertainty. If the phase/role remains provisional, resolve that evidence before treating it as a cathode pilot. No missing target or feature is imputed.

The grouping `{row.structural_family}` is retained for future validation and is not a count of accepted labeled families. The project currently has zero eligible labeled families. Fewer than ten blocks training; the preferred initial gate is thirty, a planning threshold rather than a guarantee.

Sources: [candidate evidence](checkpoint18_cathode_pilot_candidates.csv), [planned conditions](checkpoint18_dft_mobility_feature_dataset.csv), [feature registry](checkpoint18_mobility_feature_registry.csv), [calculation dependencies](checkpoint18_calculation_manifest.csv), [physical protocol](checkpoint18_physics_protocol_charter.md). No model is fitted and no source dataset is changed by this note.
'''
        (R/name).write_text(text)
        records.append(dict(material_id=mid,report=name,report_sha256=sha(R/name),
            planned_conditions=len(g),valid_material_targets=int(g.target_valid.sum()),
            primary_cathode_parent_eligible=bool(row.primary_cathode_population_eligible),
            numerical_features_missing=len(missing),prepared_calculation_requests=len(requests)))
    pd.DataFrame(records).to_csv(R/'checkpoint18_candidate_target_readiness_manifest.csv',index=False)
    summary=dict(candidate_reports=len(records),valid_material_targets=int(data.target_valid.sum()),
        independent_labeled_cathode_families=0,source_dataset_sha256=sha(R/'checkpoint18_dft_mobility_feature_dataset.csv'),
        feature_manifest_sha256=sha(R/'checkpoint18_feature_set_manifest.json'),script_sha256=sha(Path(__file__)))
    (R/'checkpoint18_candidate_readiness_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print('Prepared',len(records),'separate candidate readiness notes; accepted material targets:0')


if __name__=='__main__':main()
