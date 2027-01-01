"""Read-only paired numerical replay from packaged evidence. No external archive required."""
from sources import HERE,require,section_bytes
from campaign import guard,bridge,event_errors,controls,run,SETTINGS,table_entry
from texture import reconstruct
from verify import rows,compare
import numpy as np
import json,io,argparse
from pathlib import Path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path)
    args=parser.parse_args()
    guard()
    p,_=reconstruct()
    z=dict(p['original'],rotations=p['original']['ordered'])
    if args.archive:
        with np.load(io.BytesIO(section_bytes(args.archive)),allow_pickle=False) as raw:
            ss=bridge.replay(raw)
        print('Steady fields against 24F',max(x['max_archived_field_difference'] for x in ss))
    else:
        ss=[]
        for r in rows('steady.csv'):
            a,_=bridge.steady(z,level=int(r['level']),mode=r['mode'],beta=r['beta'])
            ss.append(a)
        print('Recomputed steady summaries. External 24F field arrays omitted.')
    for a,b in zip(ss,rows('steady.csv')):
        require(max(abs(a[k]-b[k]) for k in ['G','Jy_rms','Jz_rms'])<1e-9,'steady')
    for mode in ['full','diag','nearest']:
        reference,field=bridge.pulse(z,mode=mode)
        _,e,y,_=run(z,mode=mode)
        event_errors(reference['events'],[a for a in e if a['event']!='zero'])
        np.testing.assert_allclose(y['240'][...,1:],field['flux'],atol=1e-8,rtol=0)
        np.testing.assert_allclose(y['240'][...,0],field['X'],atol=1e-10,rtol=0)
        saved=next(r for r in rows('pulses.csv') if r['case']=='A' and r['mode']==mode)
        require(abs(e[2]['deltaV_uV']-saved['load_uV'])<1e-5,'reference')
        print('A original',mode,round(saved['load_uV'],6),'uV')
    controls(z)
    all_arms=rows('arms.csv.gz')
    v={}
    for a in all_arms:
        if a['window']!='balanced' or a['history']!='A' or a['texture']=='native': continue
        side,t,s=a['port'],a['texture'],a['setting']
        if s not in ('base','fine','half_step'):continue
        stats,e,f,_=run(p['balanced'],texture=t,port=side,**SETTINGS[s])
        info=table_entry(stats,e)
        compare([{k:a[k] for k in info}],[info])
        if s=='base':
            with np.load(HERE/'views.npz') as maps:
                np.testing.assert_allclose(f['240'][:,:,0,:],maps['_'.join(['balanced',side,t])],atol=1e-8,rtol=0)
        v[side,t,s]=info['load_uV']
    require(len(v)==12,'paired cases')
    for setting in ['base','half_step','fine']:
        diffs=[v[k,'ordered',setting]-v[k,'permuted',setting] for k in ('right','left')]
        print('A balanced',setting,'+x, -x, magnitude reduction (uV)',*np.round([*diffs,abs(diffs[0])-abs(diffs[1])],6))
    print('PASS 5 steady, 3 original comparisons, 2 physical controls, 12 matched pulse cases.')
if __name__=='__main__': main()

