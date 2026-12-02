"""Label-independent, structure-purged BVSE transfer pilot construction."""
from pathlib import Path
import sys,json,io,time,zipfile
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Structure
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[2];sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from preflight import sha,verify,log
from edge_features import periodic_cloud
from src.transport.checkpoint18_geometry import certified_batch_image_search

def main():
    verify();started=time.monotonic();dest=OUT/'IonPath_ALIGNN/TransferPilot';dest.mkdir(exist_ok=True)
    if (dest/'pilot_population_v1.csv').exists():raise FileExistsError('Preserve pilot')
    paths=pd.read_csv(OUT/'Data/LiTraj_Path_Manifest.csv');bvse=pd.read_csv(OUT/'Data/LiTraj_BVSE122k_Index_v1.csv');splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');s=splits[(splits.validation=='structure_equivalence_5fold')&(splits.split_id=='fold_1')].iloc[0]
    rng=np.random.default_rng(2101);tr=paths[paths.source_record_id.isin(s.train_ids.split(';'))];te=paths[paths.source_record_id.isin(s.test_ids.split(';'))];groups=rng.permutation(sorted(tr.structure_equivalence_group.unique()));testgroups=rng.permutation(sorted(te.structure_equivalence_group.unique()))[:24];train_groups=set(groups[:96]);val_groups=set(groups[96:120]);test_groups=set(testgroups)
    assert not train_groups&val_groups and not (train_groups|val_groups)&test_groups
    chosen=paths[paths.structure_equivalence_group.isin(train_groups|val_groups|test_groups)].copy();chosen['role']=chosen.structure_equivalence_group.map(lambda g:'train' if g in train_groups else 'validation' if g in val_groups else 'test');parents_raw=json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text());parents={m:Structure.from_dict(parents_raw[m]) for m in chosen.material_id.unique()}
    trainids=set(chosen[chosen.role=='train'].material_id);low=bvse[bvse.material_id.isin(trainids)].copy();low=low.iloc[rng.permutation(len(low))[:1024]].copy();low['source_record_id']='LiTrajBVSE122k:'+low.edge_id;low['role']='BVSE_train';low['structure_equivalence_group']=low.material_id.map(paths.drop_duplicates('material_id').set_index('material_id').structure_equivalence_group)
    # The released low-fidelity file contains parent+nonchemical midpoint X,
    # not a complete optimized trajectory. Verify each admitted source frame.
    wanted=set(low.edge_id);found={};z=zipfile.ZipFile(OUT/'Data/sources/nebBVSE122k.zip')
    for member in [n for n in z.namelist() if n.endswith('.xyz')]:
        with io.TextIOWrapper(z.open(member)) as f:
            while line:=f.readline():
                count=int(line);header=f.readline();body=[f.readline() for _ in range(count)];edge=next(x.split('=',1)[1] for x in header.split() if x.startswith('edge_id='))
                if edge not in wanted:continue
                atoms=read(io.StringIO(line+header+''.join(body)),format='extxyz');mid=atoms.info['material_id'];p=parents[mid];parts=edge.split('_');i,j=int(parts[1]),int(parts[2]);offset=np.array(list(map(int,parts[3:])));symbols=atoms.get_chemical_symbols();isx=[k for k,a in enumerate(symbols) if a=='X'];real=[k for k,a in enumerate(symbols) if a!='X'];ok=len(isx)==1 and len(real)==len(p) and [symbols[k] for k in real]==[x.specie.symbol for x in p] and np.allclose(atoms.cell.array,p.lattice.matrix,atol=1e-6,rtol=0)
                if not ok:
                    found[edge]=dict(source_member=member,atom_order_verified=False,geometry_verified=False,reason='source parent/atom count/cell differs;supercell/path correspondence not established;quarantined from bounded pilot')
                    continue
                residual=(atoms.positions[real]-p.cart_coords)@np.linalg.inv(p.lattice.matrix);v,_,_=certified_batch_image_search(p.lattice.matrix,residual);err=float(np.linalg.norm(v,axis=1).max());centroid=(p.cart_coords[i]+p.cart_coords[j]+offset@p.lattice.matrix)/2;cv,_,_=certified_batch_image_search(p.lattice.matrix,((atoms.positions[isx[0]]-centroid)@np.linalg.inv(p.lattice.matrix)).reshape(1,3));cerr=float(np.linalg.norm(cv));label=float(low.set_index('edge_id').loc[edge,'em']);labelok=np.isclose(atoms.info['em'],label,rtol=0,atol=1e-10)
                found[edge]=dict(source_member=member,atom_order_verified=ok,coordinate_max_error_A=err,centroid_error_A=cerr,index_label_verified=bool(labelok),geometry_verified=bool(ok and err<1e-5 and cerr<1e-5 and labelok),X_removed_before_chemical_graph=True,full_BVSE_energy_profile_available=False)
    assert set(found)==wanted
    low=low[low.edge_id.map(lambda k:found[k]['geometry_verified'])].copy()
    audit=pd.DataFrame([dict(edge_id=k,**v) for k,v in found.items()]);audit.to_csv(dest/'BVSE_source_geometry_audit_v1.csv',index=False)
    gate122k=len(low)>=32
    verified122k_count=len(low)
    if not gate122k:
        # Explicit alternative experiment, not silent replacement of nebBVSE122k.
        # The paired preconditioner has already passed atom/order/edge and
        # original energy-profile verification for every admitted DFT path.
        low=chosen[chosen.role=='train'].copy();low['em']=low.em_bvse;low['role']='BVSE_train';low['source_record_id']='LiTrajBVSEpreconditioner:'+low.edge_id
    rows=[]
    for fidelity,df in [('DFT',chosen),('BVSE',low)]:
        for r in df.itertuples():
            parts=r.edge_id.split('_');i,j=int(parts[1]),int(parts[2]);off=np.array(list(map(int,parts[3:])));p=parents[r.material_id];v=p.cart_coords[j]+off@p.lattice.matrix-p.cart_coords[i];mid=p.cart_coords[i]+v/2
            rows.append(dict(source_record_id=r.source_record_id,material_id=r.material_id,structure_group=r.structure_equivalence_group,role=r.role,fidelity=fidelity,edge_id=r.edge_id,source_index=i,target_index=j,offset=off.tolist(),midpoint_cart_A=mid.tolist(),edge_length_A=float(np.linalg.norm(v)),target_eV=float(r.em_dft if fidelity=='DFT' else r.em)))
    pd.DataFrame(rows).to_csv(dest/'pilot_population_v1.csv',index=False)
    structures=[dict(key=m,structure=dict(lattice_mat=p.lattice.matrix.tolist(),coords=p.frac_coords.tolist(),elements=[s.specie.symbol for s in p],cartesian=False)) for m,p in parents.items()]
    (dest/'parent_encoder_requests_v1.json').write_text(json.dumps(dict(structures=structures),separators=(',',':'))+'\n')
    manifest=dict(status='verified_for_bounded_readout_pretraining_pilot',DFT_paths=len(chosen),BVSE_paths=len(low),parent_IDs=len(parents),structure_groups=dict(train=len(train_groups),validation=len(val_groups),test=len(test_groups)),
      no_BVSE_supervision_on_DFT_validation_or_test_structures=True,view='full-stoichiometric parent graph plus specified edge;not vacancy endpoint graph',source_X_is_virtual_not_chemical=True,labels='verified122k em' if gate122k else 'verified paired preconditioner ranges;separate bounded transfer-feasibility control,not122k supervised pretraining',
      full122k_training_gate='GO_bounded_pilot' if gate122k else 'NO_GO_current_source_geometry_correspondence',verified122k_paths=verified122k_count,
      BVSE_examined=len(found),BVSE_quarantined=sum(not x['geometry_verified'] for x in found.values()),population_sha256=sha(dest/'pilot_population_v1.csv'),seconds=time.monotonic()-started)
    (dest/'population_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');verify();log('transfer_pilot_population_verified',**manifest);print(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
