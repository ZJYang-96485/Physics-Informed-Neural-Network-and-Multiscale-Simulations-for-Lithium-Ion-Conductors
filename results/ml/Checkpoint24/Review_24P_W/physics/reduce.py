"""Rebuild signed comparisons without external data, calibration or a solver run."""
from experiment import *
from sphere import predict,VP,A0,SLOT
from itertools import product
from collections import defaultdict
import io,csv
def key(z):
    return z['parent'],z['law'],z['tag'],z['n'],z['d'],z['sub'],z['hist'],z['arm']
def differences(k,events):
    x=np.array([r[k] for r in events])
    if k=='mV':x=(x-4000.)*1000.
    return dict(load=x[2],zero=x[3],r2=x[4],r10=x[5],r30=x[6],r60=x[7],r120=x[8],jump=x[2]-x[3],
                decay2=x[4]-x[8],decay10=x[5]-x[8],decay30=x[4]-x[6])
pairs=dict(jump=['load','zero'],decay2=['r2','r120'],decay10=['r10','r120'],decay30=['r2','r30'])
def sample_audit(a,q):
    w=np.load(ROOT/(a+'.npz'),allow_pickle=False)
    max_bv=0.
    owner=[]
    for event,idx in [('load',2),('zero',3),('two',4)]:
        v=w[event+'_outer']
        x=v[:,7]/C
        assert np.all((x>0)&(x<1))
        eta=(q['events'][idx]['mV']-4000.)/1000-(U0-x)
        flux=4*np.sqrt(x*(1-x))*np.sinh(eta*F/(2*Rg*298.15))
        masked=(v[:,6]==1)&(a[1]=='B')
        flux[masked]=0
        assert np.all(v[masked,8]==0.)
        max_bv=max(max_bv,float(np.abs(v[:,8]-flux).max()))
        end=v[v[:,6]==0]
        assert len(end)==872 and np.allclose(end[:,0],2.)
        owner.append(end[:,7]+C*np.where(end[:,5]==0,8,1)*end[:,8]/(64*K0))
    assert max_bv<1e-9
    error=float(abs(owner[0]-owner[1]).max())
    assert error<1.e-7
    for t in ('load','two'):
        sheet=w[t+'_sheet']
        assert np.all((sheet[:,6]-sheet[:,7])*sheet[:,8]>=0.)
    return dict(BV_A_m2=max_bv,owner_mol_m3=error)
def validate(d,checks):
    assert len(checks['pilot'])==8
    floors=dict(mV=.001,lag=.0001)
    for q in checks['pilot'].values():
        for k,s in [('mV',1000.),('lag',1.)]:floors[k]=max(floors[k],q[k]*s)
    for label,q in checks['controls'].items():
        _,a,h=label.split('_')
        v=d[f'48_{a}_coupled_32_0_1_{h}_0']
        err=compare(v,q)
        for k,s in [('mV',1000.),('lag',1.)]:floors[k]=max(floors[k],err[k]*s)
        if label.startswith('base'):
            for name,x in np.load(ROOT/(a+'.npz'),allow_pickle=False).items():check_sample(name,x)
            print(a,sample_audit(a,q))
    for h,a in product('AB',ARMS):
        v=d[f'48_{a}_coupled_32_0_1_{h}_0']
        t=d[f'48_{a}_coupled_32_0_1_{h}_1']
        assert t['geometry']==v['geometry']
        for k,s in [('mV',1000.),('lag',1.)]:
            floors[k]=max(floors[k],max(s*abs(r[k]-y[k]) for r,y in zip(v['events'],t['events'])))
    seen={};metrics=[]
    for name,z in sorted(d.items()):
        p,l,t,n,b,ss,h,a=key(z)
        g=seen.setdefault((p,n,b,a),z['geometry'])
        assert g==z['geometry']
        c=z['audit'];e=z['events']
        for k in ('inventory','local','sheet','law','jump','kinetic','integral'):assert c[k]<1.e-6,(name,k)
        assert c['steps']>=720*ss and c['low']>=-1e-7 and c['high']<=1.0000001 and max(c['balance'],c['rate'])<.001 and c['fixed_current_A']<1.e-20
        assert [r['event'] for r in e]==[90,180,240,'zero',242,250,270,300,360]
        levels=PROTOCOL['loads_mA'][h]
        qend=.1425/(V*C*F)
        assert c['event_current']<1.e-3
        assert max(abs(c[k]-qend)for k in ('net_storage','net_extraction'))<1.e-6
        inventory=np.cumsum(np.array([*levels,*([0]*6)])*np.array([90,90,60,0,2,8,20,30,60])*.001)/(V*C*F)
        for j,r in enumerate(e):
            assert abs(r['I_A']-(levels+[0.]*6)[j]*.001)<1e-15
            assert abs(r['particle_A']-r['I_A']*VP/V)<1e-20
            assert abs(r['positive_A']+r['negative_A']-r['particle_A'])<1e-20
            if a[1]=='B':assert r['slot_A']==0
            assert abs(r['qfrac']-inventory[j])<1.e-12
            assert r['bv']<1.e-6 and r['positive_A']>=0>=r['negative_A']
            if j>=3:assert r['negative_A']<0<r['positive_A']
        if l=='coupled':assert e[3]['negative_A']<0<e[3]['positive_A']
        m=dict(case=name,source=z['origin'],**{k:c[k] for k in 'steps cg_steps worst_outer rejected local sheet jump kinetic law inventory integral low high balance rate trace_current_A fixed_current_A'.split()})
        m.update(x_bar_load=U0-e[2]['qfrac'],surface_load_mol_m3=(U0-e[2]['qfrac'])*C-e[2]['lag'],load_mV=e[2]['mV'],load_net_pA=e[2]['particle_A']*1e12,load_slot_pA=e[2]['slot_A']*1e12,zero_in_pA=e[3]['negative_A']*1e12,zero_out_pA=e[3]['positive_A']*1e12)
        metrics.append(m)
    return floors,metrics
def contrasts():
    for h in 'AB':
        for a in ARMS:yield h,a,{(h,a):1}
        for label,x,y in [('F-R_B','FB','RB'),('F-R_O','FO','RO'),('O-B_F','FO','FB'),('O-B_R','RO','RB')]:
            yield h,label,{(h,x):1,(h,y):-1}
        yield h,'interaction',{(h,a):s for a,s in zip(ARMS,[-1,1,1,-1])}
    for a in ARMS:yield 'A-B',a,{('A',a):1,('B',a):-1}
    yield 'A-B','mean',{(h,a):.25*(1 if h=='A'else -1)for h in 'AB'for a in ARMS}
def tables():
    allcases=load();checks=json.loads(gzip.decompress((ROOT/'checks.json.gz').read_bytes()))
    floors,metrics=validate(allcases,checks)
    grouped=defaultdict(dict)
    for z in allcases.values():
        if z['strict']:continue
        parent,law,tag,n,d,ss,h,a=key(z)
        grouped[parent,law,tag,n,d,ss][h,a]=z['events']
        if law=='coupled' and tag=='base':
            grouped[parent,'sphereA','base',n,d,ss][h,a]=predict(a[1],h,.5/ss)
    rows=[];screen=[];bases={}
    for (parent,law,tag,n,d,ss),events in sorted(grouped.items()):
        if len(events)!=8:continue
        for k in ('mV','lag'):
            data={u:differences(k,e)for u,e in events.items()}
            if law in ('coupled','robin') and tag=='base':
                bases[parent,k,n,d,ss,law]=data
            for h,label,w in contrasts():
                values={m:sum(ww*data[j][m]for j,ww in w.items())for m in data['A','FB']}
                rows.append(dict(parent=parent,law=law,scenario=tag,n=n,shift=d,dt_s=.5/ss,history=h,effect=label,unit='uV' if k=='mV'else 'mol/m3',**values))
    for parent,k,law in sorted(set((q[0],q[1],q[5]) for q in bases)):
        ids=[(48,1),(48,2),(64,1)]
        if not all((parent,k,n,j,s,law)in bases for n,s in ids for j in (0,1)):continue
        for h,label,w in contrasts():
            def one_arm(u,m):
                get=lambda n,j,s:bases[parent,k,n,j,s,law][u][m]
                mesh=max(abs(get(64,j,1)-get(48,j,1))for j in (0,1))
                dt=max(abs(get(48,j,1)-get(48,j,2))for j in (0,1))
                pos=max(abs(get(n,0,s)-get(n,1,s))for n,s in ids)
                return np.array([mesh,dt,pos,floors[k]*(1+(m in pairs))])
            for m in data['A','FB']:
                value=[sum(ww*bases[parent,k,64,j,1,law][u][m] for u,ww in w.items())for j in (0,1)]
                components=sum(abs(ww)*one_arm(u,m)for u,ww in w.items())
                total=components.sum()
                endpoint=sum(abs(ww)*one_arm(u,f).sum()for u,ww in w.items()for f in pairs.get(m,[m]))
                def verdict(a):
                    return int(np.sign(value[0])) if value[0]*value[1]>0 and min(map(abs,value))>a else 0
                screen.append(dict(parent=parent,history=h,effect=label,unit='uV' if k=='mV'else 'mol/m3',outcome=m,p0=value[0],p1=value[1],mesh=components[0],clock=components[1],placement=components[2],algebra=components[3],allowance=total,endpoint=endpoint,sign=verdict(total),endpoint_sign=verdict(endpoint),law=law))
    delta=[]
    paired={}
    for row in screen:
        ky=tuple(row[f] for f in ('parent','history','effect','unit','outcome'))
        if row['law']=='coupled':
            paired[ky]=row
        else:
            ref=paired[ky]
            diff={k:ref[k]-row[k] for k in ('p0','p1')}
            extra={k:ref[k]+row[k] for k in ('allowance','endpoint')}
            def status(bound):
                a,b=diff.values()
                return int(np.sign(a))if a*b>0 and min(abs(a),abs(b))>bound else 0
            delta.append(dict(zip(('parent','history','effect','unit','outcome'),ky),**diff,**extra,sign=status(extra['allowance']),endpoint_sign=status(extra['endpoint'])))
    return dict(audit=metrics,effects=rows,screen=[v for v in screen if v['law']=='coupled'],robin=[v for v in screen if v['law']=='robin'],boundary_difference=delta)
def encoded(arr):
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=list(arr[0]),lineterminator='\n');w.writeheader()
    for x in arr:w.writerow({k:format(v,'.12g')if isinstance(v,(float,np.floating))else v for k,v in x.items()})
    return f.getvalue().encode()
if __name__=='__main__':
    data=tables()
    for k,v in data.items():
        if not v:continue
        src=encoded(v)
        if '--emit'in sys.argv:
            dst=Path(sys.argv[sys.argv.index('--emit')+1])/(k+'.csv.gz')
            dst.write_bytes(gzip.compress(src,mtime=0))
        else:
            ref=gzip.decompress((ROOT/(k+'.csv.gz')).read_bytes())
            if src!=ref:
                ref=list(csv.DictReader(io.StringIO(ref.decode())))
                assert len(ref)==len(v)
                for i,j in zip(ref,v):
                    for field,value in j.items():
                        if isinstance(value,str):assert value==i[field]
                        else:assert np.isclose(float(i[field]),value,rtol=1e-9,atol=1e-9)
        print(k,len(v))
    print('maximum conservation residuals',[(k,max(x[k]for x in data['audit']))for k in ('inventory','balance','local','sheet','jump','kinetic','integral')])
