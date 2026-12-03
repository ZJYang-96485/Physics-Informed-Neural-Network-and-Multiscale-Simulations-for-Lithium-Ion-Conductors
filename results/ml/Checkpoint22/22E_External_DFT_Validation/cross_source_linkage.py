"""Coordinate-based linkage with explicit unresolved and chemistry-only states.

Endpoint union is an independently constructible parent-overlap screen, NOT
proof of a pristine synthesized parent or of an equivalent migration edge.
"""
import json, gzip, sys, time
from collections import defaultdict
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.analysis.structure_matcher import StructureMatcher, SpeciesComparator
from preservation import ROOT, OUT, dump
from audit_targets import SOURCE
sys.dont_write_bytecode=True

def structure(raw):
    return Structure.from_dict(raw) if 'sites' in raw else Structure(raw['lattice_mat'],raw['elements'],raw['coords'],coords_are_cartesian=bool(raw.get('cartesian',False)))

def key(s):
    return tuple(sorted((str(e),round(v,9)) for e,v in s.composition.fractional_composition.items()))

def host(s,ion):
    selected=[i for i,x in enumerate(s) if x.specie.symbol!=ion]
    return Structure(s.lattice,[s[i].specie for i in selected],s.frac_coords[selected])

def matcher(tight=True):
    return StructureMatcher(ltol=1e-5 if tight else .05,stol=1e-5 if tight else .05,
          angle_tol=.001 if tight else 2,scale=False,primitive_cell=True,attempt_supercell=True,
          comparator=SpeciesComparator())

def main():
    start=time.monotonic();raw=json.loads(gzip.decompress(SOURCE.read_bytes()))
    integrity=pd.read_csv(OUT/'path_integrity_audit.csv').set_index('pathway_key')
    tight,screen=matcher(True),matcher(False)
    parents={k:structure(v) for k,v in json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text()).items()}
    manifest=pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/LiTraj_Structure_Manifest.csv').set_index('material_id')
    literature=json.loads((ROOT/'results/ml/Checkpoint20A/XGBoost/sources/devi2025_original_619.json').read_text())
    original={f"Devi2025:{r['jid']}":(structure(r['structure_ini']),structure(r['structure_fin'])) for r in literature}
    roster=pd.read_csv(ROOT/'results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Source_Audit_619.csv').set_index('source_record_id')
    old_union={}
    for name,(a,b) in original.items():
        mover=roster.loc[name,'mover_index']
        if not np.isfinite(mover) or a.species!=b.species or not np.allclose(a.lattice.matrix,b.lattice.matrix,atol=1e-7,rtol=0):continue
        mover=int(mover);delta=b.frac_coords-a.frac_coords;delta-=np.rint(delta)
        stable=[i for i in range(len(a)) if i!=mover]
        if np.linalg.norm(delta[stable]@a.lattice.matrix,axis=1).max()>1e-6:continue
        u=a.copy();u.append(a[mover].specie,b.frac_coords[mover]);old_union[name]=u
    cathode=set(pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/Cathode_Physics_Features_v1.csv').source_record_id)
    litraj_paths=pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/LiTraj_Path_Manifest.csv')
    def index(items,ion=None):
        result=defaultdict(list)
        for name,s in items.items():result[key(host(s,ion) if ion else s)].append(name)
        return result
    parent_index=index(parents);parent_host_index=index(parents,'Li');original_index=index({k:v[0] for k,v in original.items()})
    old_union_index=index(old_union)
    original_host_indices={ion:index({k:v[0] for k,v in original.items() if ion in [x.specie.symbol for x in v[0]]},ion) for ion in ['Li','Na']}
    fp={};union={};rows=[];duplicates=[];group_rows=[]
    for path,r in raw['pathways'].items():
        a=structure(r['full_fp_neb_input']['source_start_endpoint_structure']);b=structure(r['full_fp_neb_input']['source_end_endpoint_structure'])
        ion=integrity.loc[path,'mobile_ion'];m=int(integrity.loc[path,'mover_index']);u=a.copy();u.append(a[m].specie,b.frac_coords[m])
        fp[path]=(a,b);union[path]=u
        candidates=parent_index.get(key(u),[]) if ion=='Li' else []
        host_candidates=parent_host_index.get(key(host(a,ion)),[]) if ion=='Li' else []
        tested=sorted(set(candidates+host_candidates));found=False
        for material in tested:
            p=parents[material];same_full=material in candidates and tight.fit(u,p)
            near_full=material in candidates and screen.fit(u,p)
            # Host-only equivalence blocks an independence claim but cannot
            # establish the mobile sublattice, vacancy state or exact parent.
            host_screen=screen.fit(host(a,ion),host(p,'Li'))
            label='same parent but migration edge unresolved' if same_full else ('unresolved' if near_full or host_screen else 'same chemistry but different structure')
            g=manifest.loc[material,'structure_equivalence_group']
            rows.append(dict(FPDeErr_record_id='FPDeErr2026:'+path,other_population='LiTraj1681',other_record_id=material,
                 relationship=label,full_species_parent_equivalent=bool(same_full),blocking_tolerance_parent_fit=bool(near_full),
                 host_only_screen_fit=bool(host_screen),common_structure_group=g if same_full else '',
                 migration_edge_verified=False,path_orientation='unresolved',explicit_image_verified=False,
                 evidence='unrelaxed endpoint-union parent vs exact archived LiTraj parent; species-aware lattice/PBC matcher',
                 cell_transform_handled=True,formula_only_match=False))
            found|=same_full or near_full or host_screen
        if not tested:
            rows.append(dict(FPDeErr_record_id='FPDeErr2026:'+path,other_population='LiTraj1681',other_record_id='',
                 relationship='independent structure and path under composition/host screening',full_species_parent_equivalent=False,
                 blocking_tolerance_parent_fit=False,host_only_screen_fit=False,common_structure_group='',migration_edge_verified=False,
                 path_orientation='not applicable',explicit_image_verified=False,evidence='no full-parent or mobile-ion-free host composition candidate among all867 parents',
                 cell_transform_handled=True,formula_only_match=False))
        candidates=original_index.get(key(a),[])
        for name in candidates:
            c,d=original[name];direct=tight.fit(a,c) and tight.fit(b,d);reverse=tight.fit(a,d) and tight.fit(b,c)
            # Independent endpoint fits may use different symmetry operations;
            # that alone must NOT be promoted to a verified edge correspondence.
            near=(screen.fit(a,c) and screen.fit(b,d)) or (screen.fit(a,d) and screen.fit(b,c))
            rows.append(dict(FPDeErr_record_id='FPDeErr2026:'+path,other_population='original619;Cathode61' if name in cathode else 'original619',
                 other_record_id=name,relationship='unresolved' if direct or reverse or near else 'same chemistry but different structure',
                 full_species_parent_equivalent=False,endpoint_pair_tight_fit=bool(direct or reverse),
                 blocking_tolerance_parent_fit=bool(near),host_only_screen_fit=False,common_structure_group='',migration_edge_verified=False,
                 path_orientation='potential direct' if direct else ('potential reverse' if reverse else 'unresolved'),explicit_image_verified=False,
                 evidence='full species-preserving endpoint fits; common transformation/mover/image must still be verified',
                 cell_transform_handled=True,formula_only_match=False))
        if not candidates:
            rows.append(dict(FPDeErr_record_id='FPDeErr2026:'+path,other_population='original619;Cathode61',other_record_id='',
                 relationship='no full endpoint composition match; parent-level independence unresolved',full_species_parent_equivalent=False,
                 blocking_tolerance_parent_fit=False,host_only_screen_fit=False,common_structure_group='',migration_edge_verified=False,
                 path_orientation='not applicable',explicit_image_verified=False,evidence='all619 initial structures screened; differing defect/SOC populations not ruled out by formula',
                 cell_transform_handled=True,formula_only_match=False))
        # Additional parent/host screening prevents a differing vacancy/SOC
        # composition from making an apparent endpoint-only independence claim.
        parent_names=old_union_index.get(key(u),[])
        host_names=original_host_indices[ion].get(key(host(a,ion)),[])
        for name in sorted(set(parent_names+host_names)):
            c,d=original[name]
            exact=name in parent_names and tight.fit(u,old_union[name])
            near=name in parent_names and screen.fit(u,old_union[name])
            host_near=screen.fit(host(a,ion),host(c,ion))
            rows.append(dict(FPDeErr_record_id='FPDeErr2026:'+path,
                 other_population='original619_parent;Cathode61' if name in cathode else 'original619_parent',other_record_id=name,
                 relationship='same parent but migration edge unresolved' if exact else ('unresolved' if near or host_near else 'same chemistry but different structure'),
                 full_species_parent_equivalent=bool(exact),blocking_tolerance_parent_fit=bool(near),
                 host_only_screen_fit=bool(host_near),common_structure_group='',migration_edge_verified=False,
                 path_orientation='unresolved',explicit_image_verified=False,cell_transform_handled=True,formula_only_match=False,
                 evidence='additional full-species endpoint-union parent and mobile-ion-free host coordinate screening across619;unknown-mover/relaxed-host parents not fabricated'))
    # Within-source parent equivalence, retaining all aliases and all paths.
    names=list(union);leader={n:n for n in names}
    def root(n):
        while leader[n]!=n:n=leader[n]
        return n
    grouped=defaultdict(list)
    for n,s in union.items():grouped[key(s)].append(n)
    for possible in grouped.values():
        for i,n in enumerate(possible):
            for other in possible[:i]:
                exact=tight.fit(union[n],union[other]);near=False if exact else screen.fit(union[n],union[other])
                if exact:leader[root(n)]=root(other)
                if exact or near:
                    duplicates.append(dict(record_id='FPDeErr2026:'+n,other_record_id='FPDeErr2026:'+other,
                       relationship='same endpoint-union parent; edge identity unresolved' if exact else 'unresolved parent near-equivalence',
                       full_species_coordinate_equivalence=bool(exact),migration_edge_verified=False,
                       source_ids_identical=n==other,barrier_labels_merged=False,
                       evidence='species-preserving full endpoint-union coordinates; primitive/supercell transformations; no target structures'))
    conservative={name:name for name in names}
    def conservative_root(n):
        while conservative[n]!=n:n=conservative[n]
        return n
    for pair in duplicates:
        a=pair['record_id'].split(':',1)[1];b=pair['other_record_id'].split(':',1)[1]
        conservative[conservative_root(a)]=conservative_root(b)
    for name in names:
        group_rows.append(dict(source_record_id='FPDeErr2026:'+name,icsd_id=raw['pathways'][name]['identifiers']['icsd_id'],
                               endpoint_union_coordinate_group='FP_parent:'+root(name),
                               conservative_parent_blocking_group='FP_block:'+conservative_root(name),
                               group_is_synthesized_phase_certificate=False))
    frame=pd.DataFrame(rows);frame.to_csv(OUT/'exact_cross_source_matching.csv',index=False)
    pd.DataFrame(duplicates).to_csv(OUT/'parent_path_duplicate_registry.csv',index=False)
    pd.DataFrame(group_rows).to_csv(OUT/'FP_parent_structure_groups.csv',index=False)
    # BVSE122k has scalar IDs only; a source edge ID is not correspondence proof.
    bvse=pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/LiTraj_BVSE122k_Index_v1.csv')
    paired=pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/BVSE_DFT_Matching_Audit.csv')
    b=[]
    for path in names:
        subset=frame[(frame.FPDeErr_record_id=='FPDeErr2026:'+path)&frame.other_population.eq('LiTraj1681')]
        materials=[v for v in subset.other_record_id if v]
        for material in materials or ['']:
            b.append(dict(source_record_id='FPDeErr2026:'+path,LiTraj_material_candidate=material,
               LiTraj_paired_preconditioner_candidates=int((paired.material_id==material).sum()),
               BVSE122k_same_material_ID_candidates=int((bvse.material_id==material).sum()),
               exact_independent_FP_BVSE_pair_verified=False,
               decision='Task C unavailable: no verified common parent/mover/target/winding and compatible BVSE calculation',
               BVSE122k_substituted=False))
    pd.DataFrame(b).to_csv(OUT/'BVSE_external_pair_audit.csv',index=False)
    overlap=frame[frame.other_population.eq('LiTraj1681')&frame.full_species_parent_equivalent.fillna(False)]
    purge=sorted(set(overlap.common_structure_group)-{''})
    dump('linkage_summary.json',dict(exact_LiTraj_parent_groups=purge,
       LiTraj_paths_to_purge_if_external_validation_qualified=int(litraj_paths.structure_equivalence_group.isin(purge).sum()),
       exact_parent_overlap_FP_paths=overlap.FPDeErr_record_id.nunique(),
       unresolved_LiTraj_FP_paths=frame[frame.other_population.eq('LiTraj1681')&frame.relationship.eq('unresolved')].FPDeErr_record_id.nunique(),
       endpoint_union_groups=pd.DataFrame(group_rows).endpoint_union_coordinate_group.nunique(),
       conservative_parent_blocking_groups=pd.DataFrame(group_rows).conservative_parent_blocking_group.nunique(),
       source_ICSD_identifiers=len(set(x['icsd_id'] for x in group_rows)),
       original619_reconstructable_endpoint_union_parents=len(old_union),
       crosswalk_rows=len(frame),seconds=time.monotonic()-start,exact_BVSE_external_pairs=0,
       matching_tolerances=dict(tight_ltol=1e-5,tight_stol=1e-5,tight_angle_deg=.001,blocking_ltol=.05,blocking_stol=.05,blocking_angle_deg=2,scale=False,attempt_supercell=True)))
    print((OUT/'linkage_summary.json').read_text())

if __name__=='__main__':main()
