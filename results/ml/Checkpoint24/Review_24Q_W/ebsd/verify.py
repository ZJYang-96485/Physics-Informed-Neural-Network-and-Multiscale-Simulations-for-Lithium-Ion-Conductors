"""Offline integrity and conservation checks. Optional numerical comparison to a new replay."""
from sources import HERE, Z, require
from campaign import guard,SETTINGS,SIDES,TEXTURES,contrasts
from texture import reconstruct
from bridge import F,C,X,va
from itertools import product
import csv,io,gzip,json,argparse
from pathlib import Path
import numpy as np

def coerce(x):
    try: return float(x)
    except ValueError: return x
def rows(name,root=HERE):
    raw=(root/name).read_bytes()
    if name.endswith('.gz'): raw=gzip.decompress(raw)
    return [{k:coerce(v) for k,v in r.items()} for r in csv.DictReader(io.StringIO(raw.decode()))]
def compare(ref,data):
    require(len(ref)==len(data),'length')
    for a,b in zip(ref,data):
        require(a.keys()==b.keys(),'keys')
    for k in ref[0]:
        x=[r[k] for r in ref]
        y=[r[k] for r in data]
        if x==y: continue
        for a,b in zip(x,y):
            if a==b: continue
            require(isinstance(a,(int,float)) and isinstance(b,(int,float)) and
                    np.isclose(a,b,atol=1e-7,rtol=1e-8),k)
def audit(arm,ev):
    require(max(arm[k] for k in ['inventory_abs','rate_abs_A_m2','kinetic_abs_V','linear_abs','face_abs'])<1e-10,'audit')
    require(arm['source_abs_uA']<1e-8 and 0<arm['min_X']<arm['max_X']<1,'bounds')
    require(abs(arm['area_um2']-arm['L_um']*arm['depth_um'])<1e-12 and
            abs(arm['volume_um3']-arm['area_um2']*arm['L_um'])<1e-12,'geometry')
    require([e['event'] for e in ev]==[90.,180.,240.,'zero',242.,250.,360.],'event order')
    charge=[.09 if arm['history']=='A' else .0225,.1125]+[.1425]*5
    for e,q in zip(ev,charge):
        require(abs(e['mean_occupancy']-X+q/(va*F*C))<1e-10,'inventory')
        current=e['I_mA']*1e-3*arm['volume_um3']*1e-18/va*1e15
        require(abs(e['patch_net_fA']-current)<1e-10 and
            abs(e['patch_neg_fA']+e['patch_pos_fA']-current)<1e-10,'patch charge')
    require(ev[2]['mean_occupancy']==ev[3]['mean_occupancy'],'interruption')
    require(abs(ev[2]['deltaV_uV']-arm['load_uV'])<1e-10,'endpoint')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--against',type=Path)
    args=parser.parse_args()
    guard()
    compare(rows('grains.csv'),reconstruct()[1])
    steady=rows('steady.csv')
    require(len(steady)==5 and max(r[k] for r in steady for k in ('max_X','max_Jx','max_Jy','max_Jz'))<1e-9,'steady')
    ref=rows('pulses.csv')
    ext=rows('arms.csv.gz')
    require(len(ref)==33 and len(ext)==256,'case count')
    cases={(r['window'],r['history'],r['port'],r['texture'],r['setting']) for r in ext}
    expected={(w,h,p,t,s) for w,h,p,t,s in product(Z,'AB',SIDES,TEXTURES+['native'],SETTINGS)
        if (t!='native' or s=='base') and (s not in ('rake+','rake-','split') or t=='ordered')}
    require(cases==expected,'complete design')
    for r in ref:
        require(r['archive_uV']<1e-5 and r['independent_uV']<1e-5 and
                r['field_X']<1e-10 and r['field_J']<1e-8,'reference')
    for arms,name,keys in [(ref,'pulse_events.csv.gz',['case','mode']),
                           (ext,'events.csv.gz',['window','history','port','texture','setting'])]:
        evs=rows(name)
        require(len(evs)==len(arms)*7,'events')
        for i,arm in enumerate(arms):
            ev=evs[i*7:i*7+7]
            require(all(r[k]==arm[k] for r in ev for k in keys),'matched events')
            audit(arm,ev)
    compare(rows('effects.csv'),contrasts(ext))
    controls=json.loads((HERE/'controls.json').read_bytes())
    require(max(controls[k][v] for k in controls for v in ['dX','duV','dJ','dG'])<1e-7,'null controls')
    if args.against:
        for name in ['steady.csv','grains.csv','pulses.csv','pulse_events.csv.gz','arms.csv.gz',
                     'events.csv.gz','effects.csv','mesh.csv.gz']:
            a,b=rows(name),rows(name,args.against)
            if name=='steady.csv' and 'max_X' not in b[0]:
                a=[{k:r[k] for k in b[0]} for r in a]
                print('External 24F arrays omitted from fresh replay. Compared steady summary only.')
            compare(a,b)
        for name in ['section.npz','views.npz']:
            with np.load(HERE/name) as a,np.load(args.against/name) as b:
                require(set(a.files)==set(b.files),'snapshot keys')
                for k in a.files: np.testing.assert_allclose(a[k],b[k],atol=1e-7,rtol=1e-8)
        other=json.loads((args.against/'controls.json').read_bytes())
        for k in controls: compare([controls[k]],[other[k]])
    print('PASS: 9 crystal means, 5 steady, 33 pulse reference and 256 Site 5 cases, 2023 events.')
if __name__=='__main__': main()

