"""Audit actual archived image motion; one vacancy does not prove one-step kinetics."""
import argparse,io,json,sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.geometry import find_mic
from ase.io import read

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from src.transport.checkpoint18_geometry import certified_batch_image_search


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,default=Path('/tmp/checkpoint17_nebDFT2k.zip'));args=ap.parse_args();verify()
    rec=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv');z=zipfile.ZipFile(args.archive);rows=[];checks=[]
    for number,r in enumerate(rec.itertuples(index=False)):
        images=read(io.StringIO(z.read(r.trajectory_member).decode()),index=':',format='extxyz')
        symbols=np.array(images[0].get_chemical_symbols());steps=[]
        for interval,(a,b) in enumerate(zip(images[:-1],images[1:])):
            displacement,length=find_mic(b.positions-a.positions,a.cell,pbc=True);steps.append(displacement)
            # Independently validate EVERY atom in EVERY image interval.
            delta=(b.positions-a.positions)@np.linalg.inv(a.cell.array)
            robust,offsets,proof=certified_batch_image_search(a.cell.array,delta)
            error=np.abs(np.linalg.norm(robust,axis=1)-length)
            checks.append(dict(edge_id=r.edge_id,interval=interval,atomic_displacements_checked=len(a),
                independent_MIC_maximum_distance_error_A=float(error.max()),
                certified_complete=proof['certified_complete'],integer_image_shell=proof['integer_shell'],
                candidate_images_per_displacement=proof['candidate_images_per_displacement']))
        steps=np.array(steps);continuous=steps.sum(axis=0);length=np.linalg.norm(continuous,axis=1)
        mobile_other=np.flatnonzero((symbols=='Li')&(np.arange(len(symbols))!=0));host=np.flatnonzero(symbols!='Li')
        max_step=float(np.linalg.norm(steps,axis=2).max());max_other_li=float(length[mobile_other].max()) if len(mobile_other) else 0.
        max_host=float(length[host].max()) if len(host) else 0.
        # A displacement threshold is a review flag, never an automatic deletion.
        cooperative_flag=max_other_li>1.0 or max_host>1.0
        # A common origin drift is not internal reconstruction. This robust
        # translation uses only the non-Li framework, without atom reassignment
        # or an ML fit. Both raw and aligned review flags are retained.
        rigid_translation=np.median(continuous[host],axis=0) if len(host) else np.zeros(3)
        aligned=continuous-rigid_translation
        aligned_norm=np.linalg.norm(aligned,axis=1)
        aligned_other=float(aligned_norm[mobile_other].max()) if len(mobile_other) else 0.
        aligned_host=float(aligned_norm[host].max()) if len(host) else 0.
        rows.append(dict(edge_id=r.edge_id,material_id=r.material_id,mover_index_by_source=0,
            relaxed_largest_displacing_atom_index=int(length.argmax()),
            source_mover_net_displacement_A=float(length[0]),source_mover_path_length_A=float(np.linalg.norm(steps[:,0],axis=1).sum()),
            source_mover_displacement_x_A=continuous[0,0],source_mover_displacement_y_A=continuous[0,1],source_mover_displacement_z_A=continuous[0,2],
            max_other_Li_net_displacement_A=max_other_li,max_host_net_displacement_A=max_host,
            other_Li_displacement_over_1A_count=int(sum(length[mobile_other]>1.)),host_displacement_over_1A_count=int(sum(length[host]>1.)),
            maximum_single_image_step_A=max_step,internal_energy_minimum=r.minimum_is_internal,
            internal_highest_energy_image=r.maximum_is_internal,CI_force_norm_under_source_threshold=r.NEB_norm_below_nominal_threshold,
            multi_atom_or_reconstruction_review_flag=cooperative_flag,
            median_host_rigid_translation_A=float(np.linalg.norm(rigid_translation)),
            host_translation_x_A=rigid_translation[0],host_translation_y_A=rigid_translation[1],host_translation_z_A=rigid_translation[2],
            aligned_mover_displacement_A=float(aligned_norm[0]),
            aligned_max_other_Li_displacement_A=aligned_other,aligned_max_host_displacement_A=aligned_host,
            translation_removed_multi_atom_review_flag=aligned_other>1. or aligned_host>1.,
            translation_removed_largest_displacing_atom_index=int(aligned_norm.argmax()),
            translation_alignment_definition='subtract component-wise median non-Li framework displacement; no atom relabeling',
            simple_vacancy_basin_pair_verified=False,
            conclusion='source one-vacancy construction verified; stable basins and a converged saddle require separate review',
            motion_method='sum exact ASE minimum-image increments between ordered archived images; image resolution remains a limitation'))
        if number%250==0:print('Mechanism images audited',number+1,'/',len(rec),flush=True)
    out=pd.DataFrame(rows);out.to_csv(R/'checkpoint18_path_mechanism_audit.csv',index=False)
    pd.DataFrame(checks).to_csv(R/'checkpoint18_image_motion_MIC_validation.csv',index=False)
    if checks and max(c['independent_MIC_maximum_distance_error_A'] for c in checks)>1e-8:raise AssertionError('MIC validation mismatch')
    verify();print('Cooperative/reconstruction review flags:',int(out.multi_atom_or_reconstruction_review_flag.sum()),'source mover not largest:',int((out.relaxed_largest_displacing_atom_index!=0).sum()))
    print('After median-host translation removal:',int(out.translation_removed_multi_atom_review_flag.sum()),
        'atomic image displacements independently checked:',sum(c['atomic_displacements_checked'] for c in checks))


if __name__=='__main__':main()
