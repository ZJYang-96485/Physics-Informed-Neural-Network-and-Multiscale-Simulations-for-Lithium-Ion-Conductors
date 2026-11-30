"""Same physical periodic configurations under alternate representations.

No relaxation, new phase, SOC change or extra material observation is created.
Replication repeats the complete source defect arrangement and vacancy fraction.
Raw lattice metrics are expected to change and are kept out of primary inputs.
"""
import argparse,io,json,sys,time,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Structure
from pymatgen.io.ase import AseAtomsAdaptor

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_descriptors_v2 import configuration_descriptors


def representations(s):
    reverse=Structure(s.lattice,list(reversed(s.species)),list(reversed(s.frac_coords)))
    shear=s.copy();shear.make_supercell([[1,1,0],[0,1,0],[0,0,1]])
    repeated=s.copy();repeated.make_supercell([2,1,1])
    q,_=np.linalg.qr(np.array([[1.,2,3],[-3,1,2],[2,-3,1]]))
    rotated=Structure(s.lattice.matrix@q,s.species,s.frac_coords+np.array([.137,.271,.389]),to_unit_cell=True)
    return [('reverse_atom_order',reverse),('unimodular_shear',shear),('identical_periodic_replication',repeated),('rigid_rotation_and_translation',rotated)]


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int);args=ap.parse_args();verify()
    selected=pd.read_csv(R/'checkpoint18_dft_structure_candidate_features.csv')
    registry=pd.read_csv(R/'checkpoint18_mobility_feature_registry.csv')
    if args.limit:selected=selected.head(args.limit)
    tier='probe' if args.limit else 'full'
    output=R/f'checkpoint18_descriptor_invariance_{tier}.csv'
    provenance=R/f'checkpoint18_descriptor_invariance_{tier}_summary.json'
    paths=[Path(__file__),ROOT/'src/transport/checkpoint18_descriptors_v2.py',ROOT/'src/transport/checkpoint18_descriptors.py']
    hashes={str(p.relative_to(ROOT)):sha(p) for p in paths}
    if output.exists():
        old=json.loads(provenance.read_text())
        if old['code_sha256']!=hashes:raise ValueError('Implementation changed; preserve prior audit and version a new run')
        done=set(pd.read_csv(output).material_id)
    else:done=set()
    specification=dict(status='running',physical_scope='same periodic defect geometry, no new observations',
        planned_parent_structures=len(selected),representations_per_parent=4,code_sha256=hashes,
        volume_tolerance='relative1e-7 certified Voronoi partition; full source neighborhood search retained',
        comparison_tolerance='per-feature abs1e-7 + rel1e-8, with density scaled comparisons',
        excluded_raw_lattice_metrics='intentionally representation dependent, not primary predictors',
        no_ML_fitting=True,no_DFT_jobs=True)
    provenance.write_text(json.dumps(specification,indent=2)+'\n')
    primary=set(registry[registry.primary_proposed].feature_name)
    with zipfile.ZipFile('/tmp/checkpoint17_nebDFT2k.zip') as bundle:
        for index,row in enumerate(selected.to_dict('records'),1):
            if row['material_id'] in done:continue
            atoms=read(io.StringIO(bundle.read(row['source_member']).decode()),format='extxyz',index=0)
            original=AseAtomsAdaptor.get_structure(atoms);base,base_status=configuration_descriptors(original,include_voronoi=True)
            if not base_status['certified_complete']:raise ValueError('Baseline Voronoi uncertified')
            rows=[];started=time.monotonic()
            for label,s in representations(original):
                changed,proof=configuration_descriptors(s,include_voronoi=True)
                for key,value in base.items():
                    alternate=changed[key];relative=abs(alternate-value)/max(abs(value),1e-30)
                    finite_match=(np.isnan(value) and np.isnan(alternate)) or np.isclose(value,alternate,atol=1e-7,rtol=1e-8)
                    rows.append(dict(material_id=row['material_id'],representation=label,feature=key,
                        original_value=value,alternate_value=alternate,absolute_difference=abs(alternate-value),
                        relative_difference=relative,invariant_within_tolerance=bool(finite_match),
                        primary_proposed=key in primary,Voronoi_certificate=bool(proof['certified_complete']),
                        original_atoms=len(original),alternate_atoms=len(s),new_material_observation=False))
            pd.DataFrame(rows).to_csv(output,mode='a',header=not output.exists(),index=False)
            if index%10==0:print('Invariance parents',index,'/',len(selected),'last wall',round(time.monotonic()-started,2),flush=True)
    audit=pd.read_csv(output);fail=audit[audit.primary_proposed & ~audit.invariant_within_tolerance]
    specification.update(status='complete',completed_parents=audit.material_id.nunique(),
        comparisons=len(audit),primary_comparison_failures=len(fail),
        primary_failed_features=fail.feature.value_counts().to_dict(),
        all_Voronoi_certified=bool(audit.Voronoi_certificate.all()),
        source_shape_legacy_differences=int(((audit.feature=='f_four_nearest_anion_tetra_angle_variance_deg2_mean') & ~audit.invariant_within_tolerance).sum()),
        material_labels_created=0)
    if any(sha(ROOT/name)!=digest for name,digest in hashes.items()):raise RuntimeError('Implementation changed during audit')
    provenance.write_text(json.dumps(specification,indent=2)+'\n');verify();print(json.dumps(specification,indent=2),flush=True)


if __name__=='__main__':main()
