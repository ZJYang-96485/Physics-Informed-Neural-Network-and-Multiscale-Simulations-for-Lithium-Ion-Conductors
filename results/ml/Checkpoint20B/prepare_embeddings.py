"""Target-blind, certified periodic endpoint/path requests for frozen MPT."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT)]
from preflight import initialize,verify,log,SOURCE,sha
from src.models.checkpoint19_geometry import as_structure,shortest_image_audit
from src.transport.checkpoint18_geometry import certified_batch_image_search

def interpolate(initial,final,mover):
    a,b=as_structure(initial),as_structure(final)
    if a.species!=b.species:raise ValueError('Atom identities/order differ')
    audit=shortest_image_audit(a,b,mover)
    if not audit['path_geometry_primary_eligible']:raise ValueError('No certified common cell and unique mover image')
    vectors,offsets,proof=certified_batch_image_search(a.lattice.matrix,b.frac_coords-a.frac_coords)
    displacement=(b.frac_coords-a.frac_coords)+offsets
    images=[];clearances=[]
    for t in np.linspace(0,1,5):
        from pymatgen.core import Structure
        structure=Structure(a.lattice,a.species,a.frac_coords+t*displacement)
        distance=structure.distance_matrix;np.fill_diagonal(distance,np.inf)
        minimum=float(distance.min());clearances.append(minimum)
        images.append(dict(lattice_mat=a.lattice.matrix.tolist(),coords=structure.frac_coords.tolist(),elements=[x.symbol for x in a.species],cartesian=False))
    if min(clearances)<.5:raise ValueError('Gross interpolated atomic collision <0.5 Å')
    end=as_structure(images[-1]);v,_,_=certified_batch_image_search(a.lattice.matrix,end.frac_coords-b.frac_coords)
    if np.linalg.norm(v,axis=1).max()>1e-8:raise ValueError('Final periodic endpoint mismatch')
    step=float(np.linalg.norm(vectors,axis=1).max()/4)
    return images,dict(**audit,certified_all_atom_MIC=proof['certified_complete'],minimum_snapshot_pair_distance_A=min(clearances),maximum_neighbor_snapshot_displacement_A=step,
      interpolation='five equally spaced fractional displacements with certified triclinic MIC; not a relaxed NEB path',actual_target_NEB_images_used=False)

def main():
    initialize();folder=OUT/'IonPath_ALIGNN';request=folder/'structure_requests.json'
    if request.exists():raise FileExistsError('Frozen request already exists')
    raw={f"Devi2025:{r['jid']}":r for r in json.loads(SOURCE.read_text())};table=pd.read_csv(OUT/'Validation/cathode_modeling_table.csv')
    source_audit=pd.read_csv(OUT.parent/'xgboost_source_structure_recovery_audit.csv').set_index('source_record_id')
    structures=[];audit=[];seen={}
    def add(key,structure,mover):
        content=dict(lattice_mat=structure['lattice_mat'],coords=structure['coords'],elements=structure['elements'],cartesian=bool(structure.get('cartesian',False)))
        digest=hashlib.sha256(json.dumps(content,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        # Deterministic byte identity caching only, never a formula-level substitution.
        cachekey=(digest,mover)
        if cachekey not in seen:
            seen[cachekey]=key;structures.append(dict(key=key,structure=content,mover_index=mover,structure_sha256=digest))
        return seen[cachekey]
    for row in table.itertuples():
        sid=row.source_record_id;r=raw[sid];mover=int(source_audit.loc[sid,'mobile_ion_mover_index_zero_based'])
        if r['structure_ini']['elements']!=r['structure_fin']['elements']:raise ValueError('Correspondence mismatch')
        if r['structure_ini']['elements'][mover]!=row.mobile_ion:raise ValueError('Mover identity mismatch')
        keys=[add(sid+':initial',r['structure_ini'],mover),add(sid+':final',r['structure_fin'],mover)]
        values=dict(source_record_id=sid,mobile_ion=row.mobile_ion,mover_index=mover,initial_key=keys[0],final_key=keys[1],endpoint_embedding_eligible=True,
          endpoint_provenance='record-linked independently reconstructed source endpoints; not verified original target-NEB endpoints',ordered_path_eligible=False,path_keys='',reason='')
        try:
            images,certificate=interpolate(r['structure_ini'],r['structure_fin'],mover)
            pathkeys=[add(sid+f':interpolated:{i}',image,mover) for i,image in enumerate(images)]
            values.update(ordered_path_eligible=True,path_keys=';'.join(pathkeys),**certificate)
        except ValueError as error:values['reason']=str(error)
        audit.append(values)
    request.write_text(json.dumps(dict(schema='target_blind_structure_request_v1',structures=structures),separators=(',',':'))+'\n')
    pd.DataFrame(audit).to_csv(folder/'pathway_audit.csv',index=False)
    log('target_blind_embedding_requests_prepared',command=' '.join(sys.argv),paths=len(audit),ordered_path_eligible=sum(x['ordered_path_eligible'] for x in audit),unique_structure_requests=len(structures),request_sha256=sha(request));verify()
    print('Paths',len(audit),'ordered',sum(x['ordered_path_eligible'] for x in audit),'structure requests',len(structures))

if __name__=='__main__':main()
