"""All planned cases remain visible;rejected/missing cases prevent promotion."""
import sys,json
sys.dont_write_bytecode=True
import pandas as pd,numpy as np
from preflight import OUT,B,verify,log
from study_common import relative_delta

def complete_table():
    plan=pd.read_csv(OUT/'case_manifest.csv').set_index('case_id');r=pd.read_csv(OUT/'per_ROI_transport_results.csv').set_index('case_id')
    assert r.index.is_unique and set(r.index)<=set(plan.index)
    for c in r.columns:
        if c not in plan:plan[c]=r[c].reindex(plan.index)
    plan['accepted']=plan.get('accepted',pd.Series(False,index=plan.index)).fillna(False).astype(bool)
    if (OUT/'solver_acceptance_log.csv').exists():plan['status']=pd.read_csv(OUT/'solver_acceptance_log.csv').set_index('case_id').status.reindex(plan.index)
    plan['status']=plan.get('status',pd.Series('not_attempted',index=plan.index)).fillna('not_attempted')
    for c in ['factor','unknowns','seconds','iterations','linear_residual_relative','flux_balance_relative','energy_flux_relative','concentration_min','concentration_max','charged_attempt_seconds']:
        if c not in plan:plan[c]=np.nan
    return plan.reset_index()

def descriptives(group):
    values=group.factor.dropna().to_numpy(float);mean=float(np.mean(values)) if len(values) else None;sd=float(np.std(values,ddof=1)) if len(values)>1 else None
    result=dict(n_planned=len(group),n_reported_finite=len(values),n_accepted=int(group.accepted.sum()),n_rejected_attempts=int(((~group.accepted)&group.charged_attempt_seconds.notna()).sum()),n_not_attempted=int(group.charged_attempt_seconds.isna().sum()),all_numerically_accepted=bool(len(group)==8 and group.accepted.all() and len(values)==8),mean=mean,median=float(np.median(values)) if len(values) else None,standard_deviation=sd,coefficient_of_variation=sd/abs(mean) if sd is not None and mean else None,minimum=float(values.min()) if len(values) else None,maximum=float(values.max()) if len(values) else None,relative_range=float((values.max()-values.min())/values.max()) if len(values) and values.max()>0 else 0. if len(values) else None,statistical_interpretation='descriptive spatial distribution from one specimen;all finite reported values included;no inferential CI')
    result['location_gate_pass']=bool(result['all_numerically_accepted'] and result['relative_range'] is not None and result['relative_range']<=.05)
    return result

def main():
    verify();p=json.loads((OUT/'RVE_protocol_v1.json').read_text());d=complete_table();largest=p['largest_ROI_vox'];sizes=p['native_ROI_sizes'];blocks=['O'+format(i,'03b') for i in range(8)];directions=['z','y','x'];spatial=[]
    for key,g in d[d.stage.isin(['primary','CBD','BC'])].groupby(['stage','reconstruction','side_bc','size_vox','axis'],sort=True):
        spatial.append(dict(zip(['stage','reconstruction','side_bc','size_vox','axis'],key))|descriptives(g))
    spatial=pd.DataFrame(spatial);spatial.to_csv(OUT/'spatial_block_summary.csv',index=False)
    def one(stage,block,size,axis,scenario='base'):
        q=d[(d.stage==stage)&(d.octant==block)&(d.size_vox==size)&(d.axis==axis)&(d.scenario==scenario)]
        assert len(q)==1,(stage,block,size,axis,scenario);return q.iloc[0]
    convergence=[]
    for block in blocks:
        for axis in directions:
            for small,big in zip(sizes[:-1],sizes[1:]):
                a,b=one('primary',block,small,axis),one('primary',block,big,axis);delta=relative_delta(a.factor,b.factor);valid=bool(a.accepted and b.accepted);convergence.append(dict(octant=block,axis=axis,small_size_vox=small,large_size_vox=big,f_small=a.factor,f_large=b.factor,small_status=a.status,large_status=b.status,both_numerically_accepted=valid,delta_size=delta,threshold=.05,promotion_pair=big==largest,passed=bool(valid and np.isfinite(delta) and delta<=.05)))
    convergence=pd.DataFrame(convergence);convergence.to_csv(OUT/'ROI_size_convergence_summary.csv',index=False)
    def paired(stage):
        rows=[]
        for block in blocks:
            for axis in directions:
                a,b=one('primary',block,largest,axis),one(stage,block,largest,axis);delta=relative_delta(a.factor,b.factor);valid=bool(a.accepted and b.accepted)
                rows.append(dict(octant=block,axis=axis,size_vox=largest,roi_id=a.roi_id,reference_case_id=a.case_id,comparison_case_id=b.case_id,f_w001_insulating=a.factor,f_comparison=b.factor,relative_change_vs_w001=b.factor/a.factor-1 if a.factor>0 and np.isfinite(b.factor) else np.nan,symmetric_relative_difference=delta,reference_pore_fraction=a.source_pore_fraction,comparison_pore_fraction=b.source_pore_fraction,reference_CBD_fraction=a.source_CBD_fraction,comparison_CBD_fraction=b.source_CBD_fraction,reference_AM_fraction=a.source_AM_fraction,comparison_AM_fraction=b.source_AM_fraction,reference_status=a.status,comparison_status=b.status,both_numerically_accepted=valid,threshold=.05,robustness_pass=bool(valid and np.isfinite(delta) and delta<=.05),same_registered_ROI=a.roi_id==b.roi_id))
        return pd.DataFrame(rows)
    cbd=paired('CBD');bc=paired('BC');cbd.to_csv(OUT/'paired_CBD_reconstruction_comparison.csv',index=False);bc.to_csv(OUT/'boundary_condition_sensitivity_summary.csv',index=False)
    cbdsp=[]
    for axis,g in cbd.groupby('axis'):
        values=g.relative_change_vs_w001.dropna();cbdsp.append(dict(axis=axis,n_pairs=len(g),n_accepted_pairs=int(g.both_numerically_accepted.sum()),mean_relative_change=float(values.mean()) if len(values) else np.nan,median_relative_change=float(values.median()) if len(values) else np.nan,SD_relative_change=float(values.std(ddof=1)) if len(values)>1 else np.nan,minimum_relative_change=float(values.min()) if len(values) else np.nan,maximum_relative_change=float(values.max()) if len(values) else np.nan,maximum_symmetric_relative_difference=float(g.symmetric_relative_difference.max()),all_pairs_within5pct=bool(g.robustness_pass.all())))
    pd.DataFrame(cbdsp).to_csv(OUT/'CBD_spatial_sensitivity_summary.csv',index=False)
    seg=[]
    for _,b in d[d.stage=='segmentation'].iterrows():
        a=one('primary',b.octant,largest,b.axis);valid=bool(a.accepted and b.accepted);seg.append(dict(octant=b.octant,axis=b.axis,scenario=b.scenario,size_vox=largest,reference_factor=a.factor,scenario_factor=b.factor,relative_change=b.factor/a.factor-1 if a.factor>0 and np.isfinite(b.factor) else np.nan,symmetric_relative_difference=relative_delta(a.factor,b.factor),reference_pore_fraction=a.source_pore_fraction,scenario_accessible_fraction=b.accessible_fraction,status=b.status,both_numerically_accepted=valid,AM_dilation_voxels=b.dilation_into_original_AM_voxels,interpretation='deterministic398nm6-neighbor segmentation stress;not a calibrated uncertainty interval'))
    seg=pd.DataFrame(seg);seg.to_csv(OUT/'segmentation_sensitivity_results.csv',index=False)
    historical=pd.read_csv(B/'pore_transport_results.csv');comparison=[]
    for axis in directions:
        old=historical[(historical.volume=='three_phase_w001')&(historical.axis==axis)&(historical.native_ROI_vox==72)&(historical.purpose.isin(['ROI_size','ROI_location']))].factor
        new=spatial[(spatial.stage=='primary')&(spatial.axis==axis)].set_index('size_vox');comparison.append(dict(axis=axis,CP22B_72vox_three_location_relative_range=(old.max()-old.min())/old.max(),CP22C_96vox_eight_octant_relative_range=new.loc[96,'relative_range'],CP22C_largest_eight_octant_relative_range=new.loc[largest,'relative_range'],largest_size_vox=largest,matched_CP22C_relative_range_reduction=(new.loc[96,'relative_range']-new.loc[largest,'relative_range'])/new.loc[96,'relative_range'] if new.loc[96,'relative_range'] else np.nan,interpretation='CP22C sizes share8octant centers;CP22B is different3-location design and only historical context'))
    pd.DataFrame(comparison).to_csv(OUT/'historical_and_matched_size_context.csv',index=False)
    required=d[d.stage!='segmentation'];primary=d[d.stage=='primary'];promote=convergence[convergence.promotion_pair];primarylocation=spatial[(spatial.stage=='primary')&(spatial.size_vox==largest)]
    gates=[dict(gate='A_numerical_required_cases',passed=bool(required.accepted.all()),checks=len(required),failed=int((~required.accepted).sum()),criterion='all120required cases accepted;failures/missing remain visible'),dict(gate='B_size_each_block_direction',passed=bool(promote.passed.all()),checks=len(promote),failed=int((~promote.passed).sum()),criterion='largest two nested native sizes;each of24pairs<=5%'),dict(gate='C_spatial_each_direction',passed=bool(primarylocation.location_gate_pass.all()),checks=len(primarylocation),failed=int((~primarylocation.location_gate_pass).sum()),criterion='(max-min)/max<=5% across8largest blocks in every direction'),dict(gate='D_boundary_robustness',passed=bool(bc.robustness_pass.all()),checks=len(bc),failed=int((~bc.robustness_pass).sum()),criterion='symmetric paired BC difference<=5% for all24pairs'),dict(gate='E_CBD_robustness',passed=bool(cbd.robustness_pass.all()),checks=len(cbd),failed=int((~cbd.robustness_pass).sum()),criterion='symmetric paired reconstruction difference<=5% for all24pairs'),dict(gate='F_whole_coating_physical_coverage',passed=False,checks=1,failed=1,criterion='100.296um imaged thickness<160um nominal coating;no automatic full-coating qualification')]
    gate=pd.DataFrame(gates);gate.to_csv(OUT/'RVE_acceptance_gates.csv',index=False)
    core=all(g['passed'] for g in gates[:3]);decision='NO-GO — Representative-volume qualification not achieved' if not core else 'CONDITIONAL — Geometry RVE plausible, physical uncertainty remains' if not all(g['passed'] for g in gates[3:5]) else 'GO — Imaged-volume RVE qualified'
    state=json.loads((OUT/'run_state.json').read_text());resources=pd.read_csv(OUT/'resource_memory_log.csv');attempted=d.charged_attempt_seconds.notna()
    summary=dict(decision=decision,largest_ROI_vox=largest,ROI_sizes=sizes,planned_cases=len(d),attempted_cases=int(attempted.sum()),accepted_cases=int(d.accepted.sum()),rejected_attempted_cases=int((attempted&~d.accepted).sum()),not_attempted_cases=int((~attempted).sum()),primary_cases=len(primary),primary_accepted=int(primary.accepted.sum()),charged_worker_wall_seconds=state['charged_wall_seconds'],solver_reported_seconds=float(d.seconds.sum()),full252_solve_performed=False,octants_are_independent_specimens=False,independent_specimens=1,largest_octants_tile_image=largest==126,largest_ROI_coverage_fraction=p['largest_ROI_coverage_fraction'],source_extent_um=100.296,nominal_coating_thickness_um=160,whole_coating_property_qualified=False,new_ML_training_rows=0,gate_results=gates,primary_spatial_largest=primarylocation.to_dict('records'),segmentation_gate=state['segmentation_gate'],segmentation_attempted=int(seg.status.isin(['converged','not_accepted_numerically']).sum()),observed_worker_peak_RSS_bytes=int(resources.peak_worker_RSS_bytes.max()) if 'peak_worker_RSS_bytes' in resources else None,maximum_memory_fraction=float(resources.max_estimated_or_sampled_fraction.max()) if 'max_estimated_or_sampled_fraction' in resources else None,stop_reason=state.get('stop_reason'))
    (OUT/'scientific_summary.json').write_text(json.dumps(summary,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x)+'\n');log('scientific_assessment',decision=decision,attempted=summary['attempted_cases'],accepted=summary['accepted_cases'],new_ML_rows=0);print(json.dumps({k:v for k,v in summary.items() if k not in ['gate_results','primary_spatial_largest']},indent=2))
if __name__=='__main__':main()
