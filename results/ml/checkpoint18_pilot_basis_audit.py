"""Audit input-cell/experimental-cell correspondence without relabeling axes.

The source parent can be a nonminimal cell of the verified phase. This does not
create extra materials. Coordinate/strain correspondence is for phase identity,
not a new DFT structure, a mobility tensor, or an identical experimental SOC.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.analysis.structure_matcher import StructureMatcher
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from src.transport.checkpoint18_geometry import minimum_image


def main():
    verify();parents=json.loads((R/'checkpoint18_parent_structures.json').read_text())
    identity=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv');rows=[]
    sources={'mp-559240':'Sato2012_crystallographic_evidence.json',
             'mp-1199122':'Zeuner2009_structure_evidence.json'}
    for mid,name in sources.items():
        facts=json.loads((R/'checkpoint18_sources'/name).read_text())
        # Retain full numerical reconstruction rather than reparsing rounded CIF.
        key='source_structure' if 'source_structure' in facts else 'structure'
        if key not in facts:
            experimental=Structure.from_file(R/'checkpoint18_sources/Zeuner2009_Li2CaSi2N4_table_reconstruction.cif')
        else:experimental=Structure.from_dict(facts[key])
        source=Structure.from_dict(parents[mid]);matcher=StructureMatcher(primitive_cell=False,attempt_supercell=True,
            scale=True,ltol=.15,stol=.1,angle_tol=3)
        transformation=matcher.get_transformation(source,experimental)
        if transformation is None:raise AssertionError('Exact species-aware phase correspondence not found')
        matrix,shift,mapping=transformation;matrix=np.asarray(matrix,int)
        aligned=matcher.get_s2_like_s1(source,experimental)
        if len(aligned)!=len(source) or list(aligned.species)!=list(source.species):
            raise AssertionError('Full ordered species mapping failed')
        vectors=minimum_image(source.lattice.matrix,np.zeros((1,3)),aligned.frac_coords-source.frac_coords)[0]
        norms=np.linalg.norm(vectors,axis=1)
        original_matrix=np.array(json.loads(identity[identity.material_id==mid].supercell_matrix.iloc[0]),int)
        primitive=SpacegroupAnalyzer(source,symprec=.01).get_primitive_standard_structure()
        rows.append(dict(material_id=mid,source_parent_atoms=len(source),source_primitive_standard_atoms=len(primitive),
            experimental_cell_atoms=len(experimental),source_parent_cells_per_experimental_cell=abs(round(np.linalg.det(matrix))),
            experimental_to_input_parent_supercell_matrix=json.dumps(matrix.tolist()),
            input_parent_fractional_shift=json.dumps(np.asarray(shift).tolist()),
            full_species_mapping_to_transformed_experimental=json.dumps(mapping),
            source_DFT_supercell_matrix=json.dumps(original_matrix.tolist()),
            experimental_to_source_DFT_full_cell_matrix=json.dumps((original_matrix@matrix).tolist()),
            source_DFT_full_cells_per_experimental_cell=abs(round(np.linalg.det(original_matrix@matrix))),
            parent_lattice_lengths_A=json.dumps(list(source.lattice.abc)),
            experimental_lattice_lengths_A=json.dumps(list(experimental.lattice.abc)),
            mapped_fractional_coordinate_rms_in_source_metric_A=float(np.sqrt(np.mean(norms**2))),
            mapped_fractional_coordinate_max_in_source_metric_A=float(norms.max()),
            affine_scaled_phase_match_only=True,source_parent_is_minimal_cell=len(source)==len(primitive),
            inference='basis correspondence only; no experimental transport-axis or tensor mapping assumed from raw a/b/c labels',
            primary_DFT_feature_matrix_modified=False))
    out=pd.DataFrame(rows);out.to_csv(R/'checkpoint18_pilot_crystallographic_basis_audit.csv',index=False)
    verify();print(out[['material_id','source_parent_atoms','experimental_cell_atoms','source_parent_cells_per_experimental_cell','experimental_to_source_DFT_full_cell_matrix']].to_string(index=False))


if __name__=='__main__':main()
