"""Matched numerical error propagation. No empirical sampling or fits."""
import csv,io,gzip,sys,itertools,json
from pathlib import Path
import numpy as np
from location import ROOT,PRO,s,key,describe,qualify,load,times,T,SV,V0
from itertools import product
from functools import lru_cache
fine=tuple((n,d,g)for n,g in [(48,1),(48,2),(64,1)]for d in [0,1])
def format_table(rows):
    txt=io.StringIO()
    w=csv.DictWriter(txt,list(rows[0]),lineterminator='\n')
    w.writeheader()
    for z in rows:w.writerow({k:format(v,'.12g') if isinstance(v,(float,np.floating))else v for k,v in z.items()})
    return txt.getvalue().encode()
def v(z,name):
    data=[r['mV']for r in z['events']]
    if name=='load':return 1e3*(data[2]-4000)
    if name=='zero':return 1e3*(data[3]-4000)
    if name=='lag':return z['events'][2]['lag']
    return (data[{'r2':4,'r10':5,'r120':8}[name]]-4000)*1.e3
def arm(z):
    p,m,o,h,n,d,ss,tag=describe(z['id'])
    a=z['audit'];e=z['events'];y=e[2];zero=e[3]
    return dict(id=z['id'],parent=p,mask=m,texture=o,history=h,n=n,placement=d,dt_s=.5/ss,config=tag,
        source=z['source'],wet_um2=z['area'],slot_um2=z['slot'],load_mV=y['mV'],rise_uV=v(z,'load'),
        mean_X=s.U0-y['qfrac'],surface_lag_mol_m3=y['lag'],surface_mean_mol_m3=(s.U0-y['qfrac'])*s.C-y['lag'],
        net_pA=y['particle_A']*1.e12,outer_pA=y['outer_A']*1.e12,slot_pA=y['slot_A']*1.e12,slot_fraction=y['slot_A']/y['particle_A'],
        I_positive_pA=y['positive_A']*1e12,I_negative_pA=y['negative_A']*1e12,
        zero_net_pA=zero['particle_A']*1e12,zero_out_pA=zero['positive_A']*1e12,zero_in_pA=zero['negative_A']*1e12,
        zero_outer_pA=zero['outer_A']*1e12,zero_slot_pA=zero['slot_A']*1e12,
        jump_uV=v(z,'load')-v(z,'zero'),decay2_uV=v(z,'r2')-v(z,'r120'),decay10_uV=v(z,'r10')-v(z,'r120'),
        **{k:a[k]for k in 'steps rejected local sheet jump kinetic law balance rate inventory integral low high fixed_current_A'.split()})
def sign(x,b):
    if x[0]*x[1]>0 and min(map(abs,x))>b:return 1 if x[0]>0 else -1
    return 0
def algebra(cases):
    # Check actual pilot, independent, tight and repeated errors before using the floors.
    from location import compare
    ctl=json.loads((ROOT/'controls.json').read_bytes())
    rows={k:q for k,q in ctl.items() if 'mV' in q}
    for k,q in cases.items():
        if k.endswith('_tight'):
            rows[k]=compare(q,cases[k[:-5]+'base'],True)
    if (ROOT/'reproduction.json').is_file():
        rows.update({'repeated_'+k:q for k,q in json.loads((ROOT/'reproduction.json').read_bytes())['recomputed'].items()})
    mv=max(v['mV']*1e3 for v in rows.values());lag=max(v['lag'] for v in rows.values())
    return rows,max(.001,mv),max(.0001,lag)
def tables(cases):
    _,floor_uV,floor_c=algebra(cases)
    records={k:qualify(z)for k,z in cases.items()}
    assert all(k==r['id']for k,r in records.items())
    parents=sorted(set(describe(k)[0]for k in records))
    out={'arms':[arm(z) for k,z in sorted(records.items())],'coarse':[],'margins':[],'endpoints':[],'locations':[]}
    def paired(p,m,h,g,tag='base'):
        return tuple(key(p,m,f,h,*g,tag)for f in 'FR')
    for p,h,tag in product(parents,'AB',sorted(set(describe(k)[-1]for k in records))):
        coarse={}
        for m in 'BOSPNHLY':
            kk=paired(p,m,h,(32,0,1),tag)
            if not all(i in records for i in kk):continue
            coarse[m]=np.array([v(records[i],'load')for i in kk])
        if 'B'not in coarse:continue
        a=coarse['B'];da=a[0]-a[1]
        for m,b in coarse.items():
            db=b[0]-b[1]
            out['coarse'].append(dict(parent=p,history=h,config=tag,mask=m,delta_B_uV=da,delta_uV=db,
                S_uV=abs(da)-abs(db),interaction_uV=db-da,F_change_uV=b[0]-a[0],R_change_uV=b[1]-a[1]))
    @lru_cache(None)
    def one(p,m,h,f,end):
        # Sensitivity uses independent maxima, per arm. Recovery is a signed
        # difference at fixed times, with the sum of the two endpoint allowances.
        if end in ['decay2','decay10','jump']:
            a,b={'decay2':('r2','r120'),'decay10':('r10','r120'),'jump':('load','zero')}[end]
            x,dx=one(p,m,h,f,a);y,dy=one(p,m,h,f,b)
            return x-y,dx+dy
        def get(n,d,ss):return v(records[key(p,m,f,h,n,d,ss)],end)
        mesh=max(abs(get(64,d,1)-get(48,d,1))for d in (0,1))
        step=max(abs(get(48,d,1)-get(48,d,2))for d in (0,1))
        shift=max(abs(get(n,0,ss)-get(n,1,ss))for n,ss in [(48,1),(48,2),(64,1)])
        return np.array([get(64,0,1),get(64,1,1)]),np.array([mesh,step,shift,floor_c if end=='lag' else floor_uV])
    def contrast(p,m,h,end):
        x,dx=one(p,m,h,'F',end);y,dy=one(p,m,h,'R',end)
        return x-y,dx+dy
    for p,h in product(parents,'AB'):
        complete=[m for m in 'BOSPNHLY' if all(k in records for g in fine for k in paired(p,m,h,g))]
        if 'B'not in complete:continue
        for end in ['load','lag','zero','jump','decay2','decay10']:
            a,da=contrast(p,'B',h,end)
            for m in complete:
                b,db=contrast(p,m,h,end)
                out['endpoints'].append(dict(parent=p,history=h,mask=m,outcome=end,units='mol/m3' if end=='lag'else 'uV',
                    p0=b[0],p1=b[1],mesh=db[0],clock=db[1],placement=db[2],algebra=db[3],
                    endpoint=db.sum(),resolved_sign=sign(b,db.sum())))
                if end!='load' or m=='B':continue
                eps=da.sum()+db.sum();gap=np.abs(a)-np.abs(b)
                lo=min(abs(a))-max(abs(b))-eps
                hi=max(abs(a))-min(abs(b))+eps
                out['margins'].append(dict(parent=p,history=h,mask=m,B0=a[0],B1=a[1],delta0=b[0],delta1=b[1],
                    B_allow=da.sum(),allow=db.sum(),B_sign=sign(a,da.sum()),sign=sign(b,db.sum()),
                    S0=gap[0],S1=gap[1],interaction0=b[0]-a[0],interaction1=b[1]-a[1],
                    interaction_sign=sign(b-a,eps),lower=lo,upper=hi,decision='shrinks' if lo>0 else 'grows' if hi<0 else 'unresolved',
                    shrink_pct0=100*gap[0]/abs(a[0]),shrink_pct1=100*gap[1]/abs(a[1])))
        for first,second in [('B','S'),('B','O'),('B','P'),('B','N'),('P','N'),('H','L'),('H','Y'),('L','Y'),('O','S'),('S','P'),('S','N')]:
            if first not in complete or second not in complete:continue
            for o in ('F','R','F-R'):
                def arm_or_pair(m):
                    return contrast(p,m,h,'load')if o=='F-R'else one(p,m,h,o,'load')
                a,da=arm_or_pair(first);b,db=arm_or_pair(second)
                out['locations'].append(dict(parent=p,history=h,texture=o,second_minus_first=second+'-'+first,
                    p0_uV=(b-a)[0],p1_uV=(b-a)[1],allow_uV=(da+db).sum(),sign=sign(b-a,(da+db).sum())))
    return out
def check(old,new):
    for x,y in zip(old,new,strict=True):
        assert set(x)==set(y)
        for k,z in y.items():
            if isinstance(z,str):assert x[k]==z
            else:assert np.isclose(float(x[k]),z,atol=1e-14,rtol=1e-9),(k,x[k],z)
def verify():
    c=load();data=tables(c)
    checks,fu,fc=algebra(c)
    assert len([k for k in checks if k.endswith('_tight')])==8
    print('Checked numerical repeatability and tight replays',len(checks),'algebra per arm',fu,fc)
    for k,z in data.items():
        content=gzip.decompress((ROOT/(k+'.csv.gz')).read_bytes())
        if content!=format_table(z):check(csv.DictReader(io.StringIO(content.decode())),z)
        print(k,len(z))
    for m in 'OSPN':
        print(m,{a:sum(1 for r in data['margins'] if r['mask']==m and r['decision']==a)for a in ('shrinks','grows','unresolved')})
if __name__=='__main__':verify()
