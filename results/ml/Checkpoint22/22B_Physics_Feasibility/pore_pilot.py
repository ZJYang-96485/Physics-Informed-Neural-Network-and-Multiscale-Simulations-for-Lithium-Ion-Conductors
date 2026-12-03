"""Bounded NLR1-UNCAL geometry and normalized diffusion feasibility study.

Whole-volume geometry and native-resolution finite ROIs are separately labeled.
No seven-condition sweep;no material D0/ionic conductivity is assigned.
"""
from pathlib import Path
import sys,time,json,gc,hashlib
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from PIL import Image
from scipy import ndimage as ndi
from preflight import OUT,ROOT,A,verify,log,sha
from pore_fvm import connectivity,solve,SIX

H=.398

def load_tiff(path):
    with Image.open(path) as im:
        arr=np.empty((im.n_frames,im.height,im.width),np.uint8)
        for k in range(im.n_frames):im.seek(k);arr[k]=np.asarray(im)
    return arr

def volumes():
    result={
      'binary_combined':dict(path=A/'sources/nmc-1-uncal-blackisporepluscbd.tif',expected=(367,581,613),definition='combined pore+CBD accessibility;not pure pore'),
      'three_phase_w001':dict(path=A/'sources/nmc-1-uncal-withcbd-w001-binarized.tif',expected=(252,252,252),definition='segmented pore with reconstructed CBD omega0.01'),
    }
    p=OUT/'sources/nmc-1-uncal-withcbd-w099-binarized.tif'
    if p.exists():result['three_phase_w099']=dict(path=p,expected=(252,252,252),definition='segmented pore with reconstructed CBD omega0.99')
    for name,v in result.items():
        v['array']=load_tiff(v['path']);assert v['array'].shape==v['expected'];assert set(np.unique(v['array']))==({0,1} if name=='binary_combined' else {0,1,2});v['sha256']=sha(v['path'])
    match=dict(existing_binary_vs_three_phase_registered=False,comparison='not attempted;different crop sizes/source domains')
    if 'three_phase_w099' in result:
        a=result['three_phase_w001']['array'];b=result['three_phase_w099']['array'];same=bool(np.array_equal(a==1,b==1));match.update(w001_w099_same_shape=a.shape==b.shape,active_material_mask_identical=same,active_material_mismatched_voxels=int(np.count_nonzero((a==1)!=(b==1))),pores_reassigned_voxels=int(np.count_nonzero(a!=b)),paired_comparison_permitted=same,evidence='matching source condition/crop dimensions and bitwise identical AM voxel mask;valid registered reconstruction comparison,not experimental CBD truth')
    (OUT/'reconstruction_registration_audit.json').write_text(json.dumps(match,indent=2)+'\n')
    notice=A/'sources/NLR_complete_data_software_notice.txt';(OUT/'sources').mkdir(exist_ok=True);(OUT/'sources/NLR_complete_data_software_notice.txt').write_bytes(notice.read_bytes())
    return result,match

def origin(shape,size,relative=(.5,.5,.5)):
    return tuple(max(0,min(n-size,int(n*r-size/2))) for n,r in zip(shape,relative))

def crop(arr,start,size):return arr[tuple(slice(s,s+size) for s in start)]

def interface_areas(a):
    result={};V=a.size*H**3
    for left,right in [(0,1),(0,2),(1,2)]:
        count=0
        for axis in range(3):
            s=[slice(None)]*3;t=s.copy();s[axis]=slice(None,-1);t[axis]=slice(1,None);x,y=a[tuple(s)],a[tuple(t)];count+=int(np.count_nonzero(((x==left)&(y==right))|((x==right)&(y==left))))
        result[f'interface_{left}_{right}_um_inv']=count*H**2/V
    return result

def distance_metrics(arr,start,size,phase_mask):
    halo=40;lo=tuple(max(0,s-halo) for s in start);hi=tuple(min(n,s+size+halo) for n,s in zip(arr.shape,start));sub=arr[tuple(slice(l,h) for l,h in zip(lo,hi))];mask=phase_mask(sub);d=ndi.distance_transform_edt(mask,sampling=H)
    local=tuple(slice(s-l,s-l+size) for s,l in zip(start,lo));core=d[local];core_mask=phase_mask(crop(arr,start,size));coords=np.indices(core.shape);window_distance=np.minimum.reduce([np.minimum(coords[a]+start[a]-lo[a]+.5,hi[a]-start[a]-coords[a]-.5)*H for a in range(3)])
    valid=core_mask&(core<=window_distance);vals=core[valid]
    result=dict(distance_domain_zyx=list(sub.shape),distance_definition='voxel-center Euclidean distance to nearest nonaccessible voxel center;not hydraulic radius',boundary_uncensored_fraction=float(valid.sum()/max(1,core_mask.sum())),clearance_mean_um=float(vals.mean()) if len(vals) else None,clearance_p10_um=float(np.quantile(vals,.1)) if len(vals) else None,clearance_median_um=float(np.median(vals)) if len(vals) else None,clearance_p90_um=float(np.quantile(vals,.9)) if len(vals) else None)
    # Maximum clearance threshold that still has an inlet-to-outlet6-connected
    # path;based on halo-verified center distances,not a throat-radius fit.
    levels=np.unique(core[core_mask]);rows=[]
    for axis,name in enumerate(['z','y','x']):
        lower,upper=-1,len(levels)
        while upper-lower>1:
            middle=(lower+upper)//2;info=connectivity(core_mask&(core>=levels[middle]))
            if info['percolates_'+name]:lower=middle
            else:upper=middle
        rows.append(dict(axis=name,max_percolating_center_clearance_um=float(levels[lower]) if lower>=0 else 0.,definition='widest6-connected clearance threshold within this finite ROI;not a physical pore-throat radius'))
    return result,rows

def main():
    verify();protocol=json.loads((OUT/'physics_protocol_v1.json').read_text());test=json.loads((OUT/'new_physics_tests.json').read_text());assert test['successful'];start=time.monotonic();vols,registration=volumes();geometry=[];interfaces=[];distances=[];bottlenecks=[];records=[];cache={};solver_seconds=0.
    for name,v in vols.items():
        a=v['array'];masks={'AM':a==1,'combined_pore_CBD':a==0} if name=='binary_combined' else {'AM':a==1,'segmented_pore':a==0,'reconstructed_CBD':a==2,'pore_like_CBD_scenario':a!=1}
        for phase,mask in masks.items():
            info=connectivity(mask);geometry.append(dict(volume=name,source_file=str(v['path'].relative_to(ROOT)),source_sha256=v['sha256'],shape_zyx_json=json.dumps(a.shape),voxel_um=H,phase=phase,evidence='experimental CT segmentation' if phase=='AM' or name=='binary_combined' else 'model-dependent3-phase segmentation/reconstruction',**info));del mask;gc.collect()
        interfaces.append(dict(volume=name,scope='whole acquired volume;internal voxel-face interfaces;not smooth continuum area',**interface_areas(a)));print('geometry',name,flush=True)
        st=origin(a.shape,96);d,rows=distance_metrics(a,st,96,lambda x:x==0);distances.append(dict(volume=name,origin_zyx_json=json.dumps(st),ROI_size_vox=96,**d));bottlenecks.extend(dict(volume=name,origin_zyx_json=json.dumps(st),ROI_size_vox=96,**row) for row in rows)
    def persist():
        pd.DataFrame(records).to_csv(OUT/'pore_transport_results.csv',index=False)
    def calculate(volume,size=96,center=(.5,.5,.5),scenario='base',bc='insulating',refine=1,rtol=1e-8,purpose='primary',force=False,save_field=False):
        nonlocal solver_seconds
        v=vols[volume];st=origin(v['array'].shape,size,center);a=crop(v['array'],st,size)
        if scenario=='base':mask=a==0
        elif scenario=='pore_like_CBD':mask=a!=1
        elif scenario=='occluded_one_voxel':mask=ndi.binary_erosion(a==0,structure=SIX,border_value=1)
        elif scenario=='dilate_pore_into_CBD':mask=ndi.binary_dilation(a==0,structure=SIX)&(a!=1)
        elif scenario=='dilated_binary':mask=ndi.binary_dilation(a==0,structure=SIX)
        else:raise ValueError(scenario)
        if refine!=1:
            for axis in range(3):mask=mask.repeat(refine,axis=axis)
        digest=hashlib.sha256(mask.tobytes()).hexdigest()
        for axis,name in enumerate(['z','y','x']):
            key=(volume,st,size,scenario,bc,refine,rtol,axis);label=f'{volume}:{size}:{st}:{scenario}:{bc}:r{refine}:tol{rtol}:{name}'
            if key in cache and not force:continue
            if solver_seconds>protocol['bounds']['max_solver_seconds_total']:
                records.append(dict(case_id=label,purpose=purpose,status='not_run_total_solver_budget',accepted=False,volume=volume,axis=name,native_ROI_vox=size,scenario=scenario,side_bc=bc,numerical_refinement=refine,rtol=rtol,factor=np.nan));persist();continue
            r=solve(mask.astype(float),axis,bc,rtol=rtol,maxiter=protocol['bounds']['max_iterations'],max_seconds=protocol['bounds']['max_seconds_per_solve'],max_unknowns=protocol['bounds']['max_linear_unknowns'],return_field=save_field and axis==0)
            field=r.pop('field',None);solver_seconds+=r['seconds'];row=dict(case_id=label,purpose=purpose,volume=volume,scenario=scenario,origin_zyx_json=json.dumps(st),native_ROI_vox=size,physical_ROI_um=size*H,numerical_refinement=refine,numerical_spacing_um=H/refine,axis=name,axis_meaning={'z':'through_thickness','y':'in_plane2','x':'in_plane1'}[name],source_file=str(v['path'].relative_to(ROOT)),source_sha256=v['sha256'],mask_sha256=digest,**r);records.append(row);cache[key]=row;persist()
            if field is not None:np.savez_compressed(OUT/'primary_z_concentration_slice.npz',concentration=field[:,field.shape[1]//2,:],mask=mask[:,mask.shape[1]//2,:],voxel_um=H/refine)
            print('solve',purpose,volume,size,scenario,bc,refine,name,round(r['factor'],6),r['status'],round(r['seconds'],2),flush=True)
    # Native resolution ROI/RVE study;each file's domain kept independent.
    for volume in ['binary_combined','three_phase_w001']:
        for size in protocol['native_ROI_sizes_vox']:calculate(volume,size,purpose='ROI_size',save_field=volume=='three_phase_w001' and size==96)
        for center in [( .3,.3,.3),(.7,.7,.7)]:calculate(volume,72,center,purpose='ROI_location')
        calculate(volume,96,bc='periodic',purpose='boundary_condition')
    # Paired reconstruction sensitivity only after a verified common AM mask.
    if registration.get('paired_comparison_permitted'):
        calculate('three_phase_w099',96,purpose='paired_CBD_reconstruction')
    calculate('three_phase_w001',96,scenario='pore_like_CBD',purpose='CBD_accessibility_assumption')
    for scenario in ['occluded_one_voxel','dilate_pore_into_CBD']:calculate('three_phase_w001',96,scenario=scenario,purpose='segmentation_stress')
    for scenario in ['occluded_one_voxel','dilated_binary']:calculate('binary_combined',96,scenario=scenario,purpose='segmentation_stress')
    # Solver stopping tolerance,then discretization of the SAME staircase geometry.
    for tol in [1e-5,1e-10]:calculate('three_phase_w001',96,rtol=tol,purpose='solver_tolerance')
    for refine in [1,2,3]:calculate('three_phase_w001',32,refine=refine,purpose='numerical_grid_refinement')
    pd.DataFrame(geometry).to_csv(OUT/'geometry_phase_connectivity.csv',index=False);pd.DataFrame(interfaces).to_csv(OUT/'geometry_internal_interface_area.csv',index=False);pd.DataFrame(distances).to_csv(OUT/'geometry_distance_summary.csv',index=False);pd.DataFrame(bottlenecks).to_csv(OUT/'geometry_bottleneck_proxies.csv',index=False)
    # Explicit numerical and RVE decisions;no promotion based on favorable cases.
    data=pd.DataFrame(records);gates=[]
    def compare(label,a,b,limit):
        delta=abs(a-b)/max(abs(a),abs(b),1e-30);gates.append(dict(gate=label,value=delta,limit=limit,passed=bool(np.isfinite(delta) and delta<=limit),definition='absolute difference divided by larger absolute value;missing runs fail gate'))
    for volume in ['binary_combined','three_phase_w001']:
        for axis in ['z','y','x']:
            sel=data[(data.volume==volume)&(data.axis==axis)];sizes=sel[sel.purpose=='ROI_size'].set_index('native_ROI_vox');compare(f'RVE_size:{volume}:{axis}',sizes.loc[72,'factor'],sizes.loc[96,'factor'],.05)
            loc=sel[(sel.purpose.isin(['ROI_size','ROI_location']))&(sel.native_ROI_vox==72)].factor;gates.append(dict(gate=f'RVE_location:{volume}:{axis}',value=float((loc.max()-loc.min())/max(loc.max(),1e-30)),limit=.05,passed=bool((loc.max()-loc.min())/max(loc.max(),1e-30)<=.05),definition='range over three predetermined locations divided by largest value'))
    for axis in ['z','y','x']:
        sel=data[(data.volume=='three_phase_w001')&(data.axis==axis)];ref=sel[sel.purpose=='numerical_grid_refinement'].set_index('numerical_refinement');compare('grid_refinement_2_to_3:'+axis,ref.loc[2,'factor'],ref.loc[3,'factor'],.03)
        tol=sel[sel.purpose=='solver_tolerance'].set_index('rtol');compare('solver_tolerance_1e-5_to_1e-10:'+axis,tol.loc[1e-5,'factor'],tol.loc[1e-10,'factor'],1e-3)
    pd.DataFrame(gates).to_csv(OUT/'pore_convergence_gates.csv',index=False)
    result=dict(status='bounded_pore_feasibility_complete',solver_cases=len(records),accepted_numerical_cases=int(data.accepted.sum()),unaccepted_cases=data.loc[~data.accepted,'case_id'].tolist(),solver_seconds=solver_seconds,total_seconds=time.monotonic()-start,full_native_volumes_solved=False,whole_volume_geometry_analyzed=True,registered_reconstruction_comparison=registration.get('paired_comparison_permitted',False),RVE_all_tests_pass=all(g['passed'] for g in gates if g['gate'].startswith('RVE')),grid_refinement_all_pass=all(g['passed'] for g in gates if g['gate'].startswith('grid')),absolute_material_D_or_sigma_assigned=False,scope='finite native-resolution ROIs with explicit boundary/scenario assumptions;not measured electrode transport')
    (OUT/'pore_pilot_summary.json').write_text(json.dumps(result,indent=2)+'\n');log('pore_pilot_complete',**result);verify();print(json.dumps(result,indent=2))
if __name__=='__main__':main()
