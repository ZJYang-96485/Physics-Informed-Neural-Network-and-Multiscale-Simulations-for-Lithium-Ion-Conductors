"""Check the covered Li3NbS4 graph against an actual experimental phase.

Reconstruct Hatz2021 TablesS1/S5 and compare two exact existing BVEL parents.
No new dataset acquisition, no barrier transfer and no new material labels.
"""
import io,json,sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import iread
from pymatgen.io.ase import AseAtomsAdaptor
from pymatgen.core import Lattice,Structure
from pymatgen.analysis.structure_matcher import StructureMatcher
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';S=R/'checkpoint18_sources'
sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def reconstruct():
    return Structure.from_spacegroup(217,Lattice.cubic(10.2865),['Li','S','S','Nb'],
        [[.1347,.1347,.3744],[.37952,.37952,.13603],[.11391,.11391,.11391],[.359854,.359854,.359854]])


def main():
    verify();reference=reconstruct()
    if len(reference)!=64 or reference.composition.get_el_amt_dict()!={'Li':24.,'Nb':8.,'S':32.}:
        raise ValueError('Experimental coordinate expansion did not reproduce Li24Nb8S32')
    reference.to(filename=S/'Hatz2021_TableS5_ordered_Li3NbS4_reconstruction.cif')
    archive=ROOT/'data/raw/litraj_BVEL13k.zip';z=zipfile.ZipFile(archive);wanted={'mp-755309','mp-769032'};found={}
    for member in z.namelist():
        if not member.endswith('.xyz'):continue
        payload=z.read(member).decode()
        if not any(mid in payload for mid in wanted):continue
        for atoms in iread(io.StringIO(payload),index=':',format='extxyz'):
            mid=str(atoms.info.get('material_id',''))
            if mid in wanted:found[mid]=dict(source_member=member,structure=AseAtomsAdaptor.get_structure(atoms).as_dict())
    if set(found)!=wanted:raise ValueError('Exact existing parent not recovered; do not substitute a formula match')
    (S/'Li3NbS4_existing_BVEL_parent_structures.json').write_text(json.dumps(found,indent=2)+'\n')
    rec=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv');rows=[]
    for mid,item in sorted(found.items()):
        structure=Structure.from_dict(item['structure']);sym=SpacegroupAnalyzer(structure,symprec=.01)
        for tolerance in [.05,.1,.2,.3]:
            matcher=StructureMatcher(ltol=.15,stol=tolerance,angle_tol=3,primitive_cell=True,attempt_supercell=True,scale=True)
            rms=matcher.get_rms_dist(reference,structure)
            rows.append(dict(material_id=mid,parent_formula=structure.composition.reduced_formula,
                parent_atom_count=len(structure),parent_spacegroup=sym.get_space_group_symbol(),
                source_archive=str(archive.relative_to(ROOT)),source_member=item['source_member'],
                experimental_phase='ordered I-43m Li3NbS4',experimental_temperature_K=295.,
                site_tolerance_normalized=tolerance,length_tolerance_fraction=.15,angle_tolerance_deg=3.,
                uniform_volume_scaling_for_match=True,species_preserving_structure_match=matcher.fit(reference,structure),
                normalized_RMS=rms[0] if rms else np.nan,normalized_maximum_site_deviation=rms[1] if rms else np.nan,
                DFT_path_count=int((rec.material_id==mid).sum()),
                experimental_transport_evidence_transfer_to_available_DFT_path=False,
                source_reference='Hatz2021 doctoral thesis, Section4.1, TableS1(p69), TableS5(p73)',
                source_url='https://edoc.ub.uni-muenchen.de/28998/1/Hatz_Anna-Katharina.pdf',
                interpretation='source DFT phase fails the checked ordered experimental phase match' if mid=='mp-755309' else
                    'different parent phase matches experiment but has no paths in the existing DFT archive'))
    table=pd.DataFrame(rows);table.to_csv(R/'checkpoint18_sulfide_phase_match.csv',index=False)
    evidence=dict(source_title='Solid electrolytes and sulfide-based cathodes for next-generation solid-state-batteries: Synthesis, transport properties and nanostructure engineering',
        source_author='Anna-Katharina Hatz',source_type='doctoral thesis; primary author experimental data',year=2021,
        source_url='https://edoc.ub.uni-muenchen.de/28998/',
        PDF_url='https://edoc.ub.uni-muenchen.de/28998/1/Hatz_Anna-Katharina.pdf',
        PDF_sha256=sha(Path('/tmp/checkpoint18_Hatz2021.pdf')),
        numerical_source='TablesS1/S5; printed and PDF pages69/73',atomic_coordinate_table_visually_checked=True,
        experimental_lattice_A=10.2865,experimental_space_group=217,
        expanded_cell_composition=reference.composition.formula,expanded_Z_Li3NbS4=8,
        computed_density_g_cm3=float(reference.density),reported_density_g_cm3=2.953,
        internal_source_inconsistency='main Table1 says Z8; supporting TableS1 says Z1. Coordinate expansion, density and reported F000912 support eight reduced formula units. Both source statements are retained.',
        BVEL_source_sha256=sha(archive),additional_dataset_downloaded=False,
        barrier_transfer_forbidden='No path for the matching I-43m parent is present; the P-43m source barrier cannot be relabeled by formula.')
    (S/'Hatz2021_Li3NbS4_phase_evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
    verify();print(table[['material_id','parent_spacegroup','site_tolerance_normalized','species_preserving_structure_match','DFT_path_count']].to_string(index=False))


if __name__=='__main__':main()
