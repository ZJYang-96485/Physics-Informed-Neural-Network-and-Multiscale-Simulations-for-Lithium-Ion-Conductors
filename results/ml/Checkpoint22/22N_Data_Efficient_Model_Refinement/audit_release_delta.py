"""Recover release-local IDs without using numeric-ID joins."""
from collections import defaultdict,Counter
import pandas as pd
from common import *
def run():
    old=js(OUT/'data/external/literature_dataset.json');new=js(OUT/'data/external/zenodo_with_metadata.json')
    def key(r):return json.dumps([r['structure_ini'],r['structure_fin']],sort_keys=True)
    lookup=defaultdict(list)
    for r in old:lookup[key(r)].append(r)
    counts=Counter();rows=[]
    for r in new:
        matches=lookup.get(key(r),[])
        if matches:
            b=min(matches,key=lambda b:abs(b['target']-r['target']));counts['endpoints_exact']+=1;counts['same_target']+=float(b['target'])==float(r['target']);counts['geometry_matched_ID_reassigned']+=str(b['jid'])!=str(r['jid'])
            changes=[k for k in b if k not in ['jid','structure_ini','structure_fin'] and b[k]!=r[k]]
            for k in changes:counts[k+'_changed']+=1
            rows.append(dict(Zenodo_jid=r['jid'],GitHub_local_jid=b['jid'],system=r['sys_name'],endpoint_dictionary_exact=True,same_target_value=float(b['target'])==float(r['target']),changed_fields=json.dumps(changes),strict_directional_equivalence=False))
        else:rows.append(dict(Zenodo_jid=r['jid'],GitHub_local_jid=None,system=r['sys_name'],endpoint_dictionary_exact=False,same_target_value=None,changed_fields=None,strict_directional_equivalence=False))
    dump('Zenodo_release_delta.json',dict(counts));pd.DataFrame(rows).to_csv(OUT/'zenodo_to_local_record_crosswalk.csv',index=False)
if __name__=='__main__':run()
