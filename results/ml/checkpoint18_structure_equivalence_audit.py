"""Species-aware parent equivalence and official split leakage audit.

Same-composition structural equivalence is narrower than a structural family.
This audit does not certify 867 independent families or merge target labels.
No species-anonymous cation swapping is allowed.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.analysis.structure_matcher import StructureMatcher

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify


def main():
    verify();parents={k:Structure.from_dict(v) for k,v in json.loads((R/'checkpoint18_parent_structures.json').read_text()).items()}
    paths=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv');splits=paths.groupby('material_id').official_split.first().to_dict()
    by_composition={}
    for mid,s in parents.items():by_composition.setdefault(s.composition.reduced_formula,[]).append(mid)
    clusters=[];pair_rows=[]
    matcher=StructureMatcher(ltol=.05,stol=.05,angle_tol=2,primitive_cell=True,attempt_supercell=True,scale=True)
    for formula,mids in sorted(by_composition.items()):
        mids=sorted(mids);links={mid:mid for mid in mids}
        def find(x):
            while links[x]!=x:x=links[x]
            return x
        for i,mid in enumerate(mids):
            for other in mids[i+1:]:
                rms=matcher.get_rms_dist(parents[mid],parents[other])
                if rms is not None:
                    a,b=find(mid),find(other);links[max(a,b)]=min(a,b)
                    pair_rows.append(dict(material_id_a=mid,material_id_b=other,parent_formula=formula,
                        normalized_RMS=float(rms[0]),normalized_max_displacement=float(rms[1]),
                        split_a=splits[mid],split_b=splits[other],cross_official_split=splits[mid]!=splits[other],
                        ltol=.05,stol=.05,angle_tolerance_deg=2,
                        match_scope='species-aware parent structure; not exact vacancy configuration or wider chemistry family'))
        for mid in mids:
            root=find(mid);cluster='parent_equivalence_'+hashlib.sha256((formula+'|'+root).encode()).hexdigest()[:12]
            clusters.append(dict(material_id=mid,parent_formula=formula,species_aware_parent_equivalence_group=cluster,
                conservative_same_composition_group='composition_'+hashlib.sha256(formula.encode()).hexdigest()[:12],
                official_split=splits[mid],grouping_scope='parent coordinates; related chemistries may need still broader family grouping',
                certified_independent_mobility_family=False))
    out=pd.DataFrame(clusters);out.to_csv(R/'checkpoint18_parent_equivalence_groups.csv',index=False)
    pair_columns=['material_id_a','material_id_b','parent_formula','normalized_RMS','normalized_max_displacement','split_a','split_b','cross_official_split','ltol','stol','angle_tolerance_deg','match_scope']
    pd.DataFrame(pair_rows,columns=pair_columns).to_csv(R/'checkpoint18_parent_equivalence_pairs.csv',index=False)
    multiple=out.groupby('species_aware_parent_equivalence_group').official_split.nunique()
    result=dict(parent_MP_IDs=len(parents),unique_parent_compositions=len(by_composition),
        species_aware_parent_equivalence_components=out.species_aware_parent_equivalence_group.nunique(),
        equivalent_parent_pairs=len(pair_rows),equivalent_components_spanning_official_splits=int((multiple>1).sum()),
        independence_caveat='These are not certified structural-family transport labels. Official ID splitting alone is insufficient.',
        relation_to_867_876='Equivalence may reduce independent structures; it cannot explain nine additional distributed IDs.')
    (R/'checkpoint18_structure_equivalence_summary.json').write_text(json.dumps(result,indent=2)+'\n');verify();print(json.dumps(result,indent=2))


if __name__=='__main__':main()
