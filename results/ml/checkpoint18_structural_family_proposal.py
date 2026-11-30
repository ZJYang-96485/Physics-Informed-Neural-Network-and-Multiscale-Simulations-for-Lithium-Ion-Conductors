"""Unlabeled, conservative structural-family grouping proposal. No ML fitting.

Grouping can use parent prototypes even though their geometry is excluded from
the strict DFT feature matrix: group IDs are validation controls, not predictors.
Keep equal host chemistries across Li stoichiometry/polymorphs together, and
connect species-role-preserving geometric prototypes across substitutions.
This is a REVIEWABLE grouping proposal, not a count of valid transport labels.
"""
import argparse,hashlib,itertools,json,sys,time
from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd
from pymatgen.core import Structure,Composition
from pymatgen.analysis.structure_matcher import StructureMatcher

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from src.transport.checkpoint18_descriptors import ANION_PROXY


def host_composition_key(structure,mobile='Li'):
    host={e:v for e,v in structure.composition.get_el_amt_dict().items() if e!=mobile}
    return Composition(host).reduced_formula if host else 'NO_HOST'


def role_structure(structure,mobile='Li'):
    # Dummy labels encode ONLY roles. Their atomic numbers/masses are never
    # descriptors, rates, energies, or claims about oxidation states.
    roles=['H' if site.specie.symbol==mobile else 'He' if site.specie.symbol in ANION_PROXY else 'Be' for site in structure]
    return Structure(structure.lattice,roles,structure.frac_coords).get_primitive_structure(tolerance=.01)


class Union:
    def __init__(self,ids):self.parent={x:x for x in ids}
    def find(self,x):
        if self.parent[x]!=x:self.parent[x]=self.find(self.parent[x])
        return self.parent[x]
    def join(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.parent[max(a,b)]=min(a,b)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--resume',action='store_true');args=ap.parse_args();verify()
    parents={mid:Structure.from_dict(s) for mid,s in json.loads((R/'checkpoint18_parent_structures.json').read_text()).items()}
    union=Union(parents);chemical=defaultdict(list);roles={};buckets=defaultdict(list)
    for mid,structure in sorted(parents.items()):
        chemical[host_composition_key(structure)].append(mid)
        roles[mid]=role_structure(structure);buckets[roles[mid].composition.reduced_formula].append(mid)
    for members in chemical.values():
        for mid in members[1:]:union.join(members[0],mid)
    pairs=[(a,b) for ids in buckets.values() for a,b in itertools.combinations(ids,2)]
    if len(pairs)>30000:raise RuntimeError('Review grouping scope before exceeding lightweight pair bound')
    path=R/'checkpoint18_role_prototype_pair_checks.csv'
    rows=pd.read_csv(path).to_dict('records') if args.resume and path.exists() else []
    done={(r['material_id_a'],r['material_id_b']) for r in rows}
    matcher=StructureMatcher(ltol=.15,stol=.15,angle_tol=3,primitive_cell=False,attempt_supercell=True,scale=True)
    started=time.monotonic();print('Parents',len(parents),'host-chemistry keys',len(chemical),'role buckets',len(buckets),'candidate pairs',len(pairs),flush=True)
    for number,(a,b) in enumerate(pairs):
        if (a,b) in done:continue
        sa,sb=roles[a],roles[b];ratio=max(len(sa),len(sb))/min(len(sa),len(sb))
        error='';rms=None
        if abs(ratio-round(ratio))<1e-8:
            try:rms=matcher.get_rms_dist(sa,sb)
            except (ValueError,RuntimeError) as e:error=type(e).__name__+': '+str(e)
        accepted=rms is not None and rms[1]<=.15
        rows.append(dict(material_id_a=a,material_id_b=b,role_formula=sa.composition.reduced_formula,
            role_primitive_atoms_a=len(sa),role_primitive_atoms_b=len(sb),
            geometrical_role_prototype_match=accepted,normalized_RMS=rms[0] if rms else np.nan,
            normalized_maximum_deviation=rms[1] if rms else np.nan,
            cell_length_tolerance=.15,site_maximum_tolerance_normalized=.15,angle_tolerance_deg=3,
            uniform_volume_scaling=True,comparison_error=error,
            interpretation='validation grouping proposal only; role-equivalence is NOT exact chemical/experimental phase identity'))
        if number%100==0:
            pd.DataFrame(rows).to_csv(path,index=False)
            print('Role pairs',number+1,'/',len(pairs),'wall',round(time.monotonic()-started,1),flush=True)
    checks=pd.DataFrame(rows);checks.to_csv(path,index=False)
    for row in checks[checks.geometrical_role_prototype_match].itertuples(index=False):union.join(row.material_id_a,row.material_id_b)
    families=defaultdict(list)
    for mid in parents:families[union.find(mid)].append(mid)
    split=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv').groupby('material_id').official_split.agg(lambda s:';'.join(sorted(set(s)))).to_dict()
    output=[]
    for members in sorted(families.values(),key=lambda m:min(m)):
        members=sorted(members);key='CP18F_'+hashlib.sha256('|'.join(members).encode()).hexdigest()[:12]
        official=set(part for mid in members for part in split[mid].split(';'))
        for mid in members:
            output.append(dict(material_id=mid,parent_formula=parents[mid].composition.reduced_formula,
                host_composition_key=host_composition_key(parents[mid]),role_prototype_formula=roles[mid].composition.reduced_formula,
                structural_family_proposal=key,family_parent_count=len(members),
                family_host_chemistry_keys=len({host_composition_key(parents[m]) for m in members}),
                official_splits_spanned=';'.join(sorted(official)),family_crosses_official_splits=len(official)>1,
                grouping_rule='transitive union of equal reduced host chemistry and mobile/anion/framework-role geometric prototypes',
                source_geometry='MP-derived parent used for grouping only; not inserted into predictive features',
                family_label_status='provisional conservative validation group; manual review needed for future labeled cohort',
                valid_mobility_label=False,eligible_training_family=False))
    table=pd.DataFrame(output);table.to_csv(R/'checkpoint18_structural_family_proposal.csv',index=False)
    largest=table.groupby('structural_family_proposal').size().sort_values(ascending=False)
    summary=dict(source_parents=len(table),host_composition_keys=len(chemical),candidate_role_pairs=len(pairs),
        matched_role_pairs=int(checks.geometrical_role_prototype_match.sum()),
        grouping_errors=int(checks.comparison_error.fillna('').ne('').sum()),
        proposed_conservative_families=len(families),largest_family_parents=int(largest.iloc[0]),
        families_spanning_official_splits=int(table.groupby('structural_family_proposal').family_crosses_official_splits.first().sum()),
        valid_mobility_families=0,actual_training_folds_created=False,
        role_schema='Li->mobile; declared anion-proxy elements->anion; other species->framework; no oxidation states inferred',
        threshold_note='prespecified geometric grouping thresholds, never selected against a target',
        limitations='Role matching is not phase proof. Conservative transitive closure may over-group; manual review, defects, substitutions and family definitions remain required before modeling.',
        wall_seconds=time.monotonic()-started)
    (R/'checkpoint18_structural_family_proposal_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
