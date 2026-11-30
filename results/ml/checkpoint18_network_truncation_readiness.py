"""Deterministic conditional-bound example and explicit real-pilot blockers.

No rates are estimated for real materials. This is preparation for a later
kinetic truncation review, with a separately labeled synthetic demonstration.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_geometry import PeriodicEdge
from src.transport.checkpoint18_network_truncation import bound_missing_reversible_events


def main():
    verify()
    f=np.array([[0.,0,0],[.5,0,0]]);A=np.diag([2.,5.,6.])
    forward=[PeriodicEdge(0,1,(0,0,0)),PeriodicEdge(1,0,(1,0,0))]
    retained=tuple(forward+[e.reverse() for e in forward])
    missing=(PeriodicEdge(0,1,(0,1,0)),)
    result=bound_missing_reversible_events(f,A,retained,[1.,4.,1.,4.],missing,[.2],
        'hypothetical two-site alternating synthetic rates',
        same_state_space_equilibrium_verified=True,omitted_event_list_complete_verified=True,
        bound_provenance='hypothetical supplied pi_i*k_ij <=0.2 s^-1; not inferred from any material')
    serial={k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in result.items()}
    code=['src/transport/checkpoint18_network_truncation.py',
          'src/transport/checkpoint18_periodic_corrector.py',
          'results/ml/checkpoint18_network_truncation_readiness.py']
    summary=dict(status='conditional_synthetic_demonstration_verified',synthetic_only=True,
        demonstration=serial,real_pilot_truncation_bounds_generated=0,
        material_mobility_labels_generated=0,
        reason='Neither pilot has an accepted retained rate network, stationary state free energies or independent omitted-conductance bounds; distance alone gives no upper bound',
        code_sha256={name:sha(ROOT/name) for name in code},
        theoretical_support='project monotonicity/trial-corrector derivation from Trinkle2018 Eq10-12, DOI10.1103/PhysRevLett.121.235901')
    (R/'checkpoint18_network_truncation_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    networks=pd.read_csv(R/'checkpoint18_source_cell_network_summary.csv')
    rows=[]
    for row in networks[networks.cutoff_A.eq(4.5)].itertuples():
        rows.append(dict(material_id=row.material_id,cutoff_A=row.cutoff_A,
            candidate_directed_vacancy_events=row.candidate_directed_vacancy_events,
            exact_archived_directed_event_references=row.exact_archived_directed_event_references,
            accepted_retained_rate_network_available=False,
            equilibrium_state_probabilities_verified=False,
            all_omitted_mechanisms_identified=False,
            independent_upper_conductance_bounds_available=False,
            truncation_bound_ready=False,D_lower_m2_s=np.nan,D_upper_m2_s=np.nan,
            missing_information='accepted states and reversible retained rates; justified mechanism scope; per-pair upper pi*k with unchanged equilibrium measure',
            no_distance_to_rate_conversion=True))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_network_truncation_readiness.csv',index=False)
    verify();print('Conditional synthetic bound prepared; real-pilot bounds:0; material labels:0')


if __name__=='__main__':main()
