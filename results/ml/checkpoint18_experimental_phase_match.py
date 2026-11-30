"""Match atomic structures, not formulas, to the Sato2012 Pmn21 experiment.

Publisher CIF download is blocked; numerical crystal/site tables are openly
readable at the official article URL. This reconstruction is explicitly labeled
as table-derived. It is not a substitute DFT input for feature/target generation.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Lattice,Structure
from pymatgen.analysis.structure_matcher import StructureMatcher,ElementComparator
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
from pymatgen.io.cif import CifWriter

ROOT=Path(__file__).resolve().parents[2]; R=ROOT/'results/ml'; sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha

def experimental_structure():
    # Sato et al. Acta Cryst. E68 i68-i69 (2012): crystal data and full fractional
    # atomic-coordinate table. Parenthetical standard uncertainties are retained
    # in the accompanying JSON, not invented as simulated coordinate noise.
    lattice=Lattice.orthorhombic(6.3133,5.3677,4.9685)
    species=['Li','Mn','Si','O','O','O']
    positions=[[.7503,-.1688,.995],[.5,.33172,.9968],[1.,.32090,.9851],
               [.5,.6868,1.1569],[.5,.3867,.5804],[.7887,.1799,1.0979]]
    structure=Structure.from_spacegroup(31,lattice,species,positions)
    assert len(structure)==16 and structure.composition.reduced_formula=='Li2MnSiO4'
    return structure

def main():
    verify(); source=experimental_structure(); parents=json.loads((R/'checkpoint18_parent_structures.json').read_text())
    directory=R/'checkpoint18_sources'; directory.mkdir(exist_ok=True)
    CifWriter(source).write_file(directory/'Sato2012_table_reconstruction.cif')
    facts={'doi':'10.1107/S1600536812035040','source_url':'https://journals.iucr.org/e/issues/2012/09/00/wm2658/index.html',
        'location':'Crystal data and Fractional atomic coordinates table; 295 K; Pmn21; full central values',
        'authors':['Mineo Sato','Tadashi Ishigaki','Kazuyoshi Uematsu','Kenji Toda','Hirokazu Okawa'],
        'reference_type':'experimental single-crystal XRD; structure reconstruction only',
        'cif_download_status':'publisher download returned HTTP 403; reconstructed from openly displayed numeric tables',
        'lattice_A':[6.3133,5.3677,4.9685],'lattice_standard_uncertainties_A':[.0016,.0014,.0012],
        'temperature_K':295,'spacegroup_number':31,'Z':2,'source_structure':source.as_dict(),
        'structure_use':'identity benchmark only; not mixed into DFT structural features or labels'}
    (directory/'Sato2012_crystallographic_evidence.json').write_text(json.dumps(facts,indent=2)+'\n')
    rows=[]
    for mid in ['mp-559240','mp-759726','mp-850798']:
        parent=Structure.from_dict(parents[mid]); sym=SpacegroupAnalyzer(parent,symprec=.01)
        primitive=sym.get_primitive_standard_structure()
        for tolerance in [.10,.20,.30]:
            matcher=StructureMatcher(ltol=.15,stol=tolerance,angle_tol=3,primitive_cell=True,scale=True,
                                     attempt_supercell=True,comparator=ElementComparator())
            fit=matcher.fit(source,parent); distance=matcher.get_rms_dist(source,parent) if fit else None
            rows.append(dict(material_id=mid,experimental_doi=facts['doi'],experimental_phase='beta-II Pmn21 Li2MnSiO4',
                prototype_spacegroup_number=sym.get_space_group_number(),prototype_spacegroup_symbol=sym.get_space_group_symbol(),
                experimental_atom_count=len(source),parent_atom_count=len(parent),primitive_standard_atom_count=len(primitive),
                lattice_length_tolerance=.15,site_tolerance_normalized=tolerance,angle_tolerance_degree=3,
                species_preserving_structure_match=fit,
                normalized_RMS_displacement=distance[0] if distance else np.nan,
                normalized_max_displacement=distance[1] if distance else np.nan,
                volume_per_atom_relative_difference=(parent.volume/len(parent))/(source.volume/len(source))-1,
                transformation_status='pymatgen primitive/supercell/translation match; scaling allowed for DFT versus XRD',
                evidence_strength='atomic-coordinate structure match, not formula-only' if fit else 'does not match this experimental polymorph',
                does_not_establish='DFT vacancy-endpoint convergence, complete rate network, or finite-SOC mobility'))
    result=pd.DataFrame(rows); result.to_csv(R/'checkpoint18_experimental_phase_match.csv',index=False)
    verify(); print(result.to_string(index=False))

if __name__=='__main__': main()
