"""Post-target integrity and nominal-composition diagnostics, never features."""
import json,gzip,sys
import numpy as np
import pandas as pd
from pymatgen.core import Structure,Composition
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
from preservation import OUT,dump
from audit_targets import SOURCE,shortest_vectors
sys.dont_write_bytecode=True

def main():
    raw=json.loads(gzip.decompress(SOURCE.read_bytes()))
    audit=pd.read_csv(OUT/'path_integrity_audit.csv').set_index('pathway_key')
    paths=[];phases=[];seen=set()
    for key,r in raw['pathways'].items():
        a=Structure.from_dict(r['full_fp_neb_input']['source_start_endpoint_structure'])
        b=Structure.from_dict(r['full_fp_neb_input']['source_end_endpoint_structure'])
        m=int(audit.loc[key,'mover_index']);ion=a[m].specie.symbol
        images=sorted(r['dft_neb_reference']['images'],key=lambda x:x['image_index'])
        d0=Structure.from_dict(images[0]['structure']);d6=Structure.from_dict(images[-1]['structure'])
        initial_shift,_=shortest_vectors(a.lattice.matrix,d0.frac_coords[m]-a.frac_coords[m])
        final_shift,_=shortest_vectors(a.lattice.matrix,d6.frac_coords[m]-b.frac_coords[m])
        independent_vector=np.array(json.loads(audit.loc[key,'source_MIC_vector_A']))
        reference_vector=np.array(json.loads(audit.loc[key,'DFT_path_unwrapped_displacement_A']))
        residual=reference_vector-independent_vector-(final_shift[0]-initial_shift[0])
        image_residual=residual@np.linalg.inv(a.lattice.matrix)
        winding=np.rint(image_residual).astype(int)
        paths.append(dict(source_record_id='FPDeErr2026:'+key,
           reference_minus_source_MIC_winding=json.dumps(winding.tolist()),
           integer_closure_error=float(np.linalg.norm(image_residual-winding)),
           same_winding_as_chosen_source_MIC=bool(np.all(winding==0)),
           source_MIC_unambiguous=bool(audit.loc[key,'source_unique_MIC']),
           source_to_reference_orientation=audit.loc[key,'source_to_DFT_orientation_metadata'],
           use='post-target verification only; no chosen reference image used to construct a predictor'))
        identifier=r['identifiers']['icsd_id']
        if identifier in seen:continue
        seen.add(identifier)
        u=a.copy();u.append(a[m].specie,b.frac_coords[m])
        group=SpacegroupAnalyzer(u,symprec=.01)
        nominal=Composition(r['identifiers']['sum_formula']).fractional_composition
        actual=u.composition.fractional_composition
        names=set(nominal.elements)|set(actual.elements)
        mismatch=max(abs(nominal[e]-actual[e]) for e in names)
        phases.append(dict(icsd_id=identifier,representative_source_path=key,source_formula=r['identifiers']['sum_formula'],
             actual_endpoint_union_formula=u.composition.alphabetical_formula,
             endpoint_union_atoms=len(u),mobile_ion=ion,source_defect_mobile_ions=sum(s.specie.symbol==ion for s in a),
             endpoint_union_mobile_ions=sum(s.specie.symbol==ion for s in u),
             source_cell_matrix_A=json.dumps(u.lattice.matrix.tolist()),
             diagnostic_spacegroup_symbol=group.get_space_group_symbol(),diagnostic_spacegroup_number=group.get_space_group_number(),
             symmetry_tolerance_A=.01,symmetry_is_original_phase_certificate=False,
             nominal_vs_endpoint_union_max_fraction_difference=float(mismatch),
             nominal_composition_exactly_reproduced=bool(mismatch<1e-8),
             parent_definition='union of the independently supplied single-mover endpoints;not an inferred synthesized pristine crystal',
             original_phase_DOI_in_source=False))
    frame=pd.DataFrame(paths);frame.to_csv(OUT/'post_target_winding_diagnostics.csv',index=False)
    pd.DataFrame(phases).to_csv(OUT/'material_phase_diagnostics.csv',index=False)
    dump('phase_path_diagnostic_summary.json',dict(reference_winding_matches_chosen_source_MIC=int(frame.same_winding_as_chosen_source_MIC.sum()),
      unique_source_MIC_with_same_reference_winding=int((frame.same_winding_as_chosen_source_MIC&frame.source_MIC_unambiguous).sum()),
      maximum_integer_closure_error=float(frame.integer_closure_error.max()),
      nominal_composition_mismatch_materials=sum(not r['nominal_composition_exactly_reproduced'] for r in phases),
      diagnostic_materials=len(phases),diagnostic_symmetry_is_not_experimental_verification=True))
    print((OUT/'phase_path_diagnostic_summary.json').read_text())

if __name__=='__main__':main()
