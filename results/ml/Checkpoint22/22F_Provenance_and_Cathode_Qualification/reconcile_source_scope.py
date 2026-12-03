"""Test newly recovered author scope/nominal-composition definitions locally."""
import gzip,json,sys
from collections import defaultdict
import pandas as pd
from pymatgen.core import Structure,Composition
from pymatgen.analysis.structure_matcher import StructureMatcher
from preservation import ROOT,OUT,E,dump
sys.dont_write_bytecode=True

def signature(s):
    return tuple(sorted((str(k),round(v,9)) for k,v in s.composition.fractional_composition.items()))

def main():
    raw=json.load(gzip.open(ROOT/'results/ml/Checkpoint20A/XGBoost/sources/fpdeerr_ion_migration_neb_reference.json.gz','rt'))
    matcher=StructureMatcher() # newly documented author default:scale=True
    records={};missing=[]
    for key,r in raw['pathways'].items():
        source=r['full_fp_neb_input'];images=sorted(r['dft_neb_reference']['images'],key=lambda x:x['image_index'])
        values=[Structure.from_dict(source['source_start_endpoint_structure']),Structure.from_dict(source['source_end_endpoint_structure']),
                Structure.from_dict(images[0]['structure']),Structure.from_dict(images[-1]['structure'])]
        records[key]=values
        nominal=Composition(r['identifiers']['sum_formula']);modeled=set(x.specie.symbol for x in values[2])
        absent=sorted({e.symbol for e in nominal.elements}-modeled)
        missing.append(dict(source_record_id='FPDeErr2026:'+key,icsd_id=r['identifiers']['icsd_id'],
             nominal_formula=r['identifiers']['sum_formula'],modeled_DFT_formula=values[2].composition.alphabetical_formula,
             nominal_species_absent_from_modeled_DFT=';'.join(absent),has_nominal_only_species=bool(absent),
             criterion='element-set absence,not fractional-composition mismatch;vacancy population kept separate',
             source_reference='https://doi.org/10.6084/m9.figshare.33332610.v2'))
    pd.DataFrame(missing).to_csv(OUT/'nominal_species_scope_reconciliation.csv',index=False)
    results=[];matches=[]
    for variant,label in enumerate(['unrelaxed_initial','unrelaxed_final','DFT_initial','DFT_final']):
        ids={key.split('|')[0] for key in records};leader={k:k for k in ids}
        def root(k):
            while leader[k]!=k:k=leader[k]
            return k
        possible=defaultdict(list)
        for key,s in records.items():possible[signature(s[variant])].append(key)
        for keys in possible.values():
            for i,key in enumerate(keys):
                a=key.split('|')[0]
                for other in keys[:i]:
                    b=other.split('|')[0]
                    if a==b or root(a)==root(b):continue
                    if matcher.fit(records[key][variant],records[other][variant]):
                        leader[root(a)]=root(b)
                        matches.append(dict(variant=label,source_ICSD=a,other_ICSD=b,source_path=key,other_path=other,
                           equivalence_definition='author documented default StructureMatcher with primitive reduction and volume scaling;not exact parent/path proof'))
        results.append(dict(variant=label,source_entries=len(ids),matched_material_groups=len({root(k) for k in ids}),
                            source_coordinate_version='preserved repository archive',volume_scaling_enabled=True))
    pd.DataFrame(results).to_csv(OUT/'documented_material_count_reproduction.csv',index=False)
    pd.DataFrame(matches).to_csv(OUT/'author_scope_material_aliases.csv',index=False)
    affected=pd.DataFrame(missing).query('has_nominal_only_species')
    dump('source_scope_summary.json',dict(documented_materials=106,local_reproduction=results,
        documented_nominal_species_mismatch_paths=9,documented_nominal_species_mismatch_ICSDs=5,
        local_nominal_species_mismatch_paths=len(affected),local_nominal_species_mismatch_ICSDs=affected.icsd_id.nunique(),
        CP22E_fractional_mismatch_materials=17,
        interpretation='CP22E17 normalized-composition differences and author9 absent-species paths use different definitions;neither source label is overwritten',
        current_deposit_archive_downloaded=False))
    print((OUT/'source_scope_summary.json').read_text())

if __name__=='__main__':main()
