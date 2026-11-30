"""Audit equilibrium-endpoint feature variation without creating training labels.

All available LiTraj initial/final DFT endpoint geometries are considered. This
does not use intermediate/transition-state geometry, energies, barriers or rates
as descriptors. Original datasets and the deterministic primary preparation
table remain untouched. Comparisons are stratified by material, exact occupied
composition and fixed lattice, rather than averaging across concentrations.
"""
import argparse,hashlib,io,json,sys,time,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.io.ase import AseAtomsAdaptor

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_descriptors import configuration_descriptors

LOCAL=[
 'f_nearest_anion_distance_mean_A','f_nearest_anion_distance_min_A',
 'f_anion_CN_2p5A_mean','f_anion_CN_3A_mean','f_anion_CN_3p5A_mean','f_anion_CN_3A_std',
 'f_four_nearest_anion_radial_CV_mean','f_four_nearest_anion_tetra_angle_variance_deg2_mean',
 'f_framework_cation_CN_3A_mean','f_nearest_occupied_mobile_distance_mean_A',
 'f_Li_point_Voronoi_volume_mean_A3','f_Li_point_Voronoi_volume_std_A3']


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,default=Path('/tmp/checkpoint17_nebDFT2k.zip'))
    ap.add_argument('--resume',action='store_true');args=ap.parse_args();verify()
    rec=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv')
    path=R/'checkpoint18_endpoint_feature_sensitivity.csv'
    rows=pd.read_csv(path).to_dict('records') if args.resume and path.exists() else []
    done={(r['edge_id'],r['endpoint']) for r in rows}
    archive_hash=sha(args.archive);started=time.monotonic();z=zipfile.ZipFile(args.archive)
    for number,row in enumerate(rec.itertuples(index=False)):
        if all((row.edge_id,side) in done for side in ['initial','final']):continue
        payload=z.read(row.trajectory_member);images=read(io.StringIO(payload.decode()),index=':',format='extxyz')
        for side,index in [('initial',0),('final',len(images)-1)]:
            if (row.edge_id,side) in done:continue
            atoms=images[index];structure=AseAtomsAdaptor.get_structure(atoms)
            values,proof=configuration_descriptors(structure,include_voronoi=True)
            cell_hash=hashlib.sha256(np.round(structure.lattice.matrix,8).tobytes()).hexdigest()
            formula=structure.composition.formula
            stratum=f'{row.material_id}__{formula}__{cell_hash}'
            force=np.linalg.norm(atoms.get_forces(),axis=1).max()
            rows.append(dict(material_id=row.material_id,edge_id=row.edge_id,endpoint=side,image_index=index,
                source_member=row.trajectory_member,source_trajectory_sha256=row.trajectory_sha256,
                source_archive_sha256=archive_hash,formula=formula,atom_count=len(structure),
                occupied_Li_count=int(structure.composition['Li']),lattice_sha256_rounded_8dp=cell_hash,
                configuration_stratum=stratum,endpoint_raw_fmax_eV_A=float(force),
                endpoint_harmonic_minimum_verified=False,Voronoi_certified=bool(proof['certified_complete']),
                Voronoi_volume_partition_relative_error=proof.get('volume_partition_relative_error',np.nan),
                equilibrium_geometry_source='archived DFT endpoint, not an independently new relaxation',
                feature_calculable_pre_target_after_independent_relaxation=True,
                usable_as_real_mobility_training_label=False,
                **{f:values[f] for f in LOCAL}))
        if number%50==0:
            pd.DataFrame(rows).to_csv(path,index=False)
            print('Endpoint paths',number+1,'/',len(rec),'rows',len(rows),'wall',round(time.monotonic()-started,1),flush=True)
    table=pd.DataFrame(rows);table.to_csv(path,index=False)
    if len(table)!=2*len(rec) or table.duplicated(['edge_id','endpoint']).any():
        raise ValueError('Endpoint audit did not cover every path exactly twice')
    spread=[]
    for key,group in table.groupby('configuration_stratum',sort=True):
        for feature in LOCAL:
            values=pd.to_numeric(group[feature],errors='coerce').dropna()
            median=float(values.median()) if len(values) else np.nan
            span=float(values.max()-values.min()) if len(values) else np.nan
            spread.append(dict(configuration_stratum=key,material_id=group.material_id.iloc[0],
                formula=group.formula.iloc[0],lattice_sha256_rounded_8dp=group.lattice_sha256_rounded_8dp.iloc[0],
                source_path_count=group.edge_id.nunique(),endpoint_count=len(group),feature_name=feature,
                valid_endpoint_count=len(values),mean=float(values.mean()) if len(values) else np.nan,
                median=median,minimum=float(values.min()) if len(values) else np.nan,
                maximum=float(values.max()) if len(values) else np.nan,
                standard_deviation_ddof0=float(values.std(ddof=0)) if len(values) else np.nan,
                absolute_range=span,range_divided_by_absolute_median=span/abs(median) if median and np.isfinite(median) else np.nan,
                interpretation='descriptive geometry sensitivity, not independent materials, target association or an equilibrium thermodynamic average'))
    pd.DataFrame(spread).to_csv(R/'checkpoint18_endpoint_feature_group_spread.csv',index=False)
    summary=dict(paths=rec.edge_id.nunique(),endpoint_rows=len(table),materials=table.material_id.nunique(),
        exact_composition_lattice_strata=table.configuration_stratum.nunique(),
        materials_with_multiple_source_paths=int((table.groupby('material_id').edge_id.nunique()>1).sum()),
        all_Voronoi_volumes_certified=bool(table.Voronoi_certified.all()),
        primary_feature_table_unchanged=True,
        scientific_interpretation='Endpoint variants expose arbitrary-representative sensitivity; no Boltzmann weighting, stability or independent-label claim',
        wall_seconds=time.monotonic()-started)
    (R/'checkpoint18_endpoint_feature_sensitivity_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
