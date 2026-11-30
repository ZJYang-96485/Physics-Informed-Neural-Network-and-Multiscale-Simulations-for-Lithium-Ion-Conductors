"""Primary-paper audit of eight existing olivine leads, no cohort merging.

The original 71-path provisional cathode selection and all source CSVs remain
frozen. This produces a separately versioned evidence review, not new labels.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.util.coord import pbc_shortest_vectors

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--existing-json',type=Path,default=Path('/tmp/EM-COMPLETE-DATASET.json'));args=ap.parse_args();verify()
    raw=json.loads(args.existing_json.read_text());source_hash=sha(args.existing_json)
    if source_hash!='fe8347abbbdb6d941805f645b7d5651eb919ecd3649c12f44535b948a737d8cd':
        raise ValueError('Existing frozen-audit upstream snapshot differs; do not silently acquire or merge a replacement')
    expected={('Mn','dilute_ion'):.33,('Mn','dilute_vacancy'):.25,
        ('Fe','dilute_ion'):.20,('Fe','dilute_vacancy'):.27,
        ('Co','dilute_ion'):.11,('Co','dilute_vacancy'):.36,
        ('Ni','dilute_ion'):.12,('Ni','dilute_vacancy'):.13}
    leads=pd.read_csv(ROOT/'data/processed/cathode_migration_barrier_leads.csv').set_index('source_record_id')
    rows=[]
    for r in raw:
        if 'morgan2003li' not in r.get('bibtex',''):continue
        a,b=r['structure_ini'],r['structure_fin']
        initial=Structure(a['lattice_mat'],a['elements'],a['coords'],coords_are_cartesian=a['cartesian'])
        final=Structure(b['lattice_mat'],b['elements'],b['coords'],coords_are_cartesian=b['cartesian'])
        same_lattice=np.allclose(initial.lattice.matrix,final.lattice.matrix,atol=1e-9,rtol=0)
        same_order=initial.species==final.species
        if not same_lattice or not same_order:raise ValueError('Olivine endpoint correspondence changed')
        pair=pbc_shortest_vectors(initial.lattice,initial.frac_coords,final.frac_coords)
        displacement=np.linalg.norm(pair[np.arange(len(initial)),np.arange(len(initial))],axis=1)
        moving=int(displacement.argmax());counts=initial.composition.get_el_amt_dict()
        metal=next(e for e in ['Mn','Fe','Co','Ni'] if e in counts)
        formula_units=int(counts['P']);Li=int(counts['Li'])
        limit='dilute_ion' if Li==1 else 'dilute_vacancy'
        target=expected[(metal,limit)];source=f"Devi2025:{r['jid']}";old=leads.loc[source]
        rows.append(dict(source_record_id=source,jid=r['jid'],source_json_sha256=source_hash,
            system_name=r['sys_name'],formula=initial.composition.formula,mobile_ion='Li',
            source_nominal_space_group=r['space_group'],composition_limit=limit,
            original_paper_DOI='10.1149/1.1633511',original_paper_location='Table I; Calculation Methods, A30; Eq1 and discussion, A31',
            original_bibtex_year=2003,original_online_year=2003,original_issue_year=2004,
            original_paper_formula_units=8,original_paper_Li_count=1 if limit=='dilute_ion' else 7,
            original_paper_occupancy=1/8 if limit=='dilute_ion' else 7/8,
            reconstructed_formula_units=formula_units,reconstructed_Li_count=Li,reconstructed_occupancy=Li/formula_units,
            original_barrier_eV=target,existing_dataset_barrier_eV=r['target'],
            barrier_value_matches_original_table=abs(r['target']-target)<1e-10,
            original_barrier_protocol='PW-GGA, ultrasoft potentials, ferromagnetic, fixed limiting-state lattice; original eight-formula-unit NEB',
            reconstructed_endpoint_protocol='dataset workflow reconstructs structures; per-record calc_metadata absent from this619-row snapshot',
            original_supercell_or_SOC_identity_verified=False,
            exact_initial_final_atom_order=True,same_endpoint_lattice=True,
            moving_atom_index=moving,moving_atom_identity=initial[moving].specie.symbol,
            hop_MIC_A=float(displacement[moving]),nonmoving_atoms_changed_above_1e_6_A=int(sum(displacement[np.arange(len(initial))!=moving]>1e-6)),
            original_endpoint_forces_available=False,NEB_images_available=False,IS_TS_phonons_available=False,
            original_source_role=old['cathode_role_evidence'],CP18_role_review='cathode family confirmed by original article; original-path configuration linkage unresolved',
            old_71_path_population_modified=False,strict_LiTraj_protocol_cohort_eligible=False,
            material_mobility_label_eligible=False,
            recommendation='retain as practical olivine cathode literature lead; new same-protocol structure/path/phonon calculations required before mobility target',
            assumption_caution='No attempt frequency adopted: original diffusion estimates use assumed1e12Hz; no experimental mobility or harmonic prefactor label'))
    table=pd.DataFrame(rows)
    if len(table)!=8 or not table.barrier_value_matches_original_table.all():raise ValueError('Original olivine barrier table did not reconcile')
    table.to_csv(R/'checkpoint18_devi_olivine_provenance_audit.csv',index=False)
    summary=dict(existing_snapshot_records=len(raw),paper_records=621,
        exact_current_GitHub_blob_match='see checkpoint18_sources/Devi_snapshot_version_evidence.json',
        local_rows_with_calc_metadata=sum('calc_metadata' in r for r in raw),
        olivine_records_reviewed=len(table),barriers_match_primary_TableI=True,
        original_vs_reconstructed_supercell_and_concentration_match=False,
        new_real_mobility_labels=0,original_71_cathode_paths_preserved=True,
        interpretation='cathode role is supported; reconstructed endpoint-to-original-NEB identity is not established by a copied numeric barrier')
    (R/'checkpoint18_devi_olivine_audit_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
