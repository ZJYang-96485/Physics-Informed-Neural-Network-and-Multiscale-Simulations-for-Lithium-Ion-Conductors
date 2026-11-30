"""Separate OPTIONAL endpoint-conditioned geometric network feature block.

No TS coordinates, energies, rates or KMC outputs enter. This does not fill the
strict equilibrium-network missing values or produce a mobility target.
"""
import argparse,io,json,sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.io.ase import AseAtomsAdaptor

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from checkpoint18_network_reconstruction import PILOTS
from src.transport.checkpoint18_endpoint_geometry import endpoint_site_reference,conditional_graph_descriptors


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,default=Path('/tmp/checkpoint17_nebDFT2k.zip'));args=ap.parse_args();verify()
    records=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv')
    integrity=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv').set_index('edge_id')
    rows=[];failures=[]
    with zipfile.ZipFile(args.archive) as archive:
        for row in records[records.material_id.isin(PILOTS)].itertuples(index=False):
            if not integrity.loc[row.edge_id,'exact_source_hop_verified']:raise AssertionError('Path identity not verified')
            atoms=read(io.StringIO(archive.read(row.trajectory_member).decode()),index=':',format='extxyz')
            IS,FS=[AseAtomsAdaptor.get_structure(a) for a in [atoms[0],atoms[-1]]]
            try:reference,proof=endpoint_site_reference(IS,FS)
            except ValueError as e:
                failures.append(dict(edge_id=row.edge_id,reason=str(e)));continue
            for cutoff in [3.,3.25,3.5,4.,4.5,5.,6.,8.]:
                features=conditional_graph_descriptors(reference,cutoff)
                rows.append(dict(material_id=row.material_id,source_edge_id=row.edge_id,
                    source_member=row.trajectory_member,source_trajectory_sha256=row.trajectory_sha256,
                    source_image_indices=f'0;{row.n_images-1}',structure_protocol='LiTraj_PBE_nonspin_520_Gamma_v1',
                    input_requirement='independently relaxed IS and FS with exact atom labels, common lattice and proposed hop',
                    available_from_single_equilibrium_structure=False,requires_endpoint_identification=True,
                    requires_two_independent_endpoint_relaxations=True,target_TS_or_completed_NEB_required=False,
                    unseen_candidate_feasible_before_NEB=True,
                    feature_block='optional_endpoint_conditioned_geometry_not_primary_equilibrium_block',
                    included_in_primary_feature_matrix=False,accepted_as_physical_site_network=False,
                    **{k:json.dumps(v) if isinstance(v,list) else v for k,v in proof.items()},**features))
    table=pd.DataFrame(rows);table.to_csv(R/'checkpoint18_optional_endpoint_network_features.csv',index=False)
    summary=dict(paths_evaluated=int(table.source_edge_id.nunique()),geometric_proposal_rows=len(table),failures=failures,
        cutoff_A=sorted(table.cutoff_A.unique().tolist()),target_labels_created=0,strict_network_missing_values_filled=0,
        material_structure_files_exported=0,
        caution='hybrid IS geometry and aligned FS occupied-site coordinate; not an independently relaxed full-site equilibrium structure or proof of an empty metastable basin',
        selection='all existing paths of the seven prespecified pilots; no target-value selection',
        next_step='independent full-site geometry relaxation and stable vacancy-site verification on the selected protocol; compare this conditional ablation only if new-candidate endpoints are generated independently')
    (R/'checkpoint18_optional_endpoint_network_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(table[table.cutoff_A==4][['material_id','source_edge_id','occupied_sites','host_alignment_residual_rms_A','directed_edges','degree_mean','maximum_component_winding_dimension']].to_string(index=False))


if __name__=='__main__':main()
