"""Task D only: highest-energy archived DFT geometry is post-target information."""
from pathlib import Path
import io,sys,time,json,zipfile
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Structure
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from preflight import DFT_ARCHIVE,verify,sha,log
from edge_features import site_features
from learning import Fitted,metrics,FIT_LOG,PARTITIONS

def main():
    verify();started=time.monotonic();folder=OUT/'XGBoost/TaskD';folder.mkdir(exist_ok=True)
    if (folder/'evaluation_manifest.json').exists():raise FileExistsError('Preserve TaskD')
    paths=pd.read_csv(OUT/'Data/LiTraj_Path_Manifest.csv');rows=[];cert=[]
    with zipfile.ZipFile(DFT_ARCHIVE) as z:
        for r in paths.itertuples():
            images=read(io.StringIO(z.read(r.DFT_member).decode()),index=':',format='extxyz');energy=np.array([a.get_potential_energy() for a in images]);peak=int(np.argmax(energy));a=images[peak]
            s=Structure(a.cell.array,a.get_chemical_symbols(),a.positions,coords_are_cartesian=True);v,p=site_features(s,0,s.cart_coords[0]);rows.append(dict(source_record_id=r.source_record_id,**{'post_DFT_peak_'+k:value for k,value in v.items()}));cert.append(dict(source_record_id=r.source_record_id,peak_image_index=peak,peak_is_internal=0<peak<len(images)-1,peak_is_converged_transition_state=False,proof=p))
    features=pd.DataFrame(rows);features.to_csv(folder/'post_target_features_v1.csv',index=False)
    (folder/'post_target_geometry_certificates.json').write_text(json.dumps(cert,separators=(',',':'))+'\n')
    data=pd.read_csv(OUT/'Data/LiTraj_Physics_Features_v1.csv').merge(features,on='source_record_id',validate='one_to_one').set_index('source_record_id',drop=False);data['structure_equivalence_group']=data.structure_group
    protocol=json.loads((OUT/'XGBoost/training_protocol.json').read_text());recipe=protocol['endpoint_recipes']['XGB_shallow'];blocks=protocol['feature_blocks'];selected=['post_DFT_peak_'+k for k in ['voronoi_A3','anion_min_A','anion_proxy_CN_3p0','radial_distortion','Q4','face_effective_CN','covalent_radius_A_solid_angle_mean','electronegativity_solid_angle_mean','H1_persistence_max_A']];blocks=blocks|dict(retrospective=blocks['Combined_Physics']+selected)
    splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');splits=splits[splits.validation=='structure_equivalence_5fold'];pred=[];summary=[]
    for s in splits.itertuples():
        train=data.loc[s.train_ids.split(';')].copy();test=data.loc[s.test_ids.split(';')].copy();train['fit_group']=train.structure_equivalence_group;test['fit_group']=test.structure_equivalence_group
        assert not set(train.fit_group)&set(test.fit_group)
        for label,block in [('endpoint_fixed_control','Combined_Physics'),('post_target_geometry','retrospective')]:
            fit=Fitted(recipe|dict(feature_block=block),blocks,'D:'+s.split_id+':'+label).fit(train)
            for r,p in zip(test.itertuples(),fit.predict(test)):pred.append(dict(task='D_retrospective',validation=s.validation,split_id=s.split_id,model_id=label,source_record_id=r.source_record_id,evaluation_group=r.structure_equivalence_group,actual_eV=r.target_eV,prediction_eV=float(p)))
    frame=pd.DataFrame(pred);frame.to_csv(folder/'fold_predictions.csv',index=False)
    for m,p in frame.groupby('model_id'):summary.append(dict(task='D_retrospective',model_id=m,**metrics(p.actual_eV,p.prediction_eV,p.evaluation_group)))
    pd.DataFrame(summary).to_csv(folder/'model_comparison.csv',index=False)
    pd.DataFrame([dict(feature_name=k,units='see suffix and source site-feature registry',classification='post_target_explanatory_only',requires='completed target DFT trajectory',pre_NEB_usable=False,warning='actual highest-energy image;no certified saddle convergence') for k in selected]).to_csv(folder/'post_target_feature_registry.csv',index=False)
    (folder/'fit_lineage.json').write_text(json.dumps(dict(fits=FIT_LOG,partitions=PARTITIONS),indent=2)+'\n')
    manifest=dict(status='complete',task='D_ONLY',n_paths=len(data),n_groups=data.structure_group.nunique(),seconds=time.monotonic()-started,highest_energy_geometry_requires_target_calculation=True,available_before_NEB=False,actual_peak_not_geometric_midpoint=True,peak_not_certified_saddle=True,source_sha256=sha(DFT_ARCHIVE),output_sha256={p.name:sha(p) for p in folder.glob('*.csv')})
    (folder/'evaluation_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');verify();log('retrospective_TaskD_complete',**manifest);print(pd.DataFrame(summary).to_string(index=False))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
