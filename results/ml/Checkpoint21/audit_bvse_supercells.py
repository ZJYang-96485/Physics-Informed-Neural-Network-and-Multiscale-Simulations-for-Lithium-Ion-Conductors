"""Verify known-parent BVSE frames with explicit integer supercell identities.

Coordinate identity plus unique translation cosets proves the repeated parent;
formula similarity is never evidence. This does not equate optimized labels.
"""
from pathlib import Path
import sys,json,io,time,zipfile,hashlib
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Structure
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT)]
from preflight import verify,sha,log
from src.transport.checkpoint18_geometry import certified_batch_image_search

def main():
    verify();start=time.monotonic();parents={m:Structure.from_dict(v) for m,v in json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text()).items()};index=pd.read_csv(OUT/'Data/LiTraj_BVSE122k_Index_v1.csv');index=index[index.material_id.isin(parents)].set_index('edge_id');groups=pd.read_csv(OUT/'Data/LiTraj_Structure_Manifest.csv').set_index('material_id').structure_equivalence_group;wanted=set(index.index);rows=[]
    with zipfile.ZipFile(OUT/'Data/sources/nebBVSE122k.zip') as z:
        for member in [n for n in z.namelist() if n.endswith('.xyz')]:
            with io.TextIOWrapper(z.open(member)) as f:
                while line:=f.readline():
                    n=int(line);header=f.readline();body=[f.readline() for _ in range(n)];edge=next(s.split('=',1)[1] for s in header.split() if s.startswith('edge_id='))
                    if edge not in wanted:continue
                    raw=line+header+''.join(body);a=read(io.StringIO(raw),format='extxyz');r=index.loc[edge];p=parents[r.material_id];symbol=a.get_chemical_symbols();real=[i for i,s in enumerate(symbol) if s!='X'];xx=[i for i,s in enumerate(symbol) if s=='X'];T=a.cell.array@np.linalg.inv(p.lattice.matrix);integer=np.rint(T).astype(int);det=int(round(np.linalg.det(integer)));cellok=np.max(abs(T-integer))<1e-6 and det>=1 and len(real)==det*len(p) and len(xx)==1;parts=edge.split('_');i,j=int(parts[1]),int(parts[2]);offset=np.array(list(map(int,parts[3:])));pathok=i<len(p) and j<len(p) and p[i].specie.symbol=='Li' and p[j].specie.symbol=='Li';orderok=cellok and [symbol[k] for k in real]==[p[k%len(p)].specie.symbol for k in range(len(real))];good=False;err=cerr=np.nan;cosetsok=False;origin=None
                    if orderok and pathok:
                        origin=a.positions[real[0]]-p.cart_coords[0];siteindex=np.arange(len(real))%len(p);delta=(a.positions[real]-origin-p.cart_coords[siteindex])@np.linalg.inv(p.lattice.matrix);v,_,_=certified_batch_image_search(p.lattice.matrix,delta);err=float(np.linalg.norm(v,axis=1).max());integertranslations=np.rint(delta).astype(int);cosets=np.mod(integertranslations@np.linalg.inv(integer),1.);cosets[np.isclose(cosets,1.,atol=1e-7,rtol=0)]=0.;cosets=np.round(cosets,6);cosetsok=all(len(set(map(tuple,cosets[siteindex==q])))==det for q in range(len(p)));mid=(p.cart_coords[i]+p.cart_coords[j]+offset@p.lattice.matrix)/2;v,_,_=certified_batch_image_search(p.lattice.matrix,((a.positions[xx[0]]-origin-mid)@np.linalg.inv(p.lattice.matrix)).reshape(1,3));cerr=float(np.linalg.norm(v));good=err<1e-5 and cerr<1e-5 and cosetsok and np.isclose(a.info['em'],r.em,atol=1e-10,rtol=0)
                    rows.append(dict(edge_id=edge,material_id=r.material_id,structure_equivalence_group=groups[r.material_id],source_member=member,source_frame_sha256=hashlib.sha256(raw.encode()).hexdigest(),integer_supercell_matrix=json.dumps(integer.tolist()),supercell_multiplier=det,parent_n_atoms=len(p),source_real_n_atoms=len(real),cell_identity_verified=bool(cellok),species_order_verified=bool(orderok),coordinate_max_error_A=err,unique_translation_cosets_verified=cosetsok,centroid_error_mod_parent_A=cerr,source_edge_Li_sites_verified=bool(pathok),pretraining_geometry_eligible=bool(good),optimized_BVSE_DFT_path_equivalence_verified=False,paired_C_scalar_substitution_permitted=False,source_frame_is_complete_optimized_path=False,global_origin_A=json.dumps(origin.tolist()) if origin is not None else None))
                    if len(rows)%2000==0:print('Known-parent BVSE supercell audit',len(rows),'/',len(wanted),flush=True)
    result=pd.DataFrame(rows);assert set(result.edge_id)==wanted;result.to_csv(OUT/'Data/BVSE_Known_Parent_Supercell_Audit_v1.csv',index=False);report=dict(status='complete',examined=len(result),source_parent_IDs=result.material_id.nunique(),eligible_pretraining_frames=int(result.pretraining_geometry_eligible.sum()),eligible_parent_groups=result[result.pretraining_geometry_eligible].structure_equivalence_group.nunique(),exact_optimized_BVSE_DFT_label_merges=0,no_model_retrained_from_this_audit=True,centroid_is_not_full_path_direction_certificate=True,source_code_definition='ions0.4.1 Edge.superedge repeats parent;centroid is endpoint average;actual release generator version not proven',seconds=time.monotonic()-start,output_sha256=sha(OUT/'Data/BVSE_Known_Parent_Supercell_Audit_v1.csv'))
    (OUT/'Data/BVSE_Supercell_Audit_Manifest_v1.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('BVSE_supercell_geometry_audited',**report);print(report)
if __name__=='__main__':main()
