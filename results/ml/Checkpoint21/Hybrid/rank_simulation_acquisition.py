"""Auditable prospective geometry acquisition and retrospective revalidation.

No new simulation, synthesis claim, conductivity estimate or unlabeled DFT
prediction is fabricated. Existing-DFT discrepancies are retrospective only.
"""
from pathlib import Path
import sys,json,time
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.neighbors import NearestNeighbors
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT),str(OUT/'XGBoost')]
from preflight import verify,sha,log
from edge_features import segment_clearance
from src.transport.checkpoint18_geometry import PeriodicEdge,enumerate_edges,symmetry_site_maps,symmetry_orbit

def main():
    verify();start=time.monotonic();dest=OUT/'Hybrid';paths=pd.read_csv(OUT/'Data/LiTraj_Path_Manifest.csv');parents={m:Structure.from_dict(v) for m,v in json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text()).items()};pilots=pd.read_csv(ROOT/'results/ml/checkpoint18_cathode_pilot_candidates.csv');candidates=[]
    for p in pilots.itertuples():
        s=parents[p.material_id];ids,edges=enumerate_edges(s,cutoff_A=4.);ops=SpacegroupAnalyzer(s,symprec=.01).get_symmetry_operations();maps=symmetry_site_maps(s,ids,ops,tolerance_A=.02);orbits={min(symmetry_orbit(e,maps)) for e in edges};covered=set()
        for r in paths[paths.material_id==p.material_id].itertuples():
            e=PeriodicEdge(ids.index(r.source_full_parent_index),ids.index(r.target_full_parent_index),(r.periodic_a,r.periodic_b,r.periodic_c));covered.add(min(symmetry_orbit(e,maps)))
        for e in sorted(orbits-covered):
            i,j=ids[e.source],ids[e.target];vector=(s.frac_coords[j]+np.array(e.image)-s.frac_coords[i])@s.lattice.matrix;host=[k for k,x in enumerate(s) if x.specie.symbol!='Li'];skeleton=Structure(s.lattice,['Li']+[s[k].specie for k in host],[s.frac_coords[i]]+[s.frac_coords[k] for k in host]);clearance,proof=segment_clearance(skeleton,0,vector)
            key=p.material_id+'_'+str(i)+'_'+str(j)+'_'+'_'.join(map(str,e.image));candidates.append(dict(candidate_id='ProposedGeometry:'+key,material_id=p.material_id,parent_formula=p.parent_formula,source_full_parent_index=i,target_full_parent_index=j,periodic_a=e.image[0],periodic_b=e.image[1],periodic_c=e.image[2],edge_vector_A=json.dumps(vector.tolist()),edge_length_A=float(np.linalg.norm(vector)),host_only_straight_clearance_A=clearance['segment_clearance_all_A'],host_clearance_certified=proof['certified_sphere_complete'],known_DFT_orbit_covered=False,missing_orbits_within4A=len(orbits-covered),parent_phase_cathode_verified=bool(p.cathode_parent_experimental_coordinates_verified),phase_evidence=p.phase_evidence,cathode_role_evidence=p.cathode_role_evidence,self_hop_requires_explicit_supercell=e.source==e.target,defect_supercell_prepared=False,independent_defect_endpoints_relaxed=False,BVSE_calculation_verified_for_this_new_edge=False,ML_barrier_prediction_eV=np.nan,stability_under_synthesis_verified=False,synthesis_recipe_verified=False,selection_reason='close a missing <=4A symmetry orbit;phase evidence first,then small acquisition set and host geometry;not a predicted optimum'))
    frame=pd.DataFrame(candidates);frame=frame.sort_values(['parent_phase_cathode_verified','missing_orbits_within4A','host_only_straight_clearance_A','candidate_id'],ascending=[False,True,False,True]);frame.insert(0,'rank',np.arange(1,len(frame)+1));frame.to_csv(dest/'prospective_geometric_acquisition_rank.csv',index=False)
    # Existing DFT paths: observed discrepancy can guide quality rechecks,
    # never be advertised as an unmeasured-material prediction.
    b=pd.read_csv(OUT/'XGBoost/TaskB/fold_predictions.csv');c=pd.read_csv(OUT/'XGBoost/TaskC/fold_predictions.csv');b=b[b.validation=='structure_equivalence_5fold'];c=c[c.validation=='structure_equivalence_5fold'];gp=b[b.model_id=='GP'].set_index('source_record_id');xgb=b[b.model_id=='XGB'].set_index('source_record_id');rf=c[c.model_id=='RF'].set_index('source_record_id');rank=paths.set_index('source_record_id').copy();rank['GP_XGB_disagreement_eV']=abs(gp.prediction_eV-xgb.prediction_eV);rank['GP_BVSE_RF_disagreement_eV']=abs(gp.prediction_eV-rf.prediction_eV);rank['GP_conditional_SD_eV']=gp.GP_conditional_SD_eV;rank['observed_BVSE_DFT_discrepancy_eV']=abs(rank.em_bvse-rank.em_dft)
    nfile=OUT/'IonPath_ALIGNN/TaskB/fold_predictions.csv'
    if nfile.exists():
        neural=pd.read_csv(nfile);neural=neural[(neural.validation=='structure_equivalence_5fold')&(neural.model_id=='Gated_Physics')].set_index('source_record_id');rank['neural_XGB_disagreement_eV']=abs(neural.prediction_eV-xgb.prediction_eV)
    features=pd.read_csv(OUT/'Data/LiTraj_Physics_Features_v1.csv').set_index('source_record_id');names=json.loads((OUT/'XGBoost/feature_blocks_v1.json').read_text())['Combined_Physics'];splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');novelty={}
    for s in splits[splits.validation=='structure_equivalence_5fold'].itertuples():
        tr=s.train_ids.split(';');te=s.test_ids.split(';');imputer=SimpleImputer(strategy='median',keep_empty_features=True).fit(features.loc[tr,names]);a=imputer.transform(features.loc[tr,names]);z=imputer.transform(features.loc[te,names]);scale=StandardScaler().fit(a);nn=NearestNeighbors(n_neighbors=1).fit(scale.transform(a));distance=nn.kneighbors(scale.transform(z))[0][:,0];novelty.update(zip(te,distance))
    rank['outer_training_physics_nearest_distance']=pd.Series(novelty);components=['GP_XGB_disagreement_eV','GP_conditional_SD_eV','observed_BVSE_DFT_discrepancy_eV','outer_training_physics_nearest_distance'];rank['revalidation_priority_score']=sum(rank[k].rank(pct=True) for k in components)/len(components);rank['uncertainty_calibrated']=False;rank['scope']='retrospective_existing_DFT_revalidation';rank['reason']='equal-percentile aggregate of disagreement,conditional GP SD,observed BVSE discrepancy,and structure-held-out descriptor novelty;not prospective discovery';rank=rank.sort_values(['revalidation_priority_score','edge_id'],ascending=[False,True]);rank.insert(0,'rank',np.arange(1,len(rank)+1));rank.reset_index().to_csv(dest/'retrospective_DFT_revalidation_rank.csv',index=False)
    # Diversity-first review shortlist: at most one path per coordinate group.
    rank.drop_duplicates('structure_equivalence_group').head(25).reset_index().to_csv(dest/'diverse_revalidation_review_shortlist.csv',index=False)
    report=dict(status='complete',prospective_missing_geometric_orbits=len(frame),prospective_parents=frame.material_id.nunique(),prospective_DFT_labels_created=0,retrospective_records=len(rank),new_simulations_executed=0,no_conductivity_generated=True,ranking_is_not_synthesis_qualification=True,seconds=time.monotonic()-start,outputs={p.name:sha(p) for p in dest.glob('*rank.csv')});(dest/'acquisition_manifest.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('simulation_acquisition_ranked',**report);print(report)
if __name__=='__main__':main()
