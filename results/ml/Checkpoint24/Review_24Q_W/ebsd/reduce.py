"""Numerical movement, area matching and observed depth envelopes by window."""
from sources import Z,HERE,require,save
from verify import rows
from campaign import csvbytes
from itertools import product
from pathlib import Path
import argparse
import numpy as np

def summary():
    a=rows('arms.csv.gz')
    p=rows('pulses.csv')
    e=rows('events.csv.gz')
    links={(r['window'],r['history'],r['texture'],r['port'],r['setting']):r for r in a}
    effects=rows('effects.csv')
    m=rows('mesh.csv.gz')
    report={}
    report['max_replay']={k:max(r[k] for r in p) for k in
         'archive_uV archive_occupancy archive_flux independent_uV independent_occupancy independent_flux field_X field_J'.split()}
    report['max_arms']={k:max(r[k] for r in p+a) for k in
         'inventory_abs rate_abs_A_m2 kinetic_abs_V linear_abs face_abs source_abs_uA max_updates'.split()}
    report['min_X']=min(r['min_X'] for r in p+a)
    report['max_X']=max(r['max_X'] for r in p+a)
    report['max_rest_abs_fA']=max(abs(r['patch_net_fA']) for r in e if r['I_mA']==0)
    report['max_native_move_uV']=max(abs(x['load_uV']-links[w,h,'ordered',face,s]['load_uV'])
        for (w,h,t,face,s),x in links.items() if t=='native')
    records=[]
    for w,h in product(Z,'AB'):
        these={r['setting']:r for r in effects if (r['window'],r['history'])==(w,h)}
        fine=these['fine']
        q=dict(window=w,history=h)
        check=lambda k:len({np.sign(these[s][k]) for s in ('base','fine','half_step')})==1
        for face in ['right','left']:
            v=fine[face+'_uV']
            gap=abs(v)-fine[face+'_allowance_uV']
            q[face+'_qualified_sign']=int(np.sign(v)) if gap>0 and check(face+'_uV') else 0
        q['shrinkage_sign']=(1 if fine['lower_uV']>0 else -1 if fine['upper_uV']<0 else 0) if check('shrinkage_uV') else 0
        values=[these[s]['shrinkage_uV'] for s in ['d05','base','d20','d40']]
        q.update(shrinkage_low_depth_uV=min(values),shrinkage_high_depth_uV=max(values))
        records.append(q)
        for face in ['right','left']:
            take=lambda s:links[w,h,'ordered',face,s]
            for setting in ['split','rake+','rake-']:
                for k in ['area_um2','volume_um3']:
                    require(take(setting)[k]==take('d40')[k],'depth geometry')
            for k in ['fraction_first','gb_um2','gb_z_um2']:
                require(take('rake+')[k]==take('rake-')[k],'opposite tilts')
            require(take('split')['fraction_first']==take('d40')['fraction_first'],'split fraction')
    report['signs']=records
    report['delta_topology_uV']={}
    for lhs,rhs in [('split','d40'),('rake+','rake-'),('rake+','d40'),('rake-','d40')]:
        movements=[v['load_uV']-links[w,h,t,face,rhs]['load_uV']
                   for (w,h,t,face,s),v in links.items() if s==lhs]
        report['delta_topology_uV'][lhs+' minus '+rhs]=[min(movements),max(movements)]
    for step in ['fine','half_step']:
        for time in [240,242]:
            sub=[r for r in m if r['setting']==step and r['event']==time]
            require(len(sub)==32,'mesh count')
            report[f'{step}_{time}']={k:max(r[k] for r in sub) for k in
                'X_error J_rel J_error Jx_error Jy_error Jz_error Jx_rel Jy_rel Jz_rel'.split()}
    return report
if __name__=='__main__':
    import json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path)
    args=p.parse_args()
    r=summary()
    if args.out:save(args.out,r)
    else:print(json.dumps(r,indent=1))

