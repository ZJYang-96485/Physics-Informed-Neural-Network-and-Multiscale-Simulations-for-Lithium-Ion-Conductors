"""Recover exact MP identifier links across numeric/alphabetic representations.

Use the installed official Emmet AlphaID implementation, preserving raw strings.
An identifier equivalence is not independent verification of crystal geometry,
SOC, experimental synthesis, or a DFT-protocol match. MP electrode properties
remain external annotations; they are never added to the mobility feature set.
"""
import hashlib,importlib.metadata,json,re,sys
from pathlib import Path
import numpy as np
import pandas as pd
from emmet.core.mpid import AlphaID
import emmet.core.mpid as mpid_module

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def canonical_mp_id(raw):
    if not isinstance(raw,str) or not re.fullmatch(r'mp-(?:[a-z]+|\d+)',raw):
        raise ValueError('Expected an unambiguous simple prefixed MP identifier')
    # Public formatted property preserves official legacy-cutoff semantics.
    # Do not use AlphaID/MPID objects as mixed dictionary keys: first serialize
    # to the same canonical string representation explicitly.
    return str(AlphaID(raw).formatted)


def main():
    verify()
    electrodes=pd.read_csv(ROOT/'data/processed/mp_li_na_insertion_electrode_summary.csv')
    parents=pd.read_csv(R/'checkpoint18_parent_structure_crosswalk.csv').set_index('material_id')
    mapping=[];links=[];direct_count=0
    for row in electrodes.to_dict('records'):
        for side in ['charge','discharge']:
            raw=row['id_'+side];canonical=canonical_mp_id(raw)
            mapping.append(dict(mp_row=row['mp_row'],endpoint=side,raw_MP_identifier=raw,
                canonical_MP_identifier=canonical,integer_identifier=int(AlphaID(raw)),
                ID_representation_changed=raw!=canonical,
                method='installed emmet.core.mpid.AlphaID.formatted; no formula matching',
                MP_database_version=row['mp_database_version']))
            direct_count+=int(raw in parents.index)
            if canonical not in parents.index:continue
            parent=parents.loc[canonical]
            links.append(dict(mp_row=row['mp_row'],material_id=canonical,endpoint=side,
                raw_MP_identifier=raw,canonical_MP_identifier=canonical,
                parent_formula=parent.parent_formula,source_DFT_path_count=parent.DFT_path_count,
                mobile_ion=row['mobile_ion'],mobile_identity_compatible=row['mobile_ion']=='Li',
                formula_charge=row['formula_charge'],formula_discharge=row['formula_discharge'],
                MP_average_voltage_V=row['average_voltage_V'],MP_capacity_mAh_g=row['capacity_mAh_g'],
                MP_stability_charge_eV_atom=row['stability_charge_eV_atom'],
                MP_stability_discharge_eV_atom=row['stability_discharge_eV_atom'],
                MP_max_delta_volume_fraction=row['max_delta_volume_fraction'],
                MP_database_version=row['mp_database_version'],MP_source_url=row['source_url'],
                canonical_material_url='https://materialsproject.org/materials/'+canonical,
                literal_identifier_link=True,full_atomic_structure_correspondence_verified=False,
                exact_DFT_vacancy_SOC_correspondence_verified=False,
                MP_DFT_protocol_matches_LiTraj_verified=False,
                experimental_cathode_identity_established_by_MP_link=False,
                primary_mobility_feature_eligible=False,
                interpretation='computed insertion-electrode annotation only; exact identifier representation link, not an experimental transport label'))
    crosswalk=pd.DataFrame(links);crosswalk.to_csv(R/'checkpoint18_mp_electrode_identity_crosswalk.csv',index=False)
    pd.DataFrame(mapping).to_csv(R/'checkpoint18_MP_identifier_representation_audit.csv',index=False)
    counts=crosswalk.groupby('endpoint').agg(endpoint_links=('material_id','size'),unique_LiTraj_parents=('material_id','nunique')).to_dict('index')
    selected=crosswalk[crosswalk.material_id=='mp-559240']
    summary=dict(existing_MP_electrode_rows=len(electrodes),source_database_versions=electrodes.mp_database_version.value_counts().to_dict(),
        raw_string_links=direct_count,canonical_identifier_links=len(crosswalk),
        unique_LiTraj_parent_IDs_linked=crosswalk.material_id.nunique(),endpoint_counts=counts,
        ID_method='official AlphaID numeric/base26 representation, formatted using installed legacy cutoff; no inferred aliases',
        emmet_core_version=importlib.metadata.version('emmet-core'),
        installed_mpid_module_sha256=sha(Path(mpid_module.__file__)),
        official_source_url='https://github.com/materialsproject/emmet/blob/main/emmet-core/emmet/core/mpid.py',
        selected_cathode_MP_annotations=selected[['mp_row','endpoint','MP_average_voltage_V','MP_capacity_mAh_g',
            'MP_stability_charge_eV_atom','MP_stability_discharge_eV_atom']].to_dict('records'),
        original_source_datasets_modified=False,primary_feature_matrix_changed=False,additional_dataset_downloaded=False,
        caveat='Computed endpoint stability does not determine finite-temperature or Li1.9375MnSiO4 vacancy-state stability; average voltage/capacity refer to the archived electrode composition interval')
    (R/'checkpoint18_mp_linkage_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
