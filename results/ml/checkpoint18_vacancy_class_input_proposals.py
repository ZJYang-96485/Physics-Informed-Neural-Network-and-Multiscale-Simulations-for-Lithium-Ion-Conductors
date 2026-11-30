"""Exact source-parent vacancy-class INITIALIZERS, not relaxed states."""
import io,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read,write
from pymatgen.core import Structure
from pymatgen.io.ase import AseAtomsAdaptor

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha


def main():
    verify();parents=json.loads((R/'checkpoint18_parent_structures.json').read_text())
    identity=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv')
    sites=pd.read_csv(R/'checkpoint18_pilot_parent_sites.csv');sites=sites[sites.symmetry_tolerance_A==.01]
    out=R/'checkpoint18_sources/proposed_unrelaxed_vacancy_classes';out.mkdir(parents=True,exist_ok=True);rows=[]
    for mid in ['mp-559240','mp-1199122','mp-2878']:
        parent=Structure.from_dict(parents[mid]);source=identity[identity.material_id==mid].sort_values('edge_id').iloc[0]
        M=np.array(json.loads(source.supercell_matrix),int);full=parent.copy()
        full.add_site_property('full_parent_index',list(range(len(parent))));full.make_supercell(M)
        mobile_count=int(full.composition['Li'])
        classes=sorted(sites[sites.material_id==mid].symmetry_orbit_representative.unique())
        for ordinal,site_class in enumerate(classes):
            row=sites[(sites.material_id==mid)&(sites.symmetry_orbit_representative==site_class)].sort_values('Li_sublattice_index').iloc[0]
            parent_index=int(row.full_parent_atom_index)
            target_frac=parent.frac_coords[parent_index]@np.linalg.inv(M)
            candidates=[i for i,v in enumerate(full.site_properties['full_parent_index']) if v==parent_index]
            distances=full.lattice.get_all_distances(full.frac_coords[candidates],[target_frac]).ravel()
            index=candidates[int(np.argmin(distances))]
            if distances.min()>1e-7 or full[index].specie.symbol!='Li':raise AssertionError('Cannot locate exact proposed vacancy parent image')
            defect=full.copy();defect.remove_sites([index]);atoms=AseAtomsAdaptor.get_atoms(defect)
            if 'full_parent_index' not in atoms.arrays:atoms.new_array('full_parent_index',np.array(defect.site_properties['full_parent_index'],int))
            atoms.info.update(structure_stage='PROPOSED_UNRELAXED_vacancy_class',source_parent=mid,
                primary_training_structure=False,DFT_jobs_launched=False)
            path=out/(mid+'__vacancy_class'+str(ordinal)+'__UNRELAXED.extxyz');write(path,atoms,format='extxyz')
            restored=read(path,format='extxyz')
            if not np.array_equal(atoms.numbers,restored.numbers) or not np.array_equal(atoms.arrays['full_parent_index'],restored.arrays['full_parent_index']):
                raise AssertionError('Proposed structure atom identity/order did not survive serialization')
            if not restored.pbc.all() or restored.calc is not None:raise AssertionError('Periodic initializer must contain no calculated target results')
            rows.append(dict(material_id=mid,linked_relaxation_request='CP18_'+mid.replace('-','')+'_vacancyclass'+str(ordinal)+'_relax',
                parent_site_class=int(site_class),source_Li_sublattice_index=int(row.Li_sublattice_index),
                removed_full_parent_atom_index=parent_index,removed_full_supercell_atom_index=index,
                supercell_matrix=json.dumps(M.tolist()),atom_count=len(atoms),source_parent_Li_sites=mobile_count,
                vacancy_count=1,vacancy_fraction=1/mobile_count,formula=defect.composition.formula,
                relative_input_path=str(path.relative_to(ROOT)),input_sha256=sha(path),
                source_parent_structure='results/ml/checkpoint18_parent_structures.json#'+mid,
                source_DFT_edge_for_cell_definition=source.edge_id,
                input_status='UNRELAXED exact parent-based initializer; no stable-minimum or electronic-state proof',
                original_source_atom_order_assumed=False,
                mapping_policy='full_parent_index array preserved; separately align/remap to each relaxed endpoint/saddle atom order and vacancy image',
                DFT_launched=False,energy_or_force_results_present=False,primary_training_structure=False))
    frame=pd.DataFrame(rows);frame.to_csv(R/'checkpoint18_vacancy_class_input_proposal_manifest.csv',index=False)
    verify();print('Prepared',len(frame),'unrelaxed vacancy-class inputs; jobs/targets0')


if __name__=='__main__':main()
