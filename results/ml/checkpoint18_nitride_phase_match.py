"""Targeted non-cathode methodology fallback, exact experimental coordinates."""
import json,sys
from pathlib import Path
import pandas as pd
from pymatgen.core import Structure,Lattice
from pymatgen.io.cif import CifWriter
from pymatgen.analysis.structure_matcher import StructureMatcher

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    verify();source='https://edoc.ub.uni-muenchen.de/16382/1/Zeuner_Martin.pdf'
    # Numeric crystallographic facts: Zeuner2009 thesis printed pp114–115,
    # Tables7-2/7-3 (PDF pages128–129); synthesis paper Zeuner2010 is separate.
    experiment=Structure.from_spacegroup(205,Lattice.cubic(10.569),
        ['Ca','Ca','Si','N','N','Li'],
        [[.20499,.20499,.20499],[.5,0,0],[.48475,.37258,.25162],
         [.2813,.1097,.0036],[.2759,.1378,.4214],[.2217,-.0476,.1136]])
    if len(experiment)!=108:raise AssertionError('Experimental multiplicity reconstruction failed')
    out=R/'checkpoint18_sources/Zeuner2009_Li2CaSi2N4_table_reconstruction.cif'
    CifWriter(experiment).write_file(out)
    parent=Structure.from_dict(json.loads((R/'checkpoint18_parent_structures.json').read_text())['mp-1199122'])
    rows=[]
    for tolerance in [.05,.1,.2,.3]:
        matcher=StructureMatcher(ltol=.15,stol=tolerance,angle_tol=3,primitive_cell=True,attempt_supercell=True,scale=True)
        rms=matcher.get_rms_dist(parent,experiment)
        rows.append(dict(material_id='mp-1199122',parent_formula=parent.composition.reduced_formula,
            experimental_formula=experiment.composition.reduced_formula,spacegroup_number=205,
            experimental_temperature_K=295.,experimental_temperature_uncertainty_K=2.,
            experimental_lattice_a_A=10.569,experimental_lattice_uncertainty_A=.012,
            site_tolerance_normalized=tolerance,species_preserving_structure_match=rms is not None,
            normalized_RMS_displacement=None if rms is None else rms[0],normalized_max_displacement=None if rms is None else rms[1],
            volume_per_atom_relative_difference=(parent.volume/len(parent))/(experiment.volume/len(experiment))-1,
            experimental_coordinate_source=source,coordinate_source_location='thesis printed pp114–115, Tables7-2/7-3; PDF pages128–129',
            synthesis_paper_doi='10.1002/ejic.201000671',methodology_only=True,cathode_claim=False,
            transport_evidence='thesis p118 argues ionic conduction is unlikely from geometry; no measured mobility reported',
            identity_scope='experimentally supported parent phase; not experimental vacancy composition or target mobility'))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_nitride_phase_match.csv',index=False)
    evidence=dict(source_url=source,source_kind='primary author thesis, 2009',
        paper_doi='10.1002/ejic.201000671',numerical_location='Tables7-2/7-3; printed pp114–115',
        source_lattice_pm='1056.9(12)',conversion='1 pm = 0.01 angstrom',
        reconstructed_structure_sha256=sha(out),not_original_publisher_CIF=True,
        data_scope='numerical lattice/coordinates and species only; no transport numbers inferred',
        methodology_only=True)
    (R/'checkpoint18_sources/Zeuner2009_structure_evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
    verify();print(pd.DataFrame(rows)[['site_tolerance_normalized','species_preserving_structure_match','normalized_RMS_displacement']].to_string(index=False))


if __name__=='__main__':main()
