"""Certify selection resolution of current synthetic rate ranges, no new KMC."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from checkpoint18_heterogeneous_kmc_validation import prepare_case as trap_case
from checkpoint18_interacting_kmc_validation import prepare_case as interacting_case
from src.transport.checkpoint18_kmc import cubic_exclusion_network
from src.transport.checkpoint18_kmc_numeric_v3 import audit_event_selection_rates


def main():
    verify();rows=[]
    spec=json.loads((R/'checkpoint18_kmc_extended_specification.json').read_text())
    for c in spec['cases']:
        net=cubic_exclusion_network(c['shape'],c['rates']);report=audit_event_selection_rates(net.rates_s)
        rows.append(dict(study='initial_and_confirmation_homogeneous',case=c['case'],configuration_states_checked=0,
            certificate_scope='full static network bound proves all exclusion masks',**report))
    spec=json.loads((R/'checkpoint18_heterogeneous_kmc_clock_v2_specification.json').read_text())
    for c in spec['cases']:
        net,*_=trap_case(tuple(c['shape']),c['depth_kBT'],c['expected_events']);report=audit_event_selection_rates(net.rates_s)
        rows.append(dict(study='compensated_clock_trapping',case=c['case'],configuration_states_checked=0,
            certificate_scope='full static network bound proves all exclusion masks',**report))
    spec=json.loads((R/'checkpoint18_interacting_kmc_extended_specification.json').read_text())
    for c in spec['cases']:
        _,lookup,_,_=interacting_case(c,c['expected_events'])
        reports=[audit_event_selection_rates(row) for row in lookup.rate_table]
        rows.append(dict(study='interacting_canonical',case=c['case'],configuration_states_checked=len(reports),
            certificate_scope='every enumerated canonical configuration explicitly checked',
            representable=all(r['representable'] for r in reports),
            conservative_relative_resolution_bound=max(r['conservative_relative_resolution_bound'] for r in reports),
            actual_largest_CDF_increment_relative_error=max(r['actual_largest_CDF_increment_relative_error'] for r in reports),
            tolerance=1e-8,no_rate_clipping=True,no_material_label=True))
    frame=pd.DataFrame(rows);frame.to_csv(R/'checkpoint18_event_probability_resolution_certificates.csv',index=False)
    summary=dict(current_synthetic_cases=len(frame),all_current_rate_ranges_certified=bool(frame.representable.all()),
        maximum_conservative_relative_resolution_bound=float(frame.conservative_relative_resolution_bound.max()),
        declared_relative_numerical_tolerance=1e-8,
        numerical_counterexample=audit_event_selection_rates([1e20,1.,1e20]),
        probability_grid_counterexample=audit_event_selection_rates([1.,1e20]),
        original_v1_v2_sources_or_cohorts_changed=False,new_stochastic_trajectories_generated=0,
        material_labels_generated=0,
        current_study_scope='certificates explain why the new v3 guard leaves current safe-range synthetic results unchanged; not a claim about unavailable real-material rates',
        future_material_use='run the v3 guard with actual accepted rates; unsupported contrast needs a justified numerical/rare-event method, never rate dropping or a fabricated blocked direction',
        guard_source_sha256=sha(ROOT/'src/transport/checkpoint18_kmc_numeric_v3.py'))
    (R/'checkpoint18_event_probability_resolution_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))
    if not summary['all_current_rate_ranges_certified']:raise ValueError('An existing synthetic rate range needs numerical-resolution review')


if __name__=='__main__':main()
