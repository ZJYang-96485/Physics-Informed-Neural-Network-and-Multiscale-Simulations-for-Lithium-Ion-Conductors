"""Audit what the prespecified harmonic synthetic cohort does and does not test.

With a common absolute saddle energy/spectrum for each axis, equilibrium edge
conductance is constant along that axis. Different state spectra/energies then
change residence weights, but the vacancy current has zero local drift. This
cohort is not evidence for arbitrary spatially disordered saddles. Existing
trapping/interacting cohorts and nonuniform ring tests cover other behaviors.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify
from checkpoint18_harmonic_network_validation import prepare


def main():
    verify();rows=[]
    for approximation in ['classical','quantum_harmonic']:
        for T in [300.,500.]:
            ion,pi,horizon,reference=prepare(approximation,T)
            edges=tuple(e.reverse() for e in ion.edges)
            s=np.array([e.source for e in edges]);t=np.array([e.target for e in edges])
            displacement=(ion.fractional_sites[t]+np.array([e.image for e in edges])-ion.fractional_sites[s])@ion.cell_A*1e-10
            rates=ion.rates_s;drift=np.zeros((27,3));np.add.at(drift,s,rates[:,None]*displacement)
            exit_norm=np.bincount(s,weights=rates*np.linalg.norm(displacement,axis=1),minlength=27)
            relative_drift=float(np.linalg.norm(drift,axis=1).max()/exit_norm.max())
            conductance=pi[s]*rates;axes=np.argmax(abs(displacement),axis=1)
            spread=max(float(np.ptp(conductance[axes==a])/np.mean(conductance[axes==a])) for a in range(3))
            direct=.5*np.einsum('e,ei,ej->ij',conductance,displacement,displacement)/26
            exact=np.array(reference['exact_charge_tensor_m2_s'])
            relative_tensor=float(np.max(abs(direct-exact))/np.max(abs(exact)))
            if relative_drift>1e-12 or spread>1e-10 or relative_tensor>1e-10:
                raise AssertionError('Declared homogeneous-saddle martingale identity does not hold')
            rows.append(dict(case=f'{approximation}_{T:g}K',temperature_K=T,approximation=approximation,
                maximum_local_drift_relative_to_exit_displacement=relative_drift,
                maximum_axis_equilibrium_conductance_relative_spread=spread,
                exact_martingale_vs_Poisson_relative_difference=relative_tensor,
                state_residence_and_unequal_prefactors_tested=True,
                arbitrary_spatial_saddle_disorder_tested=False,
                physical_material_prediction=False,
                interpretation='stationary collective MSD is exactly linear for this zero-local-drift vacancy process; finite-time bias is not a general trapping bound'))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_harmonic_validation_scope_audit.csv',index=False)
    summary=dict(cases=len(rows),all_current_cases_have_zero_local_drift=True,
        maximum_direct_martingale_Poisson_relative_difference=max(r['exact_martingale_vs_Poisson_relative_difference'] for r in rows),
        scope='coherent classical/quantum spectrum-to-rate construction, unequal state prefactors, equilibrium residence and carrier/direction normalization',
        limitation='common absolute axis saddles make current a martingale; this128-seed cohort is not a stress test of arbitrary spatial saddle disorder or a material prediction',
        complementary_evidence='heterogeneous trap exact/corrector study, interacting global-Hamiltonian study and nonuniform-bond unit tests retained separately',
        additional_stochastic_runs=0,material_labels_created=0)
    (R/'checkpoint18_harmonic_validation_scope_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
