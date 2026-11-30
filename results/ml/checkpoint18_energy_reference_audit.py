"""Audit BOTH archived ASE/VASP energy fields, preserving original labels.

No calculator or DFT job is constructed. The named serialized fields are read
directly from the original ExtXYZ headers and checked against source hashes.
The Gaussian-smearing free_energy is not a material's ionic/vibrational Gibbs
free energy at the future KMC temperature and is never used to replace a label.
"""
import argparse,hashlib,json,re,sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(R));from checkpoint18_preflight import verify,sha


def header_number(header,name):
    result=re.search(r'(?:^|\s)'+re.escape(name)+r'=([-+0-9.eE]+)(?:\s|$)',header)
    return float(result.group(1)) if result else np.nan


def energy_curve_metrics(energy):
    E=np.asarray(energy,float)
    if E.ndim!=1 or len(E)<3 or not np.isfinite(E).all():raise ValueError('Complete finite image-energy curve required')
    peak=float(E.max());minimum=float(E.min())
    return dict(initial=E[0],final=E[-1],forward=peak-E[0],reverse=peak-E[-1],
        KRA=peak-(E[0]+E[-1])/2,range=peak-minimum,maximum_index=int(E.argmax()),minimum_index=int(E.argmin()))


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,default=Path('/tmp/checkpoint17_nebDFT2k.zip'));args=ap.parse_args();verify()
    source=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv');rows=[];image_rows=[]
    with zipfile.ZipFile(args.archive) as archive:
        for row in source.itertuples(index=False):
            payload=archive.read(row.trajectory_member)
            if hashlib.sha256(payload).hexdigest()!=row.trajectory_sha256:raise AssertionError('Source member changed')
            lines=payload.decode().splitlines();cursor=0;images=[]
            while cursor<len(lines):
                if not lines[cursor].strip():cursor+=1;continue
                N=int(lines[cursor]);header=lines[cursor+1]
                energy=header_number(header,'energy');free=header_number(header,'free_energy')
                images.append((energy,free));cursor+=N+2
                image_rows.append(dict(edge_id=row.edge_id,material_id=row.material_id,image_index=len(images)-1,atom_count=N,
                    archived_energy_eV=energy,archived_free_energy_eV=free,energy_minus_free_energy_eV=energy-free,
                    source_member=row.trajectory_member,source_trajectory_sha256=row.trajectory_sha256,
                    primary_training_feature=False,physical_ionic_free_energy_label=False))
            if len(images)!=row.n_images:raise AssertionError('Header image count differs from verified source')
            values=np.array(images);complete=bool(np.isfinite(values).all())
            record=dict(edge_id=row.edge_id,material_id=row.material_id,atom_count=row.atom_count,n_images=len(images),
                both_named_energy_fields_complete=complete,source_member=row.trajectory_member,
                source_trajectory_sha256=row.trajectory_sha256,
                source_sigma_eV=.1,source_ISMEAR=0,
                original_label_preserved=True,free_energy_used_as_physical_Gibbs_label=False,
                energy_convention='literal archived ASE result keys; original ASE/VASP releases not independently documented')
            if complete:
                ordinary=energy_curve_metrics(values[:,0]);free=energy_curve_metrics(values[:,1])
                if abs(ordinary['range']-row.original_indexed_barrier_eV)>1e-8:raise AssertionError('Original indexed energy label differs')
                for name in ['forward','reverse','KRA','range']:
                    record[f'archived_energy_{name}_eV']=ordinary[name];record[f'archived_free_energy_{name}_eV']=free[name]
                    record[f'free_minus_energy_{name}_difference_eV']=free[name]-ordinary[name]
                record.update(energy_maximum_image_index=ordinary['maximum_index'],free_energy_maximum_image_index=free['maximum_index'],
                    energy_minimum_image_index=ordinary['minimum_index'],free_energy_minimum_image_index=free['minimum_index'],
                    maximum_image_sets_disjoint=not bool(set(np.flatnonzero(np.isclose(values[:,0],values[:,0].max(),atol=1e-8,rtol=0)))&set(np.flatnonzero(np.isclose(values[:,1],values[:,1].max(),atol=1e-8,rtol=0)))),
                    energy_minus_free_energy_min_eV=float((values[:,0]-values[:,1]).min()),
                    energy_minus_free_energy_max_eV=float((values[:,0]-values[:,1]).max()),
                    within_path_energy_convention_offset_spread_eV=float(np.ptp(values[:,0]-values[:,1])))
            rows.append(record)
    paths=pd.DataFrame(rows);images=pd.DataFrame(image_rows)
    paths.to_csv(R/'checkpoint18_litraj_energy_reference_audit.csv',index=False)
    images.to_csv(R/'checkpoint18_litraj_named_image_energies.csv',index=False)
    complete=paths[paths.both_named_energy_fields_complete];difference=complete.free_minus_energy_forward_difference_eV.abs()
    summary=dict(paths=len(paths),images=len(images),paths_with_both_named_fields=len(complete),
        maximum_absolute_forward_barrier_difference_eV=float(difference.max()),median_absolute_forward_barrier_difference_eV=float(difference.median()),
        paths_absolute_forward_difference_above_0p01eV=int((difference>.01).sum()),
        paths_absolute_forward_difference_above_0p05eV=int((difference>.05).sum()),
        paths_absolute_forward_difference_above_0p1eV=int((difference>.1).sum()),
        maximum_image_sets_disjoint_paths=int(complete.maximum_image_sets_disjoint.sum()),
        original_archive_sha256=sha(args.archive),original_source_labels_changed=0,physical_mobility_labels_created=0,
        interpretation='energy-reference/smearing-sensitivity diagnostic; neither proof of source error nor a corrected barrier dataset',
        current_ASE_reader_scope='Vasp.read_energy returns energy_free from TOTEN and energy_zero from the last energy-without-entropy/energy-sigma-to-zero field; source parser release still unverified',
        primary_documentation=['https://vasp.at/wiki/index.php/Smearing_technique',
            'https://docs.ase-lib.org/_modules/ase/calculators/vasp/vasp.html'],
        force_consistency='VASP documents forces/stress as derivatives of the smearing free energy, not automatically of the extrapolated sigma-to-zero energy',
        physical_temperature='ISMEAR0 Gaussian width0.1eV is not a Fermi-Dirac electronic temperature or the ionic KMC temperature',
        required_followup='benchmark k-point and smearing convergence, explicitly preserve both energy fields and source ASE/VASP versions; do not replace archived labels or use free_energy as node Gibbs energy')
    (R/'checkpoint18_litraj_energy_reference_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
