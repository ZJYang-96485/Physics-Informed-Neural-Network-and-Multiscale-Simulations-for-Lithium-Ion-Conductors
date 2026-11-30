"""Recover exact LiTraj parent MP structures without substituting their fidelity.

BVEL13k structures are MP-derived parent geometry, not DFT-relaxed vacancy
endpoints. This crosswalk supplies identity/site mapping only. DFT structural
features stay attached to corresponding nebDFT2k configurations.
"""
import hashlib,io,json,sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import iread
from pymatgen.io.ase import AseAtomsAdaptor
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2]; R=ROOT/'results/ml'; sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha

PILOT_IDS=['mp-559240','mp-759726','mp-850798','mp-2878','mp-13725','mp-1176698','mp-1199122']

def main():
    verify(); dft=pd.read_csv(R/'checkpoint17_dft_path_crosswalk.csv')
    wanted=set(dft.material_id); archive=ROOT/'data/raw/litraj_BVEL13k.zip'; z=zipfile.ZipFile(archive)
    found={}; rows=[]
    for member in z.namelist():
        if not member.endswith('.xyz'): continue
        for atoms in iread(io.StringIO(z.read(member).decode()),index=':',format='extxyz'):
            mid=str(atoms.info.get('material_id',''))
            if mid not in wanted: continue
            if mid in found: raise ValueError('Parent ID occurs twice: '+mid)
            structure=AseAtomsAdaptor.get_structure(atoms)
            symmetry=SpacegroupAnalyzer(structure,symprec=.01)
            payload=structure.as_dict(); found[mid]=payload
            rows.append(dict(material_id=mid,parent_formula=structure.composition.reduced_formula,parent_full_formula=structure.composition.formula,
                parent_atom_count=len(structure),parent_Li_count=int(structure.composition['Li']),
                parent_spacegroup_number=symmetry.get_space_group_number(),parent_spacegroup_symbol=symmetry.get_space_group_symbol(),
                parent_crystal_system=symmetry.get_crystal_system(),parent_volume_A3=structure.volume,
                parent_structure_sha256=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest(),
                parent_structure_fidelity='MP input geometry distributed by LiTraj; NOT DFT vacancy relaxation',
                source_archive=str(archive.relative_to(ROOT)),source_member=member,DFT_path_count=int((dft.material_id==mid).sum()),
                exact_MP_ID_link=True,exact_parent_phase_experimental_match=False))
    out=pd.DataFrame(rows).sort_values('material_id')
    if set(out.material_id)!=wanted: raise ValueError('Missing exact parent structures: '+str(wanted-set(out.material_id)))
    out.to_csv(R/'checkpoint18_parent_structure_crosswalk.csv',index=False)
    (R/'checkpoint18_parent_structures.json').write_text(json.dumps(found,sort_keys=True)+'\n')
    # Site-level entries are generated only for the actual pilot candidates.
    sites=[]
    for mid in PILOT_IDS:
        structure=AseAtomsAdaptor.get_structure(AseAtomsAdaptor.get_atoms(__import__('pymatgen.core',fromlist=['Structure']).Structure.from_dict(found[mid])))
        for tol in [.001,.01,.05]:
            analyzer=SpacegroupAnalyzer(structure,symprec=tol)
            data=analyzer.get_symmetry_dataset()
            li=[i for i,site in enumerate(structure) if site.specie.symbol=='Li']
            for index in li:
                eq=int(data.equivalent_atoms[index]); multiplicity=sum(data.equivalent_atoms[i]==eq for i in li)
                s=structure[index]
                sites.append(dict(material_id=mid,symmetry_tolerance_A=tol,spacegroup_number=analyzer.get_space_group_number(),
                    spacegroup_symbol=analyzer.get_space_group_symbol(),full_parent_atom_index=index,
                    Li_sublattice_index=li.index(index),symmetry_orbit_representative=eq,orbit_multiplicity=multiplicity,
                    wyckoff=str(data.wyckoffs[index]),fractional_a=s.frac_coords[0],fractional_b=s.frac_coords[1],fractional_c=s.frac_coords[2],
                    site_occupancy_parent=1.,occupancy_provenance='fully occupied distributed parent Li sites; vacancy endpoint mapped separately'))
    pd.DataFrame(sites).to_csv(R/'checkpoint18_pilot_parent_sites.csv',index=False)
    verify(); print(out[out.material_id.isin(PILOT_IDS)].to_string(index=False)); print('All DFT parent IDs recovered:',len(out))

if __name__=='__main__': main()
