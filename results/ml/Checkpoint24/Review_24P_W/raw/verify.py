"""Offline compact verification with Python standard library only."""
from pathlib import Path
import csv,gzip,math,hashlib,json

D=Path(__file__).resolve().parent/'tables'
K=D.parent.parent/'kuhn'
PICKS=(10,25,26,27,36)
MODELS=('B','RC','sphereA','sphereV','coupled','m37','robin')
MD5='5dfc30192e168ac0fd15b4deb129f5ba'
PREFIXES={8126464:'551103fafd366b4f68d6e4f4a5d349921d44cb9184c7a9abe8fd0a8f0e14bc06',
          166199296:'afe58b89398f5efe1076cf8ed1af302eba7389e738d3f4e4786f087e1e710d5f'}
N=1375794

def check(b,why):
    if not b:raise ValueError(why)

def eq(a,b,eps=1e-10):
    check(abs(float(a)-float(b))<=eps,(a,b,eps))

def rows(p):
    fd=gzip.open if p.suffix=='.gz' else open
    with fd(p,'rt',encoding='utf8',newline='') as f:return list(csv.DictReader(f))

def load(p):
    return json.loads(p.read_bytes())

def l1(v,d):
    check(min(d)>=0 and sum(d)>0 and len(v)==len(d)+1,'integration grid')
    num=0.
    for x,y,w in zip(v,v[1:],d):
        if x*y<0:
            u=abs(x)/(abs(x)+abs(y))
            a=abs(x)*u+abs(y)*(1-u)
        else:a=abs(x)+abs(y)
        num+=a*w
    return num/(2*sum(d))

def excerpts():
    raw=rows(D/'instrument.csv.gz')
    by_id={int(x['']):x for x in raw}
    starts={int(x['group']):int(x['first_index']) for x in rows(K/'groups.csv.gz')}
    check(len(by_id)==len(raw)==load(D/'source.json')['selected_rows'],'raw identities')
    seen=set()
    counts=[]
    for file in ('excerpts','rest_fill'):
        n=0
        for r in rows(K/(file+'.csv.gz')):
            g,j=int(r['indices']),int(r['row_in_group'])
            pick=(file=='excerpts' or j<30 or j%100==0 or any(abs(j-k)<=8 for k in (100,500,1500,3000,6000)))
            if not pick:continue
            idx=starts[g]+j
            check(idx==int(r.get('row_index',idx)),'global id')
            v=by_id[idx]
            cmd='Charge' if g%2==0 else 'Pause'
            check(v['Command']==r.get('Command',cmd)==cmd,'command')
            sign=-1 if cmd=='Charge' else 1
            eq(float(v['Time_h'])*3600,r['native_s'],1e-7)
            eq(float(v['I_A'])*sign,r['instrument_A'],1e-12)
            eq(v['U_V'],r['potential_V'],1e-12)
            eq(v['T1_C'],r['T_degC'])
            if file=='excerpts':
                eq(float(v['U_V'])*1e3,r['U_mV'],1e-8)
                eq(float(v['I_A'])*1e3,r['extraction_mA'])
            seen.add(idx)
            n+=1
        counts.append(n)
    check(seen==set(by_id),'excerpt union differs')
    print('Raw rows',len(raw),'paired observations',counts)
    return by_id,starts

def selected(by_id,starts,report):
    predictions={(int(v['pulse']),int(v['row_in_group'])):v for v in rows(K/'fixed_loaded.csv.gz')}
    secant={int(x['pulse']):float(x['delta_mV_mAh']) for x in rows(K/'secants.csv.gz')}
    scores={(int(x['pulse']),x['mode'],x['model']):x for x in rows(D/'reweight.csv')}
    for p in PICKS:
        g=2*p+2
        seq=[by_id[k] for k in range(starts[g]-1,starts[g+1]+1)]
        t,i,v,q,e=([float(r[k]) for r in seq] for k in ('Time_h','I_A','U_V','Ah_Ah','Wh_Wh'))
        dq=[];de=[];legacy=[]
        for k in range(1,len(t)):
            h=t[k]-t[k-1]
            check(h>0,'local clock')
            dq.append(500*h*(i[k]+i[k-1]))
            # Simpson is exact on the product of two linear segments.
            de.append(h*(i[k-1]*v[k-1]+(i[k-1]+i[k])*(v[k-1]+v[k])+i[k]*v[k])/6)
            legacy.append((legacy[-1] if legacy else 0.)+dq[-1])
        for label,a,b in [('transition',0,len(t)-1),('sustained',2,len(t)-2)]:
            r=report[p,label]
            eq(q[a]*1000,r['from_mAh'])
            eq(q[b]*1000,r['to_mAh'])
            eq(e[a],r['from_Wh'])
            eq(e[b],r['to_Wh'])
            eq(sum(dq[a:b]),r['integral_mAh'],2e-9)
            eq(sum(de[a:b]),r['linear_Wh'],1e-11)
        w=[q[k+1]-q[k] for k in range(2,len(t)-2)]
        for mode in ('fixed','secant'):
            ds=0. if mode=='fixed' else secant[p]
            for m in MODELS:
                r=scores[p,mode,m]
                err=[float(predictions[p,k-1][m])+ds*legacy[k-1]-v[k]*1e3 for k in range(2,len(t)-1)]
                eq(l1(err,dq[2:-1]),r['Q_mV'],1e-7)
                if min(w)>=0 and sum(w)>0:eq(l1(err,w),r['reweighted_mV'],1e-7)
                else:check(r['reweighted_mV']=='','unsupported weight applied')

def all_pulses():
    audit=load(K/'audit.json')['stats']
    totals=load(D/'stats.json')
    report={(int(r['pulse']),r['window']):r for r in rows(D/'counter.csv')}
    for label in ('transition','sustained'):
        data=[report[p,label] for p in range(1,37)]
        for r in data:
            eq(float(r['counter_mAh'])-float(r['integral_mAh']),r['resid_mAh'])
            eq(float(r['counter_Wh'])-float(r['linear_Wh']),r['resid_Wh'])
            eq(float(r['to_mAh'])-float(r['from_mAh']),r['counter_mAh'])
            eq(float(r['to_Wh'])-float(r['from_Wh']),r['counter_Wh'])
        for k in ('integral_mAh','counter_mAh','linear_Wh','counter_Wh'):
            eq(sum(float(r[k]) for r in data),totals[label][k])
    for v in rows(D/'switch.csv'):
        p=int(v['pulse'])
        for key in ('counter_mAh','integral_mAh','counter_Wh','linear_Wh'):
            pred=float(report[p,'sustained'][key])+sum(float(v[side+'_'+key]) for side in ('pre','on','off'))
            eq(report[p,'transition'][key],pred)
    eq(totals['transition']['integral_mAh'],audit['net_mAh'])
    eq(totals['transition']['linear_Wh'],audit['energy_Wh'])
    scores={(int(x['pulse']),x['mode'],x['model']):x for x in rows(D/'reweight.csv')}
    check(len(scores)==36*2*len(MODELS),'Q coverage')
    for r in rows(K/'case.csv.gz'):
        key=int(r['pulse']),r['mode'],r['model']
        if key in scores:eq(scores[key]['Q_mV'],r['Q'],1e-8)
    blocks={'fit':(1,18),'diagnostic':(19,24),'evaluation':(25,36),'higher':(25,26),'lower':(27,36)}
    for r in rows(D/'blocks.csv'):
        a,b=blocks[r['block']]
        vals=[scores[p,r['mode'],r['model']] for p in range(a,b+1)]
        ok=[v for v in vals if v['reweighted_mV']]
        check(len(ok)==int(r['supported']),'block support')
        if not ok:continue
        for k in ('Q_mV','reweighted_mV','effect_mV'):
            eq(sum(float(x[k]) for x in ok)/len(ok),r[k])
    return report

def verify():
    for name,h in load(D/'digests.json').items():
        check(hashlib.sha256((D/name).read_bytes()).hexdigest()==h,'payload '+name)
    info=load(D/'source.json')
    check(info['declared_md5']==MD5 and not info['full_md5_verified'],'receipt')
    check({r['size']:r['sha256'] for r in info['prefixes'] if r['offset']==0}==PREFIXES,'prefix receipt')
    check(sum(r['size'] for r in info['transfers'])==info['transfer_bytes']<=24500000,'transfer sum')
    check(all(0<=r['offset']<=r['offset']+r['size']<=272569809 and len(r['sha256'])==64
              for r in info['transfers']),'range records')
    stats=info['structured']
    check(48458<=stats['compared']<N and not any(stats['outside_tolerance']) and
          not stats['command_disagreement'],'sparse scope')
    report=all_pulses()
    selected(*excerpts(),report)
    print('PASS 36-pulse counter arithmetic and Q reference. Five complete load windows checked from raw excerpts.')

if __name__=='__main__':verify()
