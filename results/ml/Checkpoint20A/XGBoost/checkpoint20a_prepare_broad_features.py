"""Explicit future broad feature generation; never downloads, fits or merges labels.

Preserves all 619 rows, including unresolved movers. The new 154-path DFT source
is staged separately and cannot enter this file automatically.
"""
from pathlib import Path
import json,sys
from collections import Counter
import numpy as np
import pandas as pd
from pymatgen.core import Element
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];sys.path[:0]=[str(ROOT),str(HERE)]
from checkpoint20a_preflight import verify,SOURCE
from checkpoint20a_features import endpoint_features
from src.models.checkpoint19_geometry import as_structure,shortest_image_audit

def main():
    verify();output=HERE/'Checkpoint20A_XGB_Broad_Features_619.csv'
    if output.exists():raise FileExistsError('Use a new version rather than overwrite broad features')
    roster=pd.read_csv(HERE/'Checkpoint20A_XGB_Source_Audit_619.csv')
    raw={int(x['jid']):x for x in json.loads(SOURCE.read_text())};rows=[]
    for row in roster.itertuples():
        record=row._asdict();record.update(feature_row_eligible=False,feature_status='unresolved source mover or metadata; retained without fabricated descriptors')
        if row.transfer_eligible:
            item=raw[row.upstream_jid];mover=int(row.mover_index)
            try:
                a=as_structure(item['structure_ini']);b=as_structure(item['structure_fin']);features,audit=endpoint_features(a,b,mover)
                ion=a[mover].specie.symbol;counts=Counter(a[i].specie.symbol for i in range(len(a)));host=[x.specie.Z for x in a if x.specie.symbol!=ion];host_count=len(host)
                features.update(feat_mobile_ion_Na=float(ion=='Na'),x20_mobile_atomic_Z=float(Element(ion).Z),
                  robust_hop_length_A=audit['shortest_distance_initial_cell_A'],feat_mobile_ion_density_1e22_cm3=counts[ion]*100/a.volume,
                  feat_volume_per_atom_A3=a.volume/len(a),cp19_host_Z_mean=float(np.mean(host)),cp19_host_Z_std=float(np.std(host)),
                  cp19_initial_radial_distortion=features['x20_initial_radial_distortion'],cp19_initial_anion_q4=features['x20_initial_Q4'],cp19_initial_point_voronoi_A3=features['x20_initial_voronoi_A3'],
                  **{f'feat_host_fraction_{symbol}':counts.get(symbol,0)/host_count for symbol in ['O','F','P']})
                core=['x20_mobile_atomic_Z','robust_hop_length_A','feat_mobile_ion_density_1e22_cm3','feat_volume_per_atom_A3','cp19_host_Z_mean','cp19_host_Z_std','cp19_initial_radial_distortion','cp19_initial_anion_q4','cp19_initial_point_voronoi_A3']
                if not np.isfinite([features[f] for f in core]).all():raise ValueError('Missing core geometry')
                record.update(features,feature_row_eligible=True,feature_status='verified source endpoints and finite common physical core')
            except (ValueError,IndexError,KeyError) as error:
                record['feature_status']='quarantined: '+str(error)
        rows.append(record)
    pd.DataFrame(rows).to_csv(output,index=False);verify()
    print('Preserved all619 rows; feature eligible:',sum(r['feature_row_eligible'] for r in rows),'; no model fits.')

if __name__=='__main__':main()
