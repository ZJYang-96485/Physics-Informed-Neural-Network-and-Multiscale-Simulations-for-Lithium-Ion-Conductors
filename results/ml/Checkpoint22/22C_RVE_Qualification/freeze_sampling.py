"""Pre-register uniform octant design using resource/source data only."""
import sys,json,itertools,os,shutil
from datetime import datetime,timezone
sys.dont_write_bytecode=True
import pandas as pd,numpy as np,psutil
from preflight import OUT,ROOT,A,B,verify,sha,log
from study_common import SOURCES,load_image,estimate_peak_bytes,mask_for,mask_hash

def main():
    verify();dest=OUT/'RVE_protocol_v1.json'
    if dest.exists():
        p=json.loads(dest.read_text())
        for name,digest in p['preregistration_file_hashes'].items():assert sha(OUT/name)==digest
        for key,file in SOURCES.items():assert sha(file)==p['source_sha256'][key]
        print('Existing preregistration retained;ROI schedule unchanged');return
    arrays={k:load_image(v) for k,v in SOURCES.items()}
    assert all(a.shape==(252,252,252) and set(np.unique(a))=={0,1,2} for a in arrays.values())
    assert np.array_equal(arrays['w001']==1,arrays['w099']==1)
    mem=psutil.virtual_memory();available=mem.available;octants=list(itertools.product([0,1],repeat=3));checks=[]
    for size in [96,112,120,126]:
        for bits in octants:
            start=tuple(bit*126+(126-size)//2 for bit in bits)
            for key,a in arrays.items():
                sub=a[tuple(slice(s,s+size) for s in start)];n=int((sub==0).sum());est=estimate_peak_bytes(size**3,n)
                checks.append(dict(size_vox=size,octant='O'+''.join(map(str,bits)),reconstruction=key,accessible_voxels_upper_bound=n,max_unknowns=1_500_000,estimated_solver_peak_bytes=est,available_RAM_at_design_bytes=available,memory_fraction=est/available,unknown_budget_pass=n<=1_500_000,memory_safety_pass=est<=.5*available))
    check=pd.DataFrame(checks);largest=None
    for candidate in [126,120,112]:
        needed=check[check.size_vox.isin(sorted(set([96,112,candidate])))]
        if needed.unknown_budget_pass.all() and needed.memory_safety_pass.all():largest=candidate;break
    check.to_csv(OUT/'ROI_resource_estimates.csv',index=False)
    sizes=sorted(set([96,112,largest])) if largest else []
    roi=[]
    for size in sizes:
        for bits in octants:
            label='O'+''.join(map(str,bits));start=tuple(bit*126+(126-size)//2 for bit in bits)
            row=dict(roi_id=f'{label}_N{size:03d}',octant=label,z_half='high' if bits[0] else 'low',y_half='high' if bits[1] else 'low',x_half='high' if bits[2] else 'low',size_vox=size,side_um=size*.398,origin_z=start[0],origin_y=start[1],origin_x=start[2],end_z=start[0]+size,end_y=start[1]+size,end_x=start[2]+size,voxel_um=.398,independent_specimens=1)
            for key,a in arrays.items():
                sub=a[tuple(slice(s,s+size) for s in start)]
                for phase,name in [(0,'pore'),(1,'AM'),(2,'CBD')]:row[key+'_'+name+'_fraction']=float((sub==phase).mean())
                row[key+'_pore_voxels']=int((sub==0).sum())
            roi.append(row)
    roi=pd.DataFrame(roi);roi.to_csv(OUT/'roi_sampling_manifest.csv',index=False)
    cases=[]
    def add(stage,key,size,block,axis,bc='insulating',scenario='base'):
        r=roi[(roi.octant==block)&(roi.size_vox==size)].iloc[0];st=(int(r.origin_z),int(r.origin_y),int(r.origin_x));a=arrays[key][tuple(slice(s,s+size) for s in st)];mask=mask_for(a,scenario);n=int(mask.sum());cases.append(dict(sequence=len(cases),case_id=f'{stage}_{key}_{block}_N{size:03d}_{axis}_{bc}_{scenario}',stage=stage,reconstruction=key,roi_id=r.roi_id,octant=block,size_vox=size,side_um=size*.398,origin_z=st[0],origin_y=st[1],origin_x=st[2],axis=axis,axis_zyx={'z':0,'y':1,'x':2}[axis],axis_meaning={'z':'through_thickness','y':'in_plane2','x':'in_plane1'}[axis],side_bc=bc,scenario=scenario,source_file=str(SOURCES[key].relative_to(ROOT)),source_sha256=sha(SOURCES[key]),mask_sha256=mask_hash(mask),source_pore_fraction=float((a==0).mean()),source_CBD_fraction=float((a==2).mean()),source_AM_fraction=float((a==1).mean()),accessible_fraction=float(mask.mean()),accessible_voxels_upper_bound=n,estimated_solver_peak_bytes=estimate_peak_bytes(size**3,n),dilation_into_original_AM_voxels=int(np.count_nonzero(mask&(a==1))),conditional_on_primary_acceptance=stage=='segmentation'))
    if largest:
        for size in sizes:
            for bits in octants:
                for axis in ['z','y','x']:add('primary','w001',size,'O'+''.join(map(str,bits)),axis)
        for stage,key,bc in [('CBD','w099','insulating'),('BC','w001','periodic')]:
            for bits in octants:
                for axis in ['z','y','x']:add(stage,key,largest,'O'+''.join(map(str,bits)),axis,bc)
        for block in ['O000','O111']:
            for scenario in ['occluded_one_voxel','dilate_pore_into_CBD']:
                for axis in ['z','y','x']:add('segmentation','w001',largest,block,axis,scenario=scenario)
    case=pd.DataFrame(cases);case.to_csv(OUT/'case_manifest.csv',index=False)
    source=[]
    for key,path in SOURCES.items():source.append(dict(source_id=key,path=str(path.relative_to(ROOT)),sha256=sha(path),bytes=path.stat().st_size,condition='NLR NMC5321-UNCAL',shape_zyx='[252,252,252]',voxel_um=.398,phase_labels='0:model-assigned pore;1:AM;2:reconstructed CBD',AM_registration_verified=True,experimental_CBD_ground_truth=False,original_url='https://www.nlr.gov/transportation/battery-microstructure-library-data'))
    pd.DataFrame(source).to_csv(OUT/'source_registry.csv',index=False)
    full_n=int((arrays['w001']==0).sum());full_est=estimate_peak_bytes(252**3,full_n)
    protocol=dict(version='22C-v1',frozen_UTC=datetime.now(timezone.utc).isoformat(),selected_before_new_transport_results=True,largest_ROI_vox=largest,native_ROI_sizes=sizes,resource_qualification='passed' if largest else 'no_safe_ROI_larger_than96',condition='NLR NMC5321-UNCAL only',independent_electrode_specimens=1,image_shape_zyx=[252,252,252],voxel_um=.398,imaged_thickness_um=252*.398,nominal_coating_thickness_um=160,physical_extent_fraction_of_nominal_thickness=252*.398/160,source_sha256={k:sha(v) for k,v in SOURCES.items()},AM_masks_identical=True,octant_split_voxel=126,largest_ROI_coverage_fraction=8*largest**3/252**3 if largest else 0,blocks_are_full_image_tiles=largest==126,normal_boundaries='unit-normalized concentration reservoirs at opposing voxel faces',primary_side_BC='insulating',sensitivity_side_BC='periodic;not a full-periodic corrector',AM_and_CBD_impermeable=True,D0_assigned=False,existing_solver_path=str((B/'pore_fvm.py').relative_to(ROOT)),existing_solver_sha256=sha(B/'pore_fvm.py'),reuse_solver_unchanged=True,numerical=dict(CG_rtol=1e-8,max_iterations=3000,max_unknowns=1_500_000,max_seconds_per_solve=90,total_execution_budget_seconds=1800,conservative_time_accounting='sum of parent-measured worker wall time,including startup and source reading;persisted across resume',minimum_remaining_seconds_to_start=92,live_memory_fraction_limit=.5,resource_poll_seconds=.05,physical_flux_relative_limit=2e-5,energy_flux_relative_limit=2e-5,concentration_range=[-1e-7,1+1e-7]),memory_estimator=dict(formula='192MiB +600*accessible_voxel_count+48*ROI_voxel_count bytes',interpretation='conservative solver-process planning estimate;actual RSS is monitored independently;not a mathematical allocation bound',full252_estimated_peak_bytes=full_est,full252_unknown_upper_bound=full_n,full252_allowed=False,available_at_registration_bytes=available,physical_RAM_bytes=mem.total,CPU_count=os.cpu_count(),free_disk_bytes=shutil.disk_usage(OUT).free),criteria=dict(size='abs(f_large-f_small)/max(abs(f_large),abs(f_small))<=.05 for every block/direction',location='(max-min)/max<=.05 in every direction across all8largest blocks',BC='symmetric relative difference<=.05 for every paired block/direction',CBD='symmetric relative difference<=.05 for every paired block/direction;otherwise retain separate reconstruction-conditioned results',standard_deviation='sample descriptive SD,ddof=1;not inferential uncertainty',no_inferential_CIs=True,numerical_acceptance_required_for_all_promoted_cases=True,whole_coating_qualified=False),segmentation=dict(octants=['O000','O111'],scenarios=['occluded_one_voxel','dilate_pore_into_CBD'],AM_dilation_permitted=False,execute_only_after_all_required_cases_attempted_and_primary_cases_accepted=True,budget_gate='remaining wall allowance at least92s and projected12-case cost within allowance;no expansion beyond12cases'),planned_case_counts=case.stage.value_counts().to_dict() if len(case) else {},preregistration_file_hashes={n:sha(OUT/n) for n in ['roi_sampling_manifest.csv','case_manifest.csv','ROI_resource_estimates.csv','source_registry.csv']},no_training=True,no_atomic_or_PFM_simulations=True,no_commits_or_pushes=True)
    dest.write_text(json.dumps(protocol,indent=2)+'\n');log('sampling_preregistered',largest_ROI_vox=largest,sizes=sizes,cases=len(case),protocol_sha256=sha(dest),source_thickness_um=252*.398);print(json.dumps({k:protocol[k] for k in ['largest_ROI_vox','native_ROI_sizes','largest_ROI_coverage_fraction','planned_case_counts','memory_estimator']},indent=2))
if __name__=='__main__':main()
