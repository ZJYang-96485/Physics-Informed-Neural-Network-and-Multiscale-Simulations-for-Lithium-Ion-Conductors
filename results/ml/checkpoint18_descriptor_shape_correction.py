"""Add the versioned invariant shape; preserve all pre-correction CP18 tables."""
import io,json,shutil,sys,time,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.io.ase import AseAtomsAdaptor

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from checkpoint18_feature_preparation import registry
from src.transport.checkpoint18_descriptors_v2 import configuration_descriptors
from src.transport.checkpoint18_descriptors import configuration_descriptors as original_descriptors

OLD='f_four_nearest_anion_tetra_angle_variance_deg2_mean'
NEW='f_four_nearest_anion_tie_averaged_angle_variance_deg2_mean'


def main():
    verify();began=time.monotonic();archive=Path('/tmp/checkpoint17_nebDFT2k.zip')
    backup=R/'checkpoint18_sources/descriptor_v1_before_tie_audit';backup.mkdir(parents=True,exist_ok=True)
    names=['checkpoint18_dft_structure_candidate_features.csv','checkpoint18_dft_mobility_feature_dataset.csv',
           'checkpoint18_mobility_feature_registry.csv','checkpoint18_feature_set_manifest.json']
    for name in names:
        destination=backup/name
        if not destination.exists():shutil.copy2(R/name,destination)
    baseline=pd.read_csv(backup/names[0]);current=pd.read_csv(R/names[0]);rows=[]
    with zipfile.ZipFile(archive) as bundle:
        for n,row in enumerate(baseline.to_dict('records'),1):
            atoms=read(io.StringIO(bundle.read(row['source_member']).decode()),format='extxyz',index=0)
            structure=AseAtomsAdaptor.get_structure(atoms)
            values,status=configuration_descriptors(structure)
            if not np.isclose(values[OLD],row[OLD],rtol=1e-9,atol=1e-7,equal_nan=True):
                raise AssertionError('Original shape cannot be reproduced from its exact source')
            rows.append(dict(material_id=row['material_id'],source_member=row['source_member'],
                legacy_shape_deg2=values[OLD],tie_averaged_shape_deg2=values[NEW],
                difference_deg2=values[NEW]-values[OLD],
                Li_sites_with_fourth_neighbor_tie=status['mobile_sites_with_fourth_neighbor_tie'],
                source_labels_changed=False,source_geometry_changed=False,primary_uses_legacy_shape=False))
            if n%50==0:print('Shape audit parents',n,'/',len(baseline),flush=True)
    audit=pd.DataFrame(rows);mapping=audit.set_index('material_id').tie_averaged_shape_deg2
    current[NEW]=current.material_id.map(mapping)
    dataset=pd.read_csv(R/names[1]);dataset[NEW]=dataset.material_id.map(mapping)
    current.to_csv(R/names[0],index=False);dataset.to_csv(R/names[1],index=False)
    registry(dataset);audit.to_csv(R/'checkpoint18_descriptor_shape_correction.csv',index=False)
    from pymatgen.core import Lattice,Structure
    simple=Structure(Lattice.cubic(4),['Li','O','O','O'],[[0,0,0],[.5,0,0],[0,.5,0],[0,0,.5]])
    reverse=Structure(simple.lattice,list(reversed(simple.species)),list(reversed(simple.frac_coords)))
    repeated=simple.copy();repeated.make_supercell([2,1,1]);example=[]
    for label,s in [('original',simple),('reversed_atom_order',reverse),('identical_periodic_replication',repeated)]:
        values,_=configuration_descriptors(s)
        example.append(dict(representation=label,legacy_shape_deg2=values[OLD],invariant_shape_deg2=values[NEW]))
    summary=dict(source_parents=len(audit),source_parents_with_boundary_ties=int((audit.Li_sites_with_fourth_neighbor_tie>0).sum()),
        source_parents_shape_change_over_1e_m6_deg2=int((audit.difference_deg2.abs()>1e-6).sum()),
        maximum_absolute_shape_change_deg2=float(audit.difference_deg2.abs().max()),
        synthetic_counterexample=example,source_labels_changed=0,physical_targets_created=0,
        versioned_replacement=NEW,preserved_original_column=OLD,
        backup_directory=str(backup.relative_to(ROOT)),implementation_sha256=sha(ROOT/'src/transport/checkpoint18_descriptors_v2.py'),
        archive_sha256=sha(archive),wall_seconds=time.monotonic()-began,
        caveat='tie-averaged geometric proxy only; cannot establish tetrahedral coordination, free volume or causal control of mobility')
    (R/'checkpoint18_descriptor_shape_correction_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':main()
