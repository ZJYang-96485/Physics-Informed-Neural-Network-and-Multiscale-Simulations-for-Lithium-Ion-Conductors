"""Count optional constrained-phonon benchmarks from endpoints, never run DFT.

The full-Hessian requests remain authoritative. A local principal Hessian can
miss a collective unstable mode, and path-specific constraints can produce
inconsistent node free energies. These are cost/coverage proposals only.
"""
import argparse, io, json, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read

ROOT=Path(__file__).resolve().parents[2]; R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify, sha
from src.transport.checkpoint18_geometry import minimum_image


def endpoint_active_union(images, radius_A):
    """One identical labeled atom set across both endpoints and future saddle.

    Mobile atom index zero is independently verified in the source path-ID
    audit. Periodic images only select each actual atom index once. This is not
    a list of separate independent periodic image atoms.
    """
    endpoints=[images[0],images[-1]]
    if any(a.get_chemical_symbols()!=endpoints[0].get_chemical_symbols() for a in endpoints):
        raise ValueError('Common atom ordering and masses required')
    if endpoints[0][0].symbol!='Li' or not all(a.pbc.all() for a in endpoints):
        raise ValueError('Verified mobile index zero and full PBC required')
    selected=set()
    for atoms in endpoints:
        distances=np.linalg.norm(minimum_image(atoms.cell.array,
            atoms.get_scaled_positions()[0:1],atoms.get_scaled_positions())[0],axis=1)
        selected.update(np.flatnonzero(distances<=radius_A+1e-10).tolist())
    if 0 not in selected:raise AssertionError('Mobile atom missing from active basis')
    return sorted(selected)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,default=Path('/tmp/checkpoint17_nebDFT2k.zip'))
    args=ap.parse_args();verify()
    records=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv')
    geometry=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv').set_index('edge_id')
    selected=records[records.material_id.isin(['mp-559240','mp-1199122'])]
    rows=[]; frames={}
    with zipfile.ZipFile(args.archive) as archive:
        for row in selected.itertuples(index=False):
            if not geometry.loc[row.edge_id,'exact_source_hop_verified'] or geometry.loc[row.edge_id,'unrelaxed_mover_atom_index']!=0:
                raise AssertionError('Unverified mover or path identity')
            images=read(io.StringIO(archive.read(row.trajectory_member).decode()),index=':',format='extxyz')
            frames[row.edge_id]=images
            N=len(images[0]);symbols=images[0].get_chemical_symbols()
            for radius in [3.,4.,5.,6.]:
                active=endpoint_active_union(images,radius); n=len(active)
                rows.append(dict(material_id=row.material_id,source_edge_id=row.edge_id,
                    radius_A=radius,selection='union of IS/FS distances to labeled mover; no TS geometry',
                    source_member=row.trajectory_member,source_trajectory_sha256=row.trajectory_sha256,
                    full_atom_count=N,active_atom_count=n,frozen_atom_count=N-n,
                    active_atom_indices=json.dumps(active),active_elements=json.dumps({s:sum(symbols[i]==s for i in active) for s in sorted(set(symbols))}),
                    unreduced_central_force_evaluations_one_step=6*n,
                    unreduced_central_force_evaluations_two_steps=12*n,
                    full_reference_force_evaluations_one_step=6*N,
                    force_count_ratio=n/N,proposed_displacement_steps_A='0.01;0.02',
                    zero_translation_exclusions='none automatic: frozen outside atoms break rigid translations' if n<N else 'identify three translations by eigenvectors in full free-atom periodic basis',
                    same_atoms_masses_constraints_all_states_required=True,
                    reaction_mode_present_verified=False,prefactor_convergence_verified=False,
                    DFT_launched=False,primary_rate_approved=False,
                    acceptance='benchmark log-rate, saddle eigenvector and state free energies against full reference; larger radius alone is not proof of convergence',
                    caveat='path-specific active atom indices cannot define global node free energies unless constraint consistency is independently established'))
    table=pd.DataFrame(rows);table.to_csv(R/'checkpoint18_optional_local_phonon_benchmark_plan.csv',index=False)
    summary=dict(source_archive_sha256=sha(args.archive),paths=len(selected),proposed_radius_A=[3.,4.,5.,6.],
        proposals=len(table),DFT_jobs_launched=0,accepted_local_prefactors=0,
        full_hessian_manifest_unchanged=True,
        distinction='frozen local Hessian is a principal submatrix; it is neither the full dynamical spectrum nor a relaxed-environment effective Hessian',
        safety_tests=['test_checkpoint18_hessian_constraints.py','test_checkpoint18_balance_graph.py'],
        whole_network_requirement='one consistent state/configuration free-energy definition; cycle log-affinities must vanish at zero field',
        recommendation='optional convergence benchmark after one exact full IS/TS reference, not a substitute for missing full phonons')
    (R/'checkpoint18_optional_local_phonon_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(table[['material_id','source_edge_id','radius_A','active_atom_count','full_atom_count','force_count_ratio']].to_string(index=False))


if __name__=='__main__':main()
