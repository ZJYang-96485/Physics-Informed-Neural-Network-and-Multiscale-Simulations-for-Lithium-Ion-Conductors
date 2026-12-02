"""Remove a verified single configuration-origin gauge from BVSE frames.

Preserve v1's intentionally strict uncentered audit and its separate paired-
preconditioner control. Do not relax atom/order/cell or path-identity gates.
"""
from pathlib import Path
import sys,json,io,zipfile,time
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Structure
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT)]
from preflight import sha,verify,log
from src.transport.checkpoint18_geometry import certified_batch_image_search

def main():
    verify();start=time.monotonic();dest=OUT/'IonPath_ALIGNN/TransferPilot';first=pd.read_csv(dest/'BVSE_source_geometry_audit_v1.csv');wanted=set(first.edge_id);old=pd.read_csv(dest/'pilot_population_v1.csv');dft=old[old.fidelity=='DFT'].copy();meta=pd.read_csv(OUT/'Data/LiTraj_BVSE122k_Index_v1.csv').set_index('edge_id');parents={m:Structure.from_dict(v) for m,v in json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text()).items()};rows=[];aud=[]
    with zipfile.ZipFile(OUT/'Data/sources/nebBVSE122k.zip') as z:
        for member in [n for n in z.namelist() if n.endswith('.xyz')]:
            with io.TextIOWrapper(z.open(member)) as f:
                while line:=f.readline():
                    n=int(line);header=f.readline();body=[f.readline() for _ in range(n)];edge=next(s.split('=',1)[1] for s in header.split() if s.startswith('edge_id='))
                    if edge not in wanted:continue
                    a=read(io.StringIO(line+header+''.join(body)),format='extxyz');r=meta.loc[edge];p=parents[r.material_id];symbols=a.get_chemical_symbols();real=[i for i,s in enumerate(symbols) if s!='X'];xx=[i for i,s in enumerate(symbols) if s=='X'];ok=len(xx)==1 and len(real)==len(p) and [symbols[i] for i in real]==[s.specie.symbol for s in p] and np.allclose(a.cell.array,p.lattice.matrix,atol=1e-6,rtol=0)
                    if not ok:aud.append(dict(edge_id=edge,verified=False,reason='parent cell/atom-order correspondence not established;no supercell equivalence assumed'));continue
                    origin=a.positions[real[0]]-p.cart_coords[0];delta=(a.positions[real]-origin-p.cart_coords)@np.linalg.inv(p.lattice.matrix);v,_,_=certified_batch_image_search(p.lattice.matrix,delta);err=float(np.linalg.norm(v,axis=1).max());parts=edge.split('_');i,j=int(parts[1]),int(parts[2]);off=np.array(list(map(int,parts[3:])));vec=p.cart_coords[j]+off@p.lattice.matrix-p.cart_coords[i];mid=p.cart_coords[i]+vec/2;v,_,_=certified_batch_image_search(p.lattice.matrix,((a.positions[xx[0]]-origin-mid)@np.linalg.inv(p.lattice.matrix)).reshape(1,3));cerr=float(np.linalg.norm(v));good=err<1e-5 and cerr<1e-5 and np.isclose(a.info['em'],r.em,rtol=0,atol=1e-10);aud.append(dict(edge_id=edge,verified=bool(good),coordinate_error_A=err,centroid_error_A=cerr,global_origin_A=json.dumps(origin.tolist()),reason='single global shift independently verifies every real atom and virtual midpoint;target energies not used'))
                    if good:
                        g=dft[dft.material_id==r.material_id].structure_group.iloc[0];assert set(dft[dft.material_id==r.material_id].role)=={'train'}
                        rows.append(dict(source_record_id='LiTrajBVSE122k:'+edge,material_id=r.material_id,structure_group=g,role='BVSE_train',fidelity='BVSE',edge_id=edge,source_index=i,target_index=j,offset=json.dumps(off.tolist()),midpoint_cart_A=json.dumps(mid.tolist()),edge_length_A=float(np.linalg.norm(vec)),target_eV=float(r.em)))
    pd.DataFrame(aud).to_csv(dest/'BVSE_source_geometry_audit_v2.csv',index=False);assert len(rows)>=32
    result=pd.concat([dft,pd.DataFrame(rows)],ignore_index=True);result.to_csv(dest/'pilot_population_v2.csv',index=False);train=set(dft[dft.role=='train'].structure_group);held=set(dft[dft.role!='train'].structure_group);assert not set(pd.DataFrame(rows).structure_group)&held
    report=dict(status='GO_bounded_nebBVSE122k_readout_pretraining_pilot',verified_BVSE122k_paths=len(rows),verified_BVSE122k_parent_groups=pd.DataFrame(rows).structure_group.nunique(),DFT_paths=len(dft),examined=len(aud),quarantined=len(aud)-len(rows),origin_gauge_removed_not_structure_fitted=True,not_all122k_verified=True,no_validation_or_test_BVSE_supervision=True,prior_paired_preconditioner_control_preserved=True,population_sha256=sha(dest/'pilot_population_v2.csv'),seconds=time.monotonic()-start)
    (dest/'population_manifest_v2.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('BVSE_origin_integrity_v2',**report);print(report)
if __name__=='__main__':main()
