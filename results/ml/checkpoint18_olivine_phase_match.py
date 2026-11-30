"""Numerical phase checks for the existing reconstructed Fe olivine leads.

Experimental coordinates are transcribed from Nishimura et al. (2008), original
publisher supplement Table S1 and Figure S2-A, and visually checked. The Li-rich
vacancy endpoint is restored only for a STOICHIOMETRIC PROTOTYPE comparison by
adding the proposed vacant endpoint. This is not a new relaxed structure or a
verified original NEB input. No synthetic restored geometry becomes a feature.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure,Lattice
from pymatgen.analysis.structure_matcher import StructureMatcher

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';SOURCES=R/'checkpoint18_sources'
sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def experimental_lifepo4():
    return Structure.from_spacegroup(62,Lattice.orthorhombic(10.32884,6.00684,4.69236),
        ['Li','Fe','P','O','O','O'],[[0,0,0],[.28210,.25,.97535],[.09512,.25,.4180],
        [.09709,.25,.7418],[.45693,.25,.2060],[.15474,.04636,.28508]])


def experimental_fepo4():
    return Structure.from_spacegroup(62,Lattice.orthorhombic(9.82188,5.79331,4.78400),
        ['Fe','P','O','O','O'],[[.27476,.25,.95047],[.09328,.25,.3884],
        [.11917,.25,.7097],[.44138,.25,.1609],[.16723,.04660,.2508]])


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--existing-json',type=Path,default=Path('/tmp/EM-COMPLETE-DATASET.json'));args=ap.parse_args();verify()
    raw={int(r['jid']):r for r in json.loads(args.existing_json.read_text())}
    rich=experimental_lifepo4();poor=experimental_fepo4()
    assert len(rich)==28 and len(poor)==24
    rich.to(filename=SOURCES/'Nishimura2008_TableS1_LiFePO4_reconstruction.cif')
    poor.to(filename=SOURCES/'Nishimura2008_FigS2A_FePO4_reconstruction.cif')
    tests=[]
    for jid in [275,550]:
        record=raw[jid];a=record['structure_ini'];b=record['structure_fin']
        structure=Structure(a['lattice_mat'],a['elements'],a['coords'],coords_are_cartesian=a['cartesian'])
        if jid==275:
            final=Structure(b['lattice_mat'],b['elements'],b['coords'],coords_are_cartesian=b['cartesian'])
            comparison=structure.copy();comparison.append('Li',final[0].frac_coords)
            reference=rich;comparison_basis='vacancy-site restoration for stoichiometric prototype comparison only; not relaxed or used as a feature'
        else:
            comparison=structure.copy();comparison.remove_species(['Li'])
            reference=poor;comparison_basis='remove dilute Li for FePO4 host-prototype comparison only; composition/state match not claimed'
        for tolerance in [.05,.1,.2,.3]:
            matcher=StructureMatcher(ltol=.15,stol=tolerance,angle_tol=3,primitive_cell=True,attempt_supercell=True,scale=True)
            rms=matcher.get_rms_dist(reference,comparison)
            tests.append(dict(source_record_id=f'Devi2025:{jid}',comparison_basis=comparison_basis,
                experimental_reference='LiFePO4 room-temperature air; TableS1' if jid==275 else 'FePO4 room-temperature; FigS2-A',
                experimental_DOI='10.1038/nmat2251',species_preserving_prototype_match=rms is not None,
                site_tolerance_normalized=tolerance,length_tolerance_fraction=.15,angle_tolerance_deg=3,
                uniform_volume_scaling_for_matching=True,normalized_RMS=rms[0] if rms else np.nan,
                normalized_maximum_site_deviation=rms[1] if rms else np.nan,
                original_NEB_structure_identity_verified=False,protocol_cohort_compatibility_verified=False,
                exact_SOC_experimental_match=False,real_mobility_target_available=False))
    table=pd.DataFrame(tests);table.to_csv(R/'checkpoint18_olivine_phase_match.csv',index=False)
    metadata=dict(primary_DOI='10.1038/nmat2251',
        publisher_supplement_URL='https://static-content.springer.com/esm/art%3A10.1038%2Fnmat2251/MediaObjects/41563_2008_BFnmat2251_MOESM3_ESM.pdf',
        local_pdf_sha256=sha(Path('/tmp/checkpoint18_Nishimura2008_SI.pdf')),
        numeric_sources=['TableS1 page1; LiFePO4 lattice and all asymmetric sites','FigS2-A page3; FePO4 lattice and all asymmetric sites'],
        figure_table_visual_inspection='page1 rendered via Poppler; lattice/site values visually checked',
        temperature='room temperature as reported; no numerical temperature invented',
        caveat='prototype reconstruction supports phase geometry only; never establishes original8-FU NEB correspondence to16-FU dataset records')
    (SOURCES/'Nishimura2008_structure_evidence.json').write_text(json.dumps(metadata,indent=2)+'\n')
    verify();print(table.to_string(index=False))


if __name__=='__main__':main()
