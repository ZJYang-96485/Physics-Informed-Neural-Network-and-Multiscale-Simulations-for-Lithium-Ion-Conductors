"""Audit a targeted experimental backup structure, preserving its disorder.

The public MAGNDATA page embeds its CIF in a form field; its stale download
link returns 404. This snapshot is decoded from that public field. It is not
claimed to be a newly downloaded ICSD database record. An ordered majority-site
projection is used ONLY to compare topology, never as experimental coordinates
for a mobility feature or as proof of exact defect/configuration identity.
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure, Lattice
from pymatgen.core.operations import SymmOp
from pymatgen.io.cif import CifFile
from pymatgen.analysis.structure_matcher import StructureMatcher

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def nonmagnetic_structure(path):
    data=next(iter(CifFile.from_file(path).data.values())).data
    lattice=Lattice.from_parameters(*[float(data['_cell_'+key]) for key in
        ['length_a','length_b','length_c','angle_alpha','angle_beta','angle_gamma']])
    operations=[SymmOp.from_xyz_str(','.join(s.split(',')[:3])) for s in data['_space_group_symop_magn_operation.xyz']]
    centerings=[SymmOp.from_xyz_str(','.join(s.split(',')[:3])) for s in data['_space_group_symop_magn_centering.xyz']]
    sites={}
    for i,label in enumerate(data['_atom_site_label']):
        symbol=''.join(c for c in data['_atom_site_type_symbol'][i] if c.isalpha())
        xyz=np.array([float(data['_atom_site_fract_'+axis][i]) for axis in 'xyz'])
        occupancy=float(data['_atom_site_occupancy'][i])
        unique=set()
        for operation in operations:
            for centering in centerings:
                frac=np.mod(centering.operate(operation.operate(xyz)),1.)
                key=tuple(np.round(frac,7));unique.add(key)
        for key in unique:
            sites.setdefault(key,{})[symbol]=sites.get(key,{}).get(symbol,0.)+occupancy
    coordinates=list(sites);species=[sites[f] for f in coordinates]
    if any(sum(s.values())>1+1e-8 for s in species):raise ValueError('Duplicate symmetry/occupancy expansion')
    return Structure(lattice,species,coordinates),data


def main():
    verify();path=R/'checkpoint18_sources/MAGNDATA_1_78_embedded.mcif'
    experiment,metadata=nonmagnetic_structure(path)
    # This projection discards the measured mixing deliberately and explicitly.
    # It is not saved as the actual experimental structure.
    projected=Structure(experiment.lattice,[max(s.species,key=lambda e:s.species[e]).symbol for s in experiment],experiment.frac_coords)
    parents=json.loads((R/'checkpoint18_parent_structures.json').read_text());rows=[]
    for mid in ['mp-559240','mp-759726','mp-850798']:
        parent=Structure.from_dict(parents[mid])
        for tolerance in [.1,.2,.3]:
            matcher=StructureMatcher(ltol=.15,stol=tolerance,angle_tol=3,primitive_cell=True,attempt_supercell=True,scale=True)
            rms=matcher.get_rms_dist(parent,projected)
            rows.append(dict(material_id=mid,experimental_reference='MAGNDATA 1.78; Avdeev2014; atomic positions attributed to ICSD245536',
                original_doi='10.1016/j.jssc.2014.04.028',source_url='https://www.cryst.ehu.eus/magndata/index.php?index=1.78',
                experimental_temperature_K=3.,experimental_composition=experiment.composition.formula,
                comparison_composition=projected.composition.formula,
                same_exact_composition=False,experimental_disorder_preserved_in_source=True,
                comparison_type='ordered majority-site projection for prototype ONLY; not exact experimental occupancy',
                normalized_site_tolerance=tolerance,lattice_length_tolerance=.15,angle_tolerance_deg=3,
                ordered_prototype_match=rms is not None,normalized_RMS=None if rms is None else rms[0],
                normalized_max_distance=None if rms is None else rms[1],
                direct_target_validation_eligible=False,
                identity_conclusion='potential same structural prototype; occupancy/composition and magnetic-state verification remain' if rms is not None else 'no match to this experimental prototype'))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_backup_phase_match.csv',index=False)
    evidence=dict(source_url='https://www.cryst.ehu.eus/magndata/index.php?index=1.78',
        structure_id='MAGNDATA:1.78',ICSD_attribution='245536; not an independently downloaded ICSD record',
        original_paper_doi='10.1016/j.jssc.2014.04.028',experiment_temperature_K=3.,
        source_retrieval='public HTML input[name=magndatafile]; base64 decode; x123yx -> newline',
        direct_download_status='public tmp link returned 404; no authentication bypass',
        cif_sha256=sha(path),experimental_composition=experiment.composition.formula,
        atom_sites=len(experiment),majority_projection_formula=projected.composition.formula,
        actual_and_projected_occupancies_must_not_be_conflated=True)
    (R/'checkpoint18_sources/MAGNDATA_1_78_provenance.json').write_text(json.dumps(evidence,indent=2)+'\n')
    verify();print(pd.DataFrame(rows)[['material_id','normalized_site_tolerance','ordered_prototype_match','normalized_RMS']].to_string(index=False))


if __name__=='__main__':main()
