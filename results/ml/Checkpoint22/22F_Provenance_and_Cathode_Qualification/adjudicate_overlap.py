"""Numerically adjudicate the 11 flagged records without merging any labels."""
import sys,json,gzip,hashlib
from collections import defaultdict
import numpy as np
import pandas as pd
from scipy.linalg import orthogonal_procrustes
from pymatgen.core import Structure
from pymatgen.analysis.structure_matcher import StructureMatcher,SpeciesComparator
from preservation import ROOT,OUT,E,dump
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from src.transport.checkpoint18_geometry import certified_batch_image_search

def fingerprint(s):
    return hashlib.sha256(json.dumps(dict(cell=s.lattice.matrix.tolist(),species=[x.specie.symbol for x in s],frac=s.frac_coords.tolist()),sort_keys=True).encode()).hexdigest()

def main():
    raw=json.load(gzip.open(ROOT/'results/ml/Checkpoint20A/XGBoost/sources/fpdeerr_ion_migration_neb_reference.json.gz','rt'))
    source=pd.read_csv(E/'path_integrity_audit.csv').set_index('source_record_id')
    cross=pd.read_csv(E/'exact_cross_source_matching.csv')
    pairs=cross[cross.other_population.eq('LiTraj1681')&cross.relationship.eq('unresolved')]
    assert len(pairs)==15 and pairs.FPDeErr_record_id.nunique()==11
    parent_raw=json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text())
    parents={k:Structure.from_dict(v) for k,v in parent_raw.items()}
    manifest=pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/LiTraj_Structure_Manifest.csv').set_index('material_id')
    paths=pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/LiTraj_Path_Manifest.csv')
    rows=[];mapped_candidates=[]
    for row in pairs.itertuples():
        sid=row.FPDeErr_record_id;key=sid.split(':',1)[1];data=raw['pathways'][key]
        a=Structure.from_dict(data['full_fp_neb_input']['source_start_endpoint_structure'])
        b=Structure.from_dict(data['full_fp_neb_input']['source_end_endpoint_structure'])
        m=int(source.loc[sid,'mover_index']);u=a.copy();u.append(a[m].specie,b.frac_coords[m])
        p=parents[row.other_record_id].copy();p.add_site_property('native_parent_index',list(range(len(p))))
        same_composition=u.composition.fractional_composition==p.composition.fractional_composition
        result=dict(FPDeErr_record_id=sid,LiTraj_material_id=row.other_record_id,mobile_ion=a[m].specie.symbol,
           source_mover_index=m,FP_endpoint_union_atoms=len(u),LiTraj_parent_atoms=len(p),
           FP_parent_formula=u.composition.reduced_formula,LiTraj_parent_formula=p.composition.reduced_formula,
           identical_fractional_composition=bool(same_composition),FP_coordinate_fingerprint=fingerprint(u),
           LiTraj_coordinate_fingerprint=fingerprint(p),LiTraj_structure_group=manifest.loc[row.other_record_id,'structure_equivalence_group'],
           source_edge_unique_before_target=bool(source.loc[sid,'source_unique_MIC']),
           exact_parent_certified=False,exact_path_certified=False,conservative_external_exclusion=True,
           target_label_merge_allowed=False)
        alignment=None;chosen=None
        for label,ltol,stol,angle in [('existing_blocking',.05,.05,2),('prototype_diagnostic',.2,.3,5)]:
            matcher=StructureMatcher(ltol=ltol,stol=stol,angle_tol=angle,scale=False,primitive_cell=False,
                                     attempt_supercell=True,comparator=SpeciesComparator())
            transform=matcher.get_transformation(u,p) if same_composition else None
            result[label+'_full_species_fit']=transform is not None
            if transform is not None and alignment is None:
                alignment=matcher.get_s2_like_s1(u,p);chosen=(label,transform)
        if alignment is None:
            result.update(relationship='Unresolved',evidence_limit='host-only correspondence persists;full ordered mobile sublattice not mapped at the declared tolerances',
                          mapped_RMS_after_affine_cell_match_A=np.nan,mapped_max_after_affine_cell_match_A=np.nan,
                          maximum_principal_strain=np.nan,approximate_native_edge_candidates=0)
        else:
            assert alignment.species==u.species
            delta=alignment.frac_coords-u.frac_coords
            v,offsets,proof=certified_batch_image_search(u.lattice.matrix,delta);assert proof['certified_complete']
            affine_fraction=delta+offsets
            norms=np.linalg.norm(v,axis=1)
            deformation=np.linalg.inv(alignment.lattice.matrix)@u.lattice.matrix
            strain=float(np.max(abs(np.linalg.svd(deformation,compute_uv=False)-1)))
            R,_=orthogonal_procrustes(alignment.lattice.matrix,u.lattice.matrix)
            lattice_residual=float(np.max(np.linalg.norm(alignment.lattice.matrix@R-u.lattice.matrix,axis=1)))
            full_exact=bool(norms.max()<=1e-4 and strain<=1e-5 and np.linalg.det(R)>0)
            M,translation,mapping=chosen[1]
            result.update(relationship='Unresolved' if full_exact else 'Approximate structural relationship',
               exact_parent_certified=full_exact,mapped_RMS_after_affine_cell_match_A=float(np.sqrt(np.mean(norms**2))),
               mapped_max_after_affine_cell_match_A=float(norms.max()),maximum_principal_strain=strain,
               rigid_rotation_lattice_max_residual_A=lattice_residual,rotation_determinant=float(np.linalg.det(R)),
               mapping_level=chosen[0],supercell_transform_json=json.dumps(np.asarray(M).tolist()),
               fractional_translation_json=json.dumps(np.asarray(translation).tolist()),
               full_species_mapping_json=json.dumps([int(x) if x is not None else None for x in mapping]),
               evidence_limit='affine coordinate resemblance and explicit permutation recorded;strain/site displacement prevent source-parent identity unless numerical exactness gates pass')
            # Map an independently defined source MIC into the candidate native
            # lattice. This remains a hypothesis when the parent is approximate.
            vector=np.array(json.loads(source.loc[sid,'source_MIC_vector_A']))
            frac=vector@np.linalg.inv(u.lattice.matrix)+affine_fraction[len(a)]-affine_fraction[m]
            mapped_vector=frac@alignment.lattice.matrix
            native=alignment.site_properties['native_parent_index'];i,j=int(native[m]),int(native[len(a)])
            native_delta=p.frac_coords[j]-p.frac_coords[i]
            winding=mapped_vector@np.linalg.inv(p.lattice.matrix)-native_delta
            integer=np.rint(winding).astype(int);closure=float(np.linalg.norm(winding-integer))
            selected=paths[paths.material_id.eq(row.other_record_id)]
            direct=(selected.source_full_parent_index.eq(i)&selected.target_full_parent_index.eq(j)&
                    selected.periodic_a.eq(integer[0])&selected.periodic_b.eq(integer[1])&selected.periodic_c.eq(integer[2]))
            reverse=(selected.source_full_parent_index.eq(j)&selected.target_full_parent_index.eq(i)&
                    selected.periodic_a.eq(-integer[0])&selected.periodic_b.eq(-integer[1])&selected.periodic_c.eq(-integer[2]))
            candidates=selected[direct|reverse] if closure<1e-6 and result['source_edge_unique_before_target'] else selected.iloc[0:0]
            result.update(approximate_native_source_index=i,approximate_native_target_index=j,
                approximate_native_winding_json=json.dumps(integer.tolist()),mapped_native_image_closure_error=closure,
                approximate_native_edge_candidates=len(candidates),
                approximate_LiTraj_path_candidates=';'.join(candidates.source_record_id),
                path_orientation='candidate direct/reverse listed separately;not certified',
                source_vacancy_population_same_as_LiTraj=np.nan,defect_cell_correspondence_verified=False)
            for record in candidates.itertuples():
                mapped_candidates.append(dict(FPDeErr_record_id=sid,LiTraj_record_id=record.source_record_id,
                    LiTraj_group=record.structure_equivalence_group,
                    approximate_parent_only=not full_exact,source_input_unique_MIC=result['source_edge_unique_before_target'],
                    same_native_edge_hypothesis=True,exact_path_certified=False,label_merge_allowed=False,
                    orientation='direct' if record.source_full_parent_index==i else 'reverse'))
        rows.append(result)
        print(key,row.other_record_id,result['relationship'],flush=True)
    pair=pd.DataFrame(rows);pair.to_csv(OUT/'parent_overlap_pair_adjudication.csv',index=False)
    pd.DataFrame(mapped_candidates,columns=['FPDeErr_record_id','LiTraj_record_id','LiTraj_group','approximate_parent_only','source_input_unique_MIC','same_native_edge_hypothesis','exact_path_certified','label_merge_allowed','orientation']).to_csv(OUT/'approximate_edge_hypotheses.csv',index=False)
    summary=[]
    for sid,g in pair.groupby('FPDeErr_record_id',sort=True):
        label='Approximate structural relationship' if g.relationship.eq('Approximate structural relationship').any() else 'Unresolved'
        if g.exact_parent_certified.any():label='Exact parent certified;path adjudication remains separate'
        summary.append(dict(FPDeErr_record_id=sid,relationship=label,candidate_LiTraj_IDs=';'.join(g.LiTraj_material_id),
           candidate_training_groups=';'.join(sorted(set(g.LiTraj_structure_group))),
           exact_parent_certified=bool(g.exact_parent_certified.any()),exact_path_certified=False,
           identity_or_independence_cleared=False,conservative_external_exclusion=True,
           minimum_mapped_RMS_A=g.mapped_RMS_after_affine_cell_match_A.min(),
           minimum_principal_strain=g.maximum_principal_strain.min(),
           interpretation='numerical structural characterization completed;no exact source identity or independence certificate'))
    pd.DataFrame(summary).to_csv(OUT/'parent_overlap_adjudication.csv',index=False)
    exclusion=[]
    for group in sorted(set(pair.LiTraj_structure_group)):
        matching=paths[paths.structure_equivalence_group.eq(group)]
        exclusion.append(dict(structure_equivalence_group=group,full_training_group_path_count=len(matching),
            all_material_aliases=';'.join(sorted(set(matching.material_id))),
            full_training_record_IDs=';'.join(matching.source_record_id),
            basis='conservative future exclusion plan for unresolved/approximate source overlap;not an executed purge',
            exact_parent_overlap_certified=bool(pair.loc[pair.LiTraj_structure_group.eq(group),'exact_parent_certified'].any()),
            refit_executed=False))
    pd.DataFrame(exclusion).to_csv(OUT/'conservative_parent_group_exclusion_plan.csv',index=False)
    dump('overlap_summary.json',dict(flagged_paths=11,pair_comparisons=len(pair),
       relation_counts=pd.DataFrame(summary).relationship.value_counts().to_dict(),
       exact_parents_certified=int(pd.DataFrame(summary).exact_parent_certified.sum()),
       exact_paths_certified=0,cleared_for_independence=0,conservatively_excluded_FP_paths=11,
       future_exclusion_groups=len(exclusion),future_excluded_LiTraj_paths=sum(x['full_training_group_path_count'] for x in exclusion),
       strict_numerical_identity_gates=dict(maximum_site_residual_A=1e-4,maximum_principal_strain=1e-5,proper_rotation=True),
       labels_merged=0,model_refits=0))

if __name__=='__main__':main()
