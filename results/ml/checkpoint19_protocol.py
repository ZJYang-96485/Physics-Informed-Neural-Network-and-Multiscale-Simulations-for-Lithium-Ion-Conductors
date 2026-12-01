"""Prespecified CP19 discovery design; writing this file does not train models."""
from __future__ import annotations
import json
from pathlib import Path
from checkpoint19_preflight import R, verify, sha

CONFIGS = {
    'P0_reference': dict(n_estimators=120, learning_rate=.03, max_depth=2, min_child_weight=3, reg_lambda=5.),
    'P1_stump': dict(n_estimators=80, learning_rate=.05, max_depth=1, min_child_weight=5, reg_lambda=20.),
    'P2_regularized': dict(n_estimators=120, learning_rate=.03, max_depth=2, min_child_weight=5, reg_lambda=10.),
    'P3_deeper_regularized': dict(n_estimators=200, learning_rate=.02, max_depth=3, min_child_weight=5, reg_lambda=20.),
}
COMMON = dict(objective='reg:squarederror', subsample=.8, colsample_bytree=.8,
              reg_alpha=.1, gamma=0., random_state=404, n_jobs=1, tree_method='hist', verbosity=0)


def specification():
    baseline = verify()
    return dict(checkpoint=19, target='migration_barrier_eV', target_units='eV',
        primary_population='B', supplementary_populations=['A','B_sensitivity'],
        populations={'A':dict(paths=71,groups=11),'B':dict(paths=61,groups=10),
                     'B_sensitivity':dict(paths=59,groups=9)},
        random_seed=404, start_UTC=baseline['start_UTC'], planned_execution_days=3,
        frozen_outer_partition='checkpoint16_population_fold_manifest.csv; exact original three-fold IDs',
        outer_validation=['frozen_threefold','LOGO'],
        historical_reuse='Read CP16 M0–M7 predictions/results as immutable reference experiments; do not rerun them without a recorded reason.',
        new_fixed_comparisons=['training_fold_median','Ridge_alpha10_M2','XGBoost_P0_M8_if_valid','XGBoost_P0_M9_if_valid'],
        conditional_new_descriptors=[
            'endpoint_mean_six_shell_radial_distortion', 'endpoint_mean_six_shell_q4',
            'endpoint_absolute_q4_change', 'normalized_straight_line_anion_clearance',
            'endpoint_mean_point_voronoi_volume', 'endpoint_relative_point_voronoi_asymmetry',
            'endpoint_mean_path_cage_alignment'],
        new_descriptor_gate='Exact source endpoints; full 71-path finite coverage; independently checked PBC/representation invariance; literature-specific hypothesis and no target dependency.',
        angular_shell='Include every anion tied with the sixth-nearest periodic anion; permutation-invariant complete shell, not an arbitrary six-index subset.',
        structural_exclusions=['raw cell axes','numeric space group ordinal','target barrier',
                               'TS geometry or energy','highest-energy image','target phonons/rates/KMC',
                               'source/group/paper identifiers as predictors'],
        model_candidates=['M2','M8_if_valid','M9_if_valid'],
        parameter_candidates=CONFIGS, common_XGBoost_parameters=COMMON,
        parameter_search_size='At most 3 feature designs × 4 prespecified settings; no Cartesian grid beyond these 12 candidates.',
        inner_validation='GroupKFold(3), computed exclusively inside the current outer training groups; preprocessing refitted within each inner split.',
        selection=dict(primary='mean absolute error equally averaged over inner held-out connected groups',
            tie_margin_eV=.01, tie_margin_interpretation='prespecified practical equivalence band, not a statistical confidence interval',
            tie_rule='Among candidates within 0.01 eV of best inner group-balanced MAE, prefer fewer retained features, then shallower/fewer trees, then lower inner pooled MAE; deterministic model/config IDs break any remaining tie.',
            no_outer_feedback=True,
            final_fit='Repeat this same inner-group selection on all eligible B data, then fit the selected XGBoost on all B rows. Report nested outer selection-procedure performance; full-data selection scores are not generalization performance.'),
        compact_redundancy_filter='M9 only: remove training-constant variables, then absolute Pearson >=0.98 in a prespecified physical feature order, fitted within each training split. Full-data redundancy plots never choose the model inputs.',
        ridge='Training-fold StandardScaler then Ridge(alpha=10); no whole-dataset scaling or alpha search.',
        importance='Native exact TreeSHAP with additivity checks, gain and held-out permutation diagnostics. Explanations never feed feature selection; report correlated-feature and tiny-held-out-group limits.',
        uncertainties='Paired group bootstrap conditional on saved predictions only; no calibrated individual prediction intervals, no estimator-refit/DFT-systematic coverage claim.',
        prediction_scope='Compatible already enumerated paths with exact feature definitions/units; no formula-only inference or material mobility/conductivity claims.',
        positive_barrier_policy='Preserve raw squared-error predictions; flag any negative result as physically invalid, without silent clipping.',
        prediction_domain='Training-only ranges/scales, nearest-record and between-group distance diagnostics plus explicit family compatibility. Heuristic applicability warnings are not calibrated uncertainty.',
        source_input_manifest_sha256=sha(R/'checkpoint19_frozen_inputs.json'),
        fitting_authorized_by='Checkpoint19 user brief, Day2/Day3; no fit before the feature gate is verified',
        no_DFT_MD_PFM_phonons_neural_networks=True, no_commit_push=True)


if __name__ == '__main__':
    path=R/'checkpoint19_preregistered_protocol.json'
    content=json.dumps(specification(),indent=2,allow_nan=False)+'\n'
    if path.exists() and path.read_text()!=content:
        raise RuntimeError('Prespecified protocol already exists; preserve/version it rather than overwrite.')
    path.write_text(content)
    print('Prespecified feature hypotheses, 12-candidate maximum and nested grouped selection; model fits executed: 0')
