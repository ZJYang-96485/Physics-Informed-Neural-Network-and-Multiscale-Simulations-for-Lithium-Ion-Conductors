"""Exact symmetry enumeration of proposed two-vacancy benchmarks; no DFT.

Coordinates are MP-derived parent proposals, NOT relaxed defect structures.
Only three separation-based pair representatives plus one diluted reference per
pilot are exported. Every remaining symmetry orbit stays explicitly uncomputed.
"""
import json,sys
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_geometry import minimum_image,symmetry_site_maps,certified_batch_image_search


def pair_orbits(permutations,n_sites):
    remaining=set(combinations(range(n_sites),2));orbits=[]
    while remaining:
        pair=min(remaining)
        orbit={tuple(sorted((int(p[pair[0]]),int(p[pair[1]])))) for p in permutations}
        if not orbit<=remaining:raise AssertionError('Incomplete/overlapping symmetry group action')
        remaining-=orbit;orbits.append((pair,orbit))
    if sum(len(o) for p,o in orbits)!=n_sites*(n_sites-1)//2:raise AssertionError('Pair enumeration incomplete')
    return orbits


def main():
    verify();parents={k:Structure.from_dict(s) for k,s in json.loads((R/'checkpoint18_parent_structures.json').read_text()).items()}
    identity=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv')
    outdir=R/'checkpoint18_sources/proposed_unrelaxed_vacancy_configurations';outdir.mkdir(parents=True,exist_ok=True)
    rows=[];exports=[];summaries=[]
    for mid in ['mp-559240','mp-1199122']:
        source=identity[identity.material_id==mid];matrices=source.supercell_matrix.unique()
        if len(matrices)!=1:raise AssertionError('Source cell definition differs across pilot paths')
        original_matrix=np.array(json.loads(matrices[0]),int)
        # Doubling the shortest source vector limits the aspect-ratio penalty
        # among single-axis doublings; it need not improve the original shape.
        # Input lattice axes are not assumed to be experimental standard axes.
        source_A=original_matrix@parents[mid].lattice.matrix
        axis=int(np.argmin(np.round(np.linalg.norm(source_A,axis=1),8)))
        doubling=np.eye(3,dtype=int);doubling[axis,axis]=2
        matrix=doubling@original_matrix
        parent=parents[mid].copy();parent.add_site_property('original_parent_index',list(range(len(parent))));parent.make_supercell(matrix)
        mobile=[i for i,s in enumerate(parent) if s.specie.symbol=='Li'];M=len(mobile);source_sites=M//2
        operations=SpacegroupAnalyzer(parent,symprec=.01).get_symmetry_operations(cartesian=False)
        maps=symmetry_site_maps(parent,mobile,operations,tolerance_A=.02)
        permutations=[p for rotation,p,translations in maps]
        orbits=pair_orbits(permutations,M)
        fractional=parent.frac_coords[mobile]
        pair_indices=np.array(list(combinations(range(M),2)),int)
        displacements=fractional[pair_indices[:,1]]-fractional[pair_indices[:,0]]
        certified,images,proof=certified_batch_image_search(parent.lattice.matrix,displacements,max_image_candidates=4000000)
        robust=np.linalg.norm(minimum_image(parent.lattice.matrix,np.zeros((1,3)),displacements)[0],axis=1)
        if np.max(abs(np.linalg.norm(certified,axis=1)-robust))>1e-8:raise AssertionError('Independent pair-distance certification failed')
        lookup={tuple(pair):float(distance) for pair,distance in zip(pair_indices,robust)}
        local=[]
        for number,(pair,orbit) in enumerate(orbits):
            distances=[lookup[p] for p in orbit]
            if max(distances)-min(distances)>.02:raise AssertionError('Symmetry-orbit pair distances disagree')
            local.append(dict(material_id=mid,pair_orbit_id=f'{mid}__pair{number:03d}',
                mobile_site_a=pair[0],mobile_site_b=pair[1],
                full_supercell_atom_a=mobile[pair[0]],full_supercell_atom_b=mobile[pair[1]],
                original_parent_index_a=int(parent.site_properties['original_parent_index'][mobile[pair[0]]]),
                original_parent_index_b=int(parent.site_properties['original_parent_index'][mobile[pair[1]]]),
                periodic_pair_distance_A=lookup[pair],pair_orbit_multiplicity=len(orbit),
                supercell_matrix=json.dumps(matrix.tolist()),doubling_source_axis=axis,
                full_parent_atoms=len(parent),proposed_defect_atoms=len(parent)-2,
                Li_sites=M,removed_Li=2,source_vacancy_fraction=1/source_sites,new_vacancy_fraction=2/M,
                geometry_fidelity='MP-derived full parent proposal; NOT DFT-relaxed vacancy configuration',
                selection_basis='symmetry and periodic separation; no energy, barrier or target inspected',
                DFT_request_id='CP18_'+mid.replace('-','')+'_fixed_SOC_cell',
                state_energy_available=False,phonons_available=False,DFT_launched=False,
                uncomputed_pair_orbit=True))
        frame=pd.DataFrame(local)
        ordered=frame.sort_values(['periodic_pair_distance_A','pair_orbit_id'])
        selected={ordered.index[0]:['closest_pair'],ordered.index[-1]:['most_separated_pair']}
        median=float(ordered.periodic_pair_distance_A.median())
        middle=(ordered.periodic_pair_distance_A-median).abs().sort_values(kind='stable').index[0]
        selected.setdefault(middle,[]).append('middle_separation_pair')
        for index,tags in selected.items():
            row=frame.loc[index];structure=parent.copy()
            removed=[int(row.full_supercell_atom_a),int(row.full_supercell_atom_b)]
            structure.remove_sites(removed)
            path=outdir/(row.pair_orbit_id+'.cif');structure.to(filename=path,fmt='cif')
            path.write_text('# PROPOSED UNRELAXED vacancy configuration; no defect relaxation, DFT energies or mobility result.\n# Parent '+mid+'; review the companion structure manifest before any calculation.\n'+path.read_text())
            frame.loc[index,'proposed_benchmark_role']=';'.join(tags)
            exports.append(dict(configuration_id=row.pair_orbit_id,material_id=mid,
                comparison='fixed source vacancy fraction; two vacancies in doubled cell',
                benchmark_role=';'.join(tags),relative_structure_path=str(path.relative_to(ROOT)),sha256=sha(path),
                composition=structure.composition.formula,atom_count=len(structure),Li_sites=M,vacancy_count=2,
                vacancy_fraction=2/M,removed_full_supercell_atom_indices=json.dumps(removed),
                supercell_matrix=json.dumps(matrix.tolist()),relaxed=False,DFT_launched=False,
                all_orbits_represented=False,primary_training_structure=False))
        # A single vacancy in the same larger cell tests a DIFFERENT SOC.
        diluted=parent.copy();diluted.remove_sites([mobile[0]])
        path=outdir/(mid+'__diluted_one_vacancy.cif');diluted.to(filename=path,fmt='cif')
        path.write_text('# PROPOSED UNRELAXED one-vacancy configuration at changed SOC; no DFT or mobility result.\n# Parent '+mid+'; review the companion structure manifest before any calculation.\n'+path.read_text())
        exports.append(dict(configuration_id=mid+'__diluted_one_vacancy',material_id=mid,
            comparison='one vacancy in doubled cell; different SOC, NOT fixed-concentration size convergence',
            benchmark_role='dilute_concentration_reference',relative_structure_path=str(path.relative_to(ROOT)),sha256=sha(path),
            composition=diluted.composition.formula,atom_count=len(diluted),Li_sites=M,vacancy_count=1,
            vacancy_fraction=1/M,removed_full_supercell_atom_indices=json.dumps([mobile[0]]),
            supercell_matrix=json.dumps(matrix.tolist()),relaxed=False,DFT_launched=False,
            all_orbits_represented=False,primary_training_structure=False))
        rows.extend(frame.to_dict('records'))
        summaries.append(dict(material_id=mid,source_supercell_matrix=original_matrix.tolist(),proposed_supercell_matrix=matrix.tolist(),
            doubled_source_axis=axis,new_full_lattice_lengths_A=list(parent.lattice.abc),
            source_lattice_lengths_A=np.linalg.norm(source_A,axis=1).tolist(),
            doubling_rule='shortest input source vector, ties rounded to1e-8A then first axis; not an experimental-axis assignment or isotropic size-convergence claim',
            Li_sites=M,all_unordered_pairs=M*(M-1)//2,symmetry_unique_pairs=len(frame),
            symmetry_operations=len(operations),pair_multiplicity_sum=int(frame.pair_orbit_multiplicity.sum()),
            proposed_pair_benchmarks=len(selected),all_pairs_independently_MIC_certified=True,
            independent_MIC_metadata=proof,
            caveat='Three geometric separations do not establish a converged interacting-vacancy configuration model or its equilibrium ensemble.'))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_vacancy_pair_configuration_manifest.csv',index=False)
    pd.DataFrame(exports).to_csv(R/'checkpoint18_proposed_vacancy_structure_manifest.csv',index=False)
    (R/'checkpoint18_vacancy_configuration_summary.json').write_text(json.dumps(dict(pilots=summaries,
        proposed_unrelaxed_structure_files=len(exports),new_DFT_results=0,source_datasets_modified=False,
        new_geometry_feature_rows_added=0,scientific_status='proposal only; separately relax under selected coherent protocol before any physical use'),indent=2)+'\n')
    verify();print(json.dumps(summaries,indent=2))


if __name__=='__main__':main()
