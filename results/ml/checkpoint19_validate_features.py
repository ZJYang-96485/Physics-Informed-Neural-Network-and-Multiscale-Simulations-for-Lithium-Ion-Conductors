"""Check all real source initial-site descriptors in equivalent representations.

No new material samples, targets or ML fits are created. Replication is a
geometric identity check only and never a claim about defect convergence.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path[:0]=[str(ROOT),str(R)]
from checkpoint19_preflight import verify,sha,UPSTREAM
from src.models.checkpoint19_geometry import as_structure,site_descriptors


def main():
    verify()
    data=pd.read_csv(R/'checkpoint19_modeling_dataset.csv')
    decisions=json.loads((R/'checkpoint19_feature_definition_decisions.json').read_text())
    names=decisions['new_initial_site_features']
    upstream={int(row['jid']):row for row in json.loads(UPSTREAM.read_text())}
    movers=pd.read_csv(R/'xgboost_source_structure_recovery_audit.csv').set_index('source_record_id')
    rng=np.random.default_rng(404)
    rotation,_=np.linalg.qr(rng.normal(size=(3,3)))
    U=np.array([[1,1,0],[0,1,1],[0,0,1]])
    records=[]
    for row in data.itertuples():
        s=as_structure(upstream[int(row.upstream_jid)]['structure_ini'])
        mover=int(movers.loc[row.source_record_id,'mobile_ion_mover_index_zero_based'])
        expected=np.array([getattr(row,name) for name in names])
        rotated=Structure(s.lattice.matrix@rotation,s.species,s.frac_coords+[.19,-.27,.41])
        order=np.arange(len(s))[::-1]
        permuted=Structure(s.lattice,[s.species[i] for i in order],s.frac_coords[order])
        shear=Structure(U@s.lattice.matrix,s.species,s.frac_coords@np.linalg.inv(U))
        repeated=s.copy();repeated.add_site_property('cp19_original_mover',[i==mover for i in range(len(s))])
        repeated.make_supercell([2,1,1])
        repeat_mover=next(i for i,site in enumerate(repeated) if site.properties['cp19_original_mover'])
        variants=[('rotation_translation',rotated,mover),('atom_reversal',permuted,len(s)-1-mover),
                  ('unimodular_basis',shear,mover),('exact_periodic_replication',repeated,repeat_mover)]
        for label,structure,index in variants:
            values,audit=site_descriptors(structure,index)
            actual=np.array([values[name] for name in names])
            difference=abs(actual-expected)
            passed=np.allclose(actual,expected,atol=1e-8,rtol=1e-8)
            records.append(dict(canonical_path_id=row.canonical_path_id,source_record_id=row.source_record_id,
                connected_group=row.connected_group,representation=label,
                maximum_absolute_difference=float(difference.max()),passed=bool(passed),
                point_voronoi_certified=audit['Voronoi']['certified_complete'],
                shell_certified=audit['certified_complete'],features_checked=len(names),
                additional_independent_material_observations=0))
        if len(records)%40==0:print('Verified representations:',len(records),flush=True)
    audit=pd.DataFrame(records)
    audit.to_csv(R/'checkpoint19_feature_invariance_audit.csv',index=False)
    summary=dict(status='passed' if audit.passed.all() else 'failed',
        path_records=len(data),representations_per_path=4,representation_checks=len(audit),
        individual_feature_comparisons=int(audit.features_checked.sum()),
        failures=int((~audit.passed).sum()),maximum_absolute_difference=float(audit.maximum_absolute_difference.max()),
        all_point_voronoi_certified=bool(audit.point_voronoi_certified.all()),
        new_predictors=names,source_data_sha256=sha(R/'checkpoint19_modeling_dataset.csv'),
        source_code_sha256={'geometry':sha(ROOT/'src/models/checkpoint19_geometry.py'),'script':sha(Path(__file__))},
        audit_sha256=sha(R/'checkpoint19_feature_invariance_audit.csv'),
        no_ML_fitting=True,no_new_material_observations=True)
    (R/'checkpoint19_feature_invariance_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    verify()
    print(json.dumps(summary,indent=2))
    if not audit.passed.all():raise SystemExit(1)


if __name__=='__main__':main()
