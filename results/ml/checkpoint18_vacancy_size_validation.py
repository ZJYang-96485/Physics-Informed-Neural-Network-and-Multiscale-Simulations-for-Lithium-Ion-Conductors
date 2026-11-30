"""Deterministic finite-size transport benchmark, synthetic systems only."""
import argparse,json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from src.transport.checkpoint18_vacancy_corrector import single_vacancy_relative_diffusion


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--max-size',type=int,default=32);ap.add_argument('--resume',action='store_true');args=ap.parse_args();verify()
    path=R/'checkpoint18_vacancy_finite_size_validation.csv'
    rows=pd.read_csv(path).to_dict('records') if args.resume and path.exists() else []
    done={r['case'] for r in rows}
    cases=[]
    for d in [1,2,3]:
        for L in [3,4,5,6,8,10,12,16,24,32,40,48,64]:
            if L>args.max_size:continue
            shape=tuple(L if a<d else 1 for a in range(3))
            cases.append((f'isotropic_{d}D_L{L}',shape,(1.,1.,1.)))
    cases.extend((f'extended_KMC_match_L{L}',(L,L,L),(1.,2.,4.)) for L in [3,4,5])
    for case,shape,rates in cases:
        if case in done:continue
        started=time.monotonic();value=single_vacancy_relative_diffusion(shape,rates)
        d=sum(L>1 for L in shape);finite_haven=value['Haven_ratio_by_axis']
        rows.append(dict(case=case,dimension=d,size_L=max(shape),shape=json.dumps(shape),rate_by_axis_s=json.dumps(rates),
            site_spacing_A=1.,vacancy_count=1,total_sites=value['total_sites'],explicit_ion_count=value['explicit_ion_count'],
            vacancy_fraction=value['vacancy_fraction'],relative_configuration_states=value['relative_states'],
            Dtr_x_m2_s=value['D_tracer_tensor_m2_s'][0,0],Dtr_y_m2_s=value['D_tracer_tensor_m2_s'][1,1],Dtr_z_m2_s=value['D_tracer_tensor_m2_s'][2,2],
            Dcharge_x_m2_s=value['D_charge_tensor_m2_s'][0,0],Dcharge_y_m2_s=value['D_charge_tensor_m2_s'][1,1],Dcharge_z_m2_s=value['D_charge_tensor_m2_s'][2,2],
            Haven_x=finite_haven[0],Haven_y=finite_haven[1],Haven_z=finite_haven[2],
            Poisson_residual_m_s=value['Poisson_residual_m_s'],CG_iterations=json.dumps(value['CG_iterations_by_axis']),
            solver_rtol=1e-12,wall_seconds=time.monotonic()-started,
            provenance=value['provenance'],real_material_label=False,
            comparison='finite canonical Haven ratio; bulk limit checked separately, not imposed in the calculation'))
        pd.DataFrame(rows).to_csv(path,index=False)
        print(case,'states',value['relative_states'],'Haven',finite_haven,'wall',round(time.monotonic()-started,2),flush=True)
    verify()


if __name__=='__main__':main()
