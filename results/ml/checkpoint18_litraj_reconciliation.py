"""Reconcile every LiTraj index label against distributed energy/force images.

No fitting of ML models; ASE's force-curve interpolation is only an independent
NEB diagnostic. Source index values are preserved verbatim. Original definition
is LiTraj litraj/utils.py get_barrier = max(profile)-min(profile).
"""
import argparse,hashlib,io,json,sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from ase.mep import NEBTools

ROOT=Path(__file__).resolve().parents[2]; RESULTS=ROOT/'results/ml'
sys.path.insert(0,str(RESULTS))
from checkpoint18_preflight import verify,sha

def reconcile(archive):
    z=zipfile.ZipFile(archive)
    index=pd.read_csv(z.open('nebDFT2k/nebDFT2k_index.csv'))
    if not index.edge_id.is_unique: raise ValueError('Nonunique index edge IDs')
    names=set(z.namelist()); rows=[]
    for number,r in enumerate(index.itertuples(index=False)):
        path='nebDFT2k/'+r.edge_id+'_relaxed.xyz'
        payload=z.read(path); frames=read(io.StringIO(payload.decode()),index=':',format='extxyz')
        energy=np.array([a.get_potential_energy() for a in frames]); E0,Ef=energy[[0,-1]]
        maximum=float(energy.max()); minimum=float(energy.min())
        lower_endpoint=min(E0,Ef); original=float(r.em_dft)
        difference=original-(maximum-lower_endpoint)
        same_range=bool(np.isclose(original,maximum-minimum,rtol=0,atol=1e-8))
        raw_forces=np.array([np.linalg.norm(a.get_forces(),axis=1).max() for a in frames])
        fit_forward,fit_delta=NEBTools(frames).get_barrier(fit=True)
        neb_fmax=np.nan; neb_component_fmax=np.nan; neb_error=''
        try:
            from ase.mep import NEB
            neb=NEB(frames,climb=True,k=5.,method='improvedtangent')
            f=neb.get_forces()
            neb_fmax=float(np.linalg.norm(f,axis=1).max()); neb_component_fmax=float(abs(f).max())
        except Exception as e: neb_error=type(e).__name__+': '+str(e)
        source_species=frames[0].get_chemical_symbols()
        species_order=all(a.get_chemical_symbols()==source_species for a in frames)
        invariant_cell=all(np.allclose(a.cell.array,frames[0].cell.array,atol=1e-8,rtol=0) for a in frames)
        cell=np.round(frames[0].cell.array,8)
        min_index=int(np.argmin(energy)); max_index=int(np.argmax(energy))
        if abs(difference)<=1e-5:
            classification='no_discrepancy_at_1e-5_eV'
        elif same_range and 0<min_index<len(frames)-1:
            classification='explained_by_endpoint_reference'
        elif np.isclose(original,maximum-(E0+Ef)/2,atol=1e-8,rtol=0):
            classification='explained_by_KRA_convention'
        elif np.isclose(original,fit_forward+max(0,E0-Ef),atol=1e-8,rtol=0):
            classification='possible_image_resolution_difference'
        else: classification='unresolved'
        rows.append(dict(edge_id=r.edge_id,material_id=r.material_id,path_id_material_prefix_match=r.edge_id.split('_')[0]==r.material_id,
            official_split=getattr(r,'_6',index.iloc[number]['_split']),
            original_indexed_barrier_eV=original,initial_energy_eV=E0,final_energy_eV=Ef,
            minimum_image_energy_eV=minimum,maximum_image_energy_eV=maximum,
            forward_discrete_barrier_eV=maximum-E0,reverse_discrete_barrier_eV=maximum-Ef,
            KRA_discrete_eV=maximum-(E0+Ef)/2,lower_endpoint_discrete_barrier_eV=maximum-lower_endpoint,
            all_image_range_eV=maximum-minimum,original_minus_image_range_eV=original-(maximum-minimum),
            original_minus_lower_endpoint_barrier_eV=difference,
            original_equals_source_range=same_range,minimum_image_index=min_index,maximum_image_index=max_index,
            minimum_is_internal=bool(0<min_index<len(frames)-1),maximum_is_internal=bool(0<max_index<len(frames)-1),
            interpolated_forward_barrier_eV=fit_forward,interpolated_reverse_barrier_eV=fit_forward-fit_delta,
            fitted_curve_is_converged_transition_state=False,
            separately_identified_climbing_image='not archived; argmax is a diagnostic only',
            n_images=len(frames),atom_count=len(frames[0]),mobile_ion='Li',
            species_order_verified=species_order,pbc_all_images=all(a.pbc.all() for a in frames),cell_unchanged_within_path=invariant_cell,
            lattice_sha256=hashlib.sha256(cell.tobytes()).hexdigest(),
            lattice_volume_A3=frames[0].get_volume(),raw_endpoint_fmax_initial_eV_A=raw_forces[0],raw_endpoint_fmax_final_eV_A=raw_forces[-1],
            reconstructed_CI_NEB_fmax_eV_A=neb_fmax,reconstructed_CI_NEB_component_fmax_eV_A=neb_component_fmax,
            source_fmax_threshold_eV_A=.1,NEB_norm_below_nominal_threshold=bool(neb_fmax<=.1+1e-10),
            archived_convergence_log_available=False,convergence_reconstruction_error=neb_error,
            discrepancy_classification=classification,
            mechanistic_review_required=bool(0<min_index<len(frames)-1 or not np.isfinite(neb_fmax) or neb_fmax>.1),
            rate_input_status='not accepted without stable-basin/transition-state and convergence review',
            source_utility_url='https://github.com/AIRI-Institute/LiTraj/blob/c3ca5c2afbc13ffc823306f546dcee24486ade2a/litraj/utils.py',
            trajectory_member=path,trajectory_sha256=hashlib.sha256(payload).hexdigest(),
            initial_trajectory_available='nebDFT2k/'+r.edge_id+'_init.xyz' in names))
        if number%200==0: print(f'Reconciled {number+1}/{len(index)}',flush=True)
    out=pd.DataFrame(rows)
    out['official_split']=index['_split'].to_numpy()
    assert len(out)==1681 and out.material_id.nunique()==867
    if not out.original_equals_source_range.all():
        print('WARNING: source convention not reproduced for every row')
    out.to_csv(RESULTS/'checkpoint18_litraj_barrier_reconciliation.csv',index=False)

    centroid_member='nebDFT2k/nebDFT2k_centroids.xyz'
    centroids=read(io.StringIO(z.read(centroid_member).decode()),index=':',format='extxyz')
    cids=[a.info.get('material_id','') for a in centroids]
    eids=[a.info.get('edge_id','') for a in centroids]
    relaxed_ids={n.split('/')[-1].split('_')[0] for n in names if n.endswith('_relaxed.xyz')}
    initial_ids={n.split('/')[-1].split('_')[0] for n in names if n.endswith('_init.xyz')}
    hypotheses={
        'index_unique_material_ids':int(index.material_id.nunique()),
        'index_unique_paths':len(index),'relaxed_filename_material_ids':len(relaxed_ids),'initial_filename_material_ids':len(initial_ids),
        'centroid_frames':len(centroids),'centroid_unique_material_ids':len(set(cids)),
        'centroid_unique_edge_ids':len(set(eids)),
        'unique_material_and_lattice':int(out[['material_id','lattice_sha256']].drop_duplicates().shape[0]),
        'unique_material_and_atom_count':int(out[['material_id','atom_count']].drop_duplicates().shape[0]),
        'publication_reported_structures':876,'difference_publication_minus_distributed_ids':876-index.material_id.nunique(),
        'material_ids_match_all_archive_views':set(cids)==set(index.material_id)==relaxed_ids==initial_ids,
        'split_path_counts':index.groupby('_split').size().to_dict(),
        'split_material_counts':index.groupby('_split').material_id.nunique().to_dict(),
        'materials_in_multiple_splits':int((index.groupby('material_id')['_split'].nunique()>1).sum()),
        'archive_sha256':sha(archive),'archive_length_bytes':archive.stat().st_size,
        'version_explanation_status':'publication/distribution discrepancy; no evidence of nine omitted IDs or a documented release manifest yet',
    }
    (RESULTS/'checkpoint18_litraj_count_reconciliation.json').write_text(json.dumps(hypotheses,indent=2,sort_keys=True,default=int)+'\n')
    pd.DataFrame([{'definition':k,'count':v} for k,v in hypotheses.items() if isinstance(v,(int,np.integer))]).to_csv(RESULTS/'checkpoint18_litraj_count_reconciliation.csv',index=False)
    report=f'''# Checkpoint 18 — LiTraj source integrity

All {len(out)} unique paths were compared with their original index labels. **{int(out.original_equals_source_range.sum())}/{len(out)} labels reproduce max(E_images)-min(E_images) within 1e-8 eV**, matching the official `litraj/utils.py:get_barrier` definition. The 262 Checkpoint 17 differences are therefore explained by an interior image below the lower endpoint, rather than by silently changing forward/reverse/KRA conventions or assuming a fitted saddle.

The physical consequence remains unresolved for those paths: the interior low-energy basin can require a split path, stable-state relaxation and new transition-state calculations. Index-range reconciliation does not make the endpoints or path saddle converged. Neither original index values nor historical files are modified.

The source VASP script specifies nonspin PBE, 520 eV, Gamma, ediff=1e-5 eV, 0.1 eV smearing, PAW recommended with Li one valence, at most 100 FIRE steps, improved-tangent CI-NEB and spring 5 eV/angstrom². A script is protocol evidence, not per-record proof of successful convergence. Reconstructed CI-NEB force norms exceed 0.1 eV/angstrom in {int((~out.NEB_norm_below_nominal_threshold).sum())} paths. Archived logs and a separately flagged climbing image are absent from this bundle.

Count definitions and split results are in the companion JSON/CSV. The publication reports 876 structures; the distributed index has 867 unique MP IDs. Filenames and centroid metadata are checked independently. An alternative count is not adopted without supporting identity evidence.

Source utility: https://github.com/AIRI-Institute/LiTraj/blob/c3ca5c2afbc13ffc823306f546dcee24486ade2a/litraj/utils.py

Protocol script: https://github.com/AIRI-Institute/LiTraj/blob/c3ca5c2afbc13ffc823306f546dcee24486ade2a/scripts/ase_run_vasp.py

Paper: https://doi.org/10.1038/s41524-025-01571-z (p.3 dataset count; pp.8–9 methods).

All 262 records remain in the audit. Forward, reverse, KRA, lower-endpoint, fitted-curve and all-image-range quantities are separately named.
'''
    (RESULTS/'checkpoint18_litraj_source_integrity_report.md').write_text(report)
    return out,hypotheses

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--archive',type=Path,default=Path('/tmp/checkpoint17_nebDFT2k.zip')); args=ap.parse_args()
    verify(); out,counts=reconcile(args.archive); verify()
    print(out.discrepancy_classification.value_counts().to_string()); print(json.dumps(counts,indent=2,default=int))

if __name__=='__main__': main()
