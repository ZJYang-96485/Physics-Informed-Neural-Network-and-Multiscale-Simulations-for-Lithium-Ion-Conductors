"""Review tables from completed solves;no re-solving or selection of best cases."""
import sys,json
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from preflight import OUT,verify,log

def main():
    verify();d=pd.read_csv(OUT/'pore_transport_results.csv');primary=d[(d.purpose=='ROI_size')&(d.native_ROI_vox==96)].copy();primary.to_csv(OUT/'primary_directional_factors.csv',index=False);rows=[]
    base=primary[primary.volume=='three_phase_w001'].set_index('axis')
    for purpose,label in [('paired_CBD_reconstruction','omega0.99 versus0.01'),('boundary_condition','periodic versus insulating side faces'),('CBD_accessibility_assumption','pore-like versus impermeable CBD'),('segmentation_stress','one-voxel stress scenario')]:
        for v in d[(d.purpose==purpose)&(d.volume.str.startswith('three_phase'))].to_dict('records'):
            b=base.loc[v['axis']];rows.append(dict(comparison=label,volume=v['volume'],scenario=v['scenario'],axis=v['axis'],base_factor=b.factor,scenario_factor=v['factor'],relative_change_from_base=(v['factor']/b.factor-1),base_accessible_fraction=b.total_accessible_fraction,scenario_accessible_fraction=v['total_accessible_fraction'],scenario_accepted=v['accepted'],interpretation='same source3-phase ROI except verified paired CBD reconstruction;scenario sensitivity,not statistical confidence interval'))
    sens=pd.DataFrame(rows);sens.to_csv(OUT/'pore_sensitivity_summary.csv',index=False)
    ani=[]
    for volume,s in primary.groupby('volume'):ani.append(dict(volume=volume,max_over_min_directional_factor=float(s.factor.max()/s.factor.min()),full_tensor_computed=False,definition='ratio of three directional apparent boundary responses;not full intrinsic tensor eigenvalue anisotropy'))
    pd.DataFrame(ani).to_csv(OUT/'directional_anisotropy_summary.csv',index=False)
    # Independent linear-algebra reference on a small actual source ROI.
    from pore_pilot import load_tiff,origin,crop
    from preflight import A
    from pore_fvm import solve
    arr=load_tiff(A/'sources/nmc-1-uncal-withcbd-w001-binarized.tif');st=origin(arr.shape,16);mask=(crop(arr,st,16)==0).astype(float);ref=[]
    for axis,name in enumerate(['z','y','x']):
        cg=solve(mask,axis,rtol=1e-11);direct=solve(mask,axis,direct=True);ref.append(dict(source='NLRw001 central16^3 ROI;not an RVE',axis=name,CG_factor=cg['factor'],direct_factor=direct['factor'],absolute_difference=abs(cg['factor']-direct['factor']),both_numerically_accepted=cg['accepted'] and direct['accepted'],validation_scope='independent linear solver on same assembled PDE;analytical tests separately verify assembly'))
    pd.DataFrame(ref).to_csv(OUT/'independent_linear_solver_check.csv',index=False)
    gates=pd.read_csv(OUT/'pore_convergence_gates.csv');rve=gates[gates.gate.str.startswith('RVE')];grid=gates[gates.gate.str.startswith('grid')];recon=sens[sens.comparison=='omega0.99 versus0.01'];bc=sens[sens.comparison=='periodic versus insulating side faces']
    summary=dict(normalized_directional_primary_w001={key:float(value) for key,value in base.factor.items()},normalized_directional_primary_binary={v.axis:float(v.factor) for v in primary[primary.volume=='binary_combined'].itertuples()},reconstruction_relative_change_range=recon.relative_change_from_base.agg(['min','max']).to_dict(),boundary_condition_relative_change_range=bc.relative_change_from_base.agg(['min','max']).to_dict(),failed_RVE_tests=int((~rve.passed).sum()),total_RVE_tests=len(rve),grid_2_to_3_relative_changes=grid.set_index('gate').value.to_dict(),solver_primary_all_accepted=bool(primary.accepted.all()),loose_tolerance_cases_rejected=int(((d.purpose=='solver_tolerance')&(~d.accepted)).sum()),independent_direct_reference_max_difference=max(v['absolute_difference'] for v in ref),particle_material_predictions=0,new_ML_training_rows=0)
    (OUT/'scientific_assessment_summary.json').write_text(json.dumps(summary,indent=2)+'\n');log('results_summarized',RVE_tests_failed=summary['failed_RVE_tests'],primary_accepted=summary['solver_primary_all_accepted']);print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
