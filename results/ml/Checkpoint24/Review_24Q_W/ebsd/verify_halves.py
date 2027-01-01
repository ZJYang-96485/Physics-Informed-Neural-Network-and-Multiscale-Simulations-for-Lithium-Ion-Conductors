"""Check same-normal experiments and optionally compare a full fresh replay."""
from sources import HERE,require,fhash
from halves import reduce,MODELS,WINDOWS,MASK,GRID
from verify import rows,compare,audit,guard,reconstruct
from pathlib import Path
from itertools import product
import argparse,json
import numpy as np

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--against',type=Path)
    args=ap.parse_args()
    guard()
    plan=json.loads((HERE/'halves.json').read_bytes())
    for name,digest in plan['hashes'].items():require(fhash(HERE/name)==digest,name)
    p,_=reconstruct()
    arms=rows('half_arms.csv.gz')
    events=rows('half_events.csv.gz')
    effects=rows('half_effects.csv')
    require(len(arms)==132 and len(events)==924,'case count')
    keys=['window','history','model','mask','setting']
    ids={tuple(r[k] for k in keys) for r in arms}
    expected={a for a in product(WINDOWS,'AB',MODELS,MASK,GRID) if a[0]!='original' or a[2]!='permuted'}
    require(ids==expected,'factor coverage')
    for i,r in enumerate(arms):
        ev=events[i*7:i*7+7]
        require(all(q[k]==r[k] for q in ev for k in keys),'event keys')
        # audit() expects the full x-face area so pass the corresponding doubled area.
        audit(dict(r,area_um2=2*r['area_um2'],depth_um=.1),ev)
        side=p[r['window']]['grain'][-1]
        wet=np.arange(len(side))<len(side)//2
        if r['mask']=='upper':wet=~wet
        require(np.mean(side[wet]==r['first_id'])==r['first_share'] and
                r['first_share']+r['second_share']==1,'overlap')
    compare(effects,reduce(arms))
    with np.load(HERE/'half_views.npz') as maps:
        for w,m in product(WINDOWS,MASK):
            j=maps[w+'_'+m+'_j']
            wet=np.arange(len(j))<len(j)//2
            if m=='upper':wet=~wet
            require(np.all(j[~wet]==0) and np.all(np.isfinite(j[wet])) and j[wet].sum()>0,'wet mask')
        if args.against:
            with np.load(args.against/'half_views.npz') as other:
                for k in maps.files:np.testing.assert_allclose(maps[k],other[k],atol=1e-8,rtol=0)
    if args.against:
        for file in ['half_arms.csv.gz','half_events.csv.gz','half_effects.csv']:
            compare(rows(file),rows(file,args.against))
    print('PASS: 132 same-face arms, 924 events, matched areas and wet-grain fractions.')
if __name__=='__main__':main()

