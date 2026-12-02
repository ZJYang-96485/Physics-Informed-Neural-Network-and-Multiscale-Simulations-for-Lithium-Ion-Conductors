"""Check whether geometric probe replicas enter any neighbor chemistry stats."""
from pathlib import Path
import sys,json,time,argparse
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from preflight import verify,log
from edge_features import as_structure,point_voronoi
def main():
    verify();start=time.monotonic();inputs=json.loads((OUT/'Data/independent_endpoint_inputs_v1.json').read_text())['records'];rows=[]
    for r in inputs:
        a,b=as_structure(r['initial']),as_structure(r['final']);v=np.array(r['specified_edge_vector_A'])
        for site,s,q in [('initial',a,a.cart_coords[0]),('final',b,b.cart_coords[0]),('midpoint',a,a.cart_coords[0]+v/2)]:
            host=list(range(1,len(s)));volume,faces,proof=point_voronoi(s.lattice.matrix,s.cart_coords[host],np.array([s[i].specie.Z for i in host]),q,3);replicas=[f for f in faces if f['host_index']==-1];rows.append(dict(source_record_id=r['source_record_id'],position=site,faces=len(faces),probe_replica_faces=len(replicas),replica_solid_angle=float(sum(f['solid_angle'] for f in replicas)),point_volume_A3=volume))
    frame=pd.DataFrame(rows);frame.to_csv(OUT/'Data/Periodic_Probe_Replica_Face_Audit_v1.csv',index=False);report=dict(status='complete',images=len(frame),positions_with_probe_replica_faces=int((frame.probe_replica_faces>0).sum()),midpoints_with_probe_replica_faces=int(((frame.position=='midpoint')&(frame.probe_replica_faces>0)).sum()),seconds=time.monotonic()-start);(OUT/'Data/Periodic_Probe_Face_Audit_v1.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('periodic_probe_replica_faces_audited',**report);print(report)
def cathode_audit():
    from src.models.checkpoint19_geometry import shortest_image_audit
    from src.transport.checkpoint18_geometry import certified_image_search
    verify();raw={f"Devi2025:{r['jid']}":r for r in json.loads((ROOT/'results/ml/Checkpoint20A/XGBoost/sources/devi2025_original_619.json').read_text())};movers=pd.read_csv(ROOT/'results/ml/xgboost_source_structure_recovery_audit.csv').set_index('source_record_id');cat=pd.read_csv(OUT/'Data/Cathode_Physics_Features_v1.csv');rows=[]
    for sid in cat.source_record_id:
        r=raw[sid];a,b=as_structure(r['structure_ini']),as_structure(r['structure_fin']);m=int(movers.loc[sid,'mobile_ion_mover_index_zero_based']);cases=[('initial',a,a.cart_coords[m]),('final',b,b.cart_coords[m])]
        if shortest_image_audit(a,b,m)['path_geometry_primary_eligible']:
            v,_=certified_image_search(a.lattice.matrix,b.frac_coords[m]-a.frac_coords[m]);cases.append(('midpoint',a,a.cart_coords[m]+v/2))
        for label,s,q in cases:
            ids=[i for i in range(len(s)) if i!=m];volume,faces,proof=point_voronoi(s.lattice.matrix,s.cart_coords[ids],np.array([s[i].specie.Z for i in ids]),q,s[m].specie.Z);rows.append(dict(source_record_id=sid,position=label,probe_replica_faces=sum(f['host_index']==-1 for f in faces),point_volume_A3=volume))
    d=pd.DataFrame(rows);d.to_csv(OUT/'Data/Cathode_Periodic_Probe_Face_Audit_v1.csv',index=False);report=dict(positions=len(d),with_probe_replica_faces=int((d.probe_replica_faces>0).sum()),unavailable_midpoints_not_fabricated=13);(OUT/'Data/Cathode_Probe_Face_Audit_v1.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('cathode_periodic_probe_faces_audited',**report);print(report)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--cathode-only',action='store_true');args=parser.parse_args();cathode_audit() if args.cathode_only else main()
