"""Construct four unrelaxed cathode missing-path input proposals, never DFT.

Both endpoints and seven LINEAR initial images come from the verified parent
and explicit periodic edge. None is a DFT-relaxed basin, NEB saddle, energy or
new transport observation. Existing DFT trajectories and CSVs remain unchanged.
"""
import io,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.io.ase import AseAtomsAdaptor
from ase.io import write,read

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_geometry import minimum_image,certified_image_search


def main():
    verify();mid='mp-559240';parents=json.loads((R/'checkpoint18_parent_structures.json').read_text());parent=Structure.from_dict(parents[mid])
    identity=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv');selected=identity[identity.material_id==mid]
    if selected.supercell_matrix.nunique()!=1:raise AssertionError('Pilot source cell is not unique')
    M=np.array(json.loads(selected.supercell_matrix.iloc[0]),int)
    full=parent.copy();full.add_site_property('original_parent_index',list(range(len(parent))));full.make_supercell(M)
    labels=np.array(full.site_properties['original_parent_index'],int)
    offsets_float=full.frac_coords@M-parent.frac_coords[labels];offsets=np.rint(offsets_float).astype(int)
    if np.max(abs(offsets_float-offsets))>1e-8:raise AssertionError('Parent image labels are not exact integers')
    candidates=pd.read_csv(R/'checkpoint18_missing_path_manifest.csv')
    candidates=candidates[(candidates.material_id==mid)&(candidates.cutoff_A==4.5)]
    mobile=[i for i,s in enumerate(parent) if s.specie.symbol=='Li']
    output=R/'checkpoint18_sources/proposed_unrelaxed_missing_paths';output.mkdir(parents=True,exist_ok=True);rows=[]
    for number,row in enumerate(candidates.itertuples(index=False)):
        source=mobile[int(row.source_Li_index)];target=mobile[int(row.target_Li_index)]
        image=np.array([row.periodic_a,row.periodic_b,row.periodic_c],int)
        source_cart=parent[source].coords;end_cart=(parent[target].frac_coords+image)@parent.lattice.matrix
        def find_full(index,cart):
            possible=np.flatnonzero(labels==index)
            frac=full.lattice.get_fractional_coords(cart)
            distance=np.linalg.norm(minimum_image(full.lattice.matrix,frac[None,:],full.frac_coords[possible])[0],axis=1)
            if min(distance)>1e-8 or sum(distance<1e-8)!=1:raise AssertionError('Ambiguous parent-supercell endpoint site')
            return int(possible[int(distance.argmin())])
        src=find_full(source,source_cart);dst=find_full(target,end_cart)
        if src==dst:raise AssertionError('Source cell cannot represent this distinct vacancy exchange')
        order=[src]+[i for i in range(len(full)) if i not in [src,dst]]
        initial=AseAtomsAdaptor.get_atoms(full)[order];initial.calc=None;initial.set_pbc(True)
        initial.positions[0]=source_cart
        initial.arrays['original_parent_index']=labels[order]
        initial.arrays['original_parent_image']=offsets[order]
        displacement=end_cart-source_cart
        exact,_=certified_image_search(full.lattice.matrix,displacement@np.linalg.inv(full.lattice.matrix))
        if np.linalg.norm(exact-displacement)>1e-8:raise AssertionError('Proposed source cell does not preserve the intended unwrapped hop as its MIC')
        formula=Structure(full.lattice,initial.get_chemical_symbols(),initial.positions,coords_are_cartesian=True).composition.formula
        images=[];minimum_separations=[]
        for image_index,fraction in enumerate(np.linspace(0,1,7)):
            atoms=initial.copy();atoms.positions[0]=source_cart+fraction*displacement
            atoms.info.update(proposal_status='UNRELAXED_LINEAR_GEOMETRY_ONLY_NOT_A_NEB_RESULT_OR_SADDLE',
                material_id=mid,proposal_id=f'{mid}__missing_orbit{number:02d}',image_index=image_index,
                source_full_parent_index=source,target_full_parent_index=target,
                target_parent_image=','.join(str(int(x)) for x in image),
                source_parent_fidelity='MP-derived LiTraj parent; not new DFT relaxation',
                energy_available=False,stable_basin_verified=False,primary_training_structure=False)
            images.append(atoms)
            s=AseAtomsAdaptor.get_structure(atoms);distance=s.distance_matrix;np.fill_diagonal(distance,np.inf)
            minimum_separations.append(float(distance.min()))
        file=output/f'{mid}__missing_orbit{number:02d}__UNRELAXED_linear7.extxyz'
        write(file,images,format='extxyz')
        reread=read(file,index=':',format='extxyz')
        if len(reread)!=7 or any(a.calc is not None for a in reread):raise AssertionError('Proposal incorrectly acquired calculation results')
        if any(a.get_chemical_symbols()!=initial.get_chemical_symbols() or not a.pbc.all() for a in reread):raise AssertionError('Atom ordering/PBC lost')
        if np.max(abs((reread[-1].positions[0]-reread[0].positions[0])-displacement))>1e-7:raise AssertionError('Serialized displacement differs')
        rows.append(dict(proposal_id=f'{mid}__missing_orbit{number:02d}',material_id=mid,
            linked_NEB_request='CP18_mp559240_NEB_missing_'+str(number),
            source_Li_index=int(row.source_Li_index),target_Li_index=int(row.target_Li_index),
            source_full_parent_index=source,target_full_parent_index=target,
            periodic_a=int(image[0]),periodic_b=int(image[1]),periodic_c=int(image[2]),
            supercell_matrix=json.dumps(M.tolist()),proposed_atom_count=len(initial),proposed_formula=formula,
            Li_site_count_in_parent_supercell=int(full.composition['Li']),removed_Li_count=1,
            vacancy_fraction=1/float(full.composition['Li']),moving_atom_index=0,
            initial_vacant_full_supercell_site=dst,final_vacant_full_supercell_site=src,
            unwrapped_hop_vector_A=json.dumps(displacement.tolist()),hop_length_A=float(np.linalg.norm(displacement)),
            seven_image_minimum_point_atom_separation_A=min(minimum_separations),
            linear_geometry_requires_overlap_review=bool(min(minimum_separations)<1.),
            relative_input_path=str(file.relative_to(ROOT)),input_sha256=sha(file),n_proposed_images=7,
            endpoint_indices='0;6',structure_fidelity='UNRELAXED parent-based geometric proposal',
            energy_or_force_results_present=False,DFT_jobs_launched=False,NEB_saddle_verified=False,
            primary_training_eligible=False,source_reference='10.1038/s41524-025-01571-z; existing parent geometry and CP18 missing-orbit registry'))
    table=pd.DataFrame(rows);table.to_csv(R/'checkpoint18_missing_path_input_proposal_manifest.csv',index=False)
    verify();print(table[['proposal_id','proposed_atom_count','hop_length_A','vacancy_fraction','seven_image_minimum_point_atom_separation_A','linear_geometry_requires_overlap_review']].to_string(index=False))


if __name__=='__main__':main()
