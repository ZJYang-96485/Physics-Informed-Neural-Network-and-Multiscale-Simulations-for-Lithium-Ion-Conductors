"""D48 synthetic paired tables. Standard library only. No solver or measurement access."""
from pathlib import Path
from itertools import product
from hashlib import sha256
from math import pi, fsum, isfinite
import argparse, csv, gzip, io, json, sys

HERE=Path(__file__).resolve().parent
ARMS=('FB','FO','RB','RO')
LAWS=('robin','tangent','coupled')
HIST=('A','B')
# n, half-cell placement index, substeps per 0.5 s. First two columns are the paired centers.
SETTINGS=((48,0,1),(48,1,1),(32,0,1),(32,1,1),(32,0,2))
TIMES=(90,180,240,'zero',242,250,270,300,360)
EVENTS=('load90','load180','load240','zero','rest2','rest10','rest30','rest60','rest120')
SIGNS={name:tuple(int(a==name) for a in ARMS) for name in ARMS}
SIGNS.update({'mean':(.25,.25,.25,.25),'F-R_B':(1,0,-1,0),'F-R_O':(0,1,0,-1),
              'O-B_F':(-1,1,0,0),'O-B_R':(0,0,-1,1),'F-R':(.5,.5,-.5,-.5),
              'O-B':(-.5,.5,-.5,.5),'interaction':(-1,1,1,-1)})
HWEIGHTS={'A':(1,0),'B':(0,1),'A-B':(1,-1)}
POTENTIALS={name:((i,1),) for i,name in enumerate(EVENTS)}
POTENTIALS['jump']=((2,1),(3,-1))
for k in range(5,9):
    POTENTIALS['drop'+str(TIMES[k]-240)]=((4,1),(k,-1))
VOL=pi*.009**2*74e-6*.77*.92
C=63104.
F=96485.33212
VP=4.866523462787968e-17
X0=.7949617296261753
ALG={'mV':1e-6,'lag':1e-4}
def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def hash_bytes(x):
    return sha256(x).hexdigest()

def encode(obj):
    return (json.dumps(obj,ensure_ascii=True,allow_nan=False,sort_keys=True,indent=1)+'\n').encode()

def table(records):
    b=io.StringIO(newline='')
    writer=csv.DictWriter(b,fieldnames=list(records[0]),lineterminator='\n')
    writer.writeheader()
    for r in records:
        writer.writerow({k:format(v,'.15g') if isinstance(v,float) else v for k,v in r.items()})
    return b.getvalue().encode()

def ingest(folder,legacy):
    if folder is None:
        archive=HERE/'paired/source.json.gz'
        with gzip.open(archive,'rb') as f:
            data=f.read(900001)
        require(len(data)<=900000,'Unexpected source payload size')
        return json.loads(data)
    names=['kinetics.py','run_particle.py','features.py','legacy.py']
    checks={key:hash_bytes((HERE/key).read_bytes()) for key in names}
    lock=json.loads((HERE.parent/'lock.json').read_bytes())
    manifest=(legacy/'SHA256SUMS.txt').read_bytes()
    require(hash_bytes(manifest)==lock['reference'],'Unrecognized 24N manifest')
    geometry=(legacy/'solver/geometry_index.json').read_bytes()
    require(hash_bytes(geometry)+'  solver/geometry_index.json' in manifest.decode().splitlines(),'Geometry index digest')
    ids={k:v['id'] for k,v in json.loads(geometry).items()}
    raw={p.name:p.read_bytes().decode('utf8') for p in sorted(folder.glob('*.json'))}
    return dict(records=raw,source=checks,geometry=ids,geometry_index_sha256=hash_bytes(geometry))

def audit_sources(package):
    audits,events,lookup=[],[],{}
    raw=package['records']
    require(len(raw)==120,'Expected 120 source records')
    for law,arm,hist,(n,d,sub) in product(LAWS,ARMS,HIST,SETTINGS):
        name=f'48_{arm}_{law}_{n}_{d}_{sub}_{hist}_0.json'
        block=json.loads(raw[name])
        require((block['parent'],block['arm'],block['law'],block['n'],block['d'],block['sub'],
                block['hist'],block['strict'])==(48,arm,law,n,d,sub,hist,False),name)
        require(block['source']==package['source'] and block['geometry']==package['geometry'][f'{arm}_{n}_{d}'],name)
        base=dict(law=law,arm=arm,hist=hist,n=n,shift=d/2,dt_s=.5/sub)
        a=block['audit']
        require(a['steps']==720*sub and a['rejected']==0 and all(isfinite(z) for z in a.values()),name)
        require(max(a[k] for k in ('local','sheet','jump','law','inventory','integral','kinetic'))<1e-6
                and max(a[k] for k in ('balance','rate','event_current'))<1e-3 and
                a['low']>=-1e-7 and a['high']<=1+1e-7,name+' failed audit')
        require([r['event'] for r in block['events']]==list(TIMES),name+' event order')
        lookup[law,arm,hist,n,d,sub]=block['events']
        currents=[.001,.00025,.0005] if hist=='A' else [.00025,.001,.0005]
        integral=0.
        max_ratio_error=max_charge_error=0.
        for k,r in enumerate(block['events']):
            current=currents[k] if k<3 else 0.
            if k<3:
                integral+=current*(90 if k<2 else 60)
            require(all(isfinite(z) for key,z in r.items() if key!='event'),name+' nonfinite')
            require(current==r['I_A'] and r['bv']<1e-6 and (arm[-1]=='O' or r['slot_A']==0.),name)
            delta=abs(r['particle_A']-current*VP/VOL)
            closure=abs(r['positive_A']+r['negative_A']-r['particle_A'])
            max_ratio_error=max(max_ratio_error,delta,closure)
            require(max_ratio_error<1e-20,name+' current')
            require(current or r['negative_A']<0<r['positive_A'],name+' signed exchange')
            max_charge_error=max(max_charge_error,abs(r['qfrac']-integral/(F*C*VOL)))
            require(max_charge_error<1e-12,name+' inventory')
            events.append(dict(**base,event=EVENTS[k],time_s=240 if k==3 else TIMES[k],
                    rest_s='' if k<3 else 0 if k==3 else TIMES[k]-240,layer_mA=1000*current,
                    removed_mAs=1000*integral,particle_A=r['particle_A'],positive_A=r['positive_A'],
                    negative_A=r['negative_A'],slot_A=r['slot_A'],j_min_A_m2=r['min_j'],j_max_A_m2=r['max_j'],
                    q_fraction=r['qfrac'],xbar=X0-r['qfrac'],lag_mol_m3=r['lag'],V_mV=r['mV'],
                    uniform_mV=r['uniform'],excess_mV=r['mV']-r['uniform'],event_law_residual=r['bv']))
        net_error=max(abs(a[k]-integral/(F*C*VOL)) for k in ('net_storage','net_extraction'))
        require(abs(integral-.1425)<1e-14 and net_error<1e-6,name+' final balance')
        audits.append(dict(**base,filename=name,sha256=hash_bytes(raw[name].encode()),geometry=block['geometry'],
                max_inventory_error=max_charge_error,final_net_error=net_error,max_current_abs_A=max_ratio_error,
                **{'audit_'+k:v for k,v in a.items()}))
    return audits,events,lookup

def build_atoms(lookup,field):
    # One scalar observable at five settings, then sensitivity on the observable itself.
    # Never use signed cancellation between distinct histories, arms, or laws.
    atoms={}
    for law,arm,hist,obs in product(LAWS,ARMS,HIST,POTENTIALS):
        points=POTENTIALS[obs]
        values=[]
        for n,d,s in SETTINGS:
            trace=lookup[law,arm,hist,n,d,s]
            values.append(fsum(coef*trace[j][field] for j,coef in points))
        a,b,c,d,e=values
        mesh=max(abs(a-c),abs(b-d))
        clock=abs(c-e)
        placement=max(abs(a-b),abs(c-d))
        algebraic=ALG[field]*len(points)
        allowance=fsum([mesh,clock,placement,algebraic])
        loose=(allowance if len(points)==1 else
               fsum(abs(w)*atoms[law,arm,hist,EVENTS[j]][-2] for j,w in points))
        atoms[law,arm,hist,obs]=(*values,mesh,clock,placement,algebraic,allowance,loose)
    return atoms

def reduce_contrast(atoms,laws,arms,hist,obs):
    weights=[]
    for (law,lw),(arm,aw),(h,hw) in product(laws.items(),zip(ARMS,SIGNS[arms]),zip(HIST,HWEIGHTS[hist])):
        if lw*aw*hw:
            weights.append((lw*aw*hw,atoms[law,arm,h,obs]))
    values=[fsum((w if j<5 else abs(w))*r[j] for w,r in weights) for j in range(11)]
    y,z,coarse,second,half,mesh,clock,placement,alg,allowance,loose=values
    require(abs(allowance-fsum([mesh,clock,placement,alg]))<1e-11,'Allowance mismatch')
    def resolved(limit):
        return int(y*z>0 and min(abs(y),abs(z))>limit)
    return dict(hist=hist,arm=arms,observable=obs,shift0=y,shift1=z,
           coarse0=coarse,coarse1=second,coarse_half0=half,mesh=mesh,time=clock,placement=placement,
           algebraic=alg,allowance=allowance,low=y-allowance,high=y+allowance,
           same_sign=int(y*z>0),resolved=resolved(allowance),endpoint_sum=loose,
           resolved_endpoint_sum=resolved(loose))

def summarize(package):
    audits,events,lookup=audit_sources(package)
    voltage=build_atoms(lookup,'mV')
    lag=build_atoms(lookup,'lag')
    contrast,history,law_pairs=[],[],[]
    for law,arm,hist,obs in product(LAWS,SIGNS,HWEIGHTS,POTENTIALS):
        row=reduce_contrast(voltage,{law:1},arm,hist,obs)
        contrast.append(dict(law=law,units='mV',**row))
        contrast.append(dict(law=law,units='mol_m3',**reduce_contrast(lag,{law:1},arm,hist,obs)))
        if arm in (*ARMS,'mean') and hist=='A-B' and obs.startswith('drop'):
            history.append(dict(law=law,arm=arm,rest_s=int(obs[4:]),delta_uV=row['shift0']*1000,
                   allowance_uV=row['allowance']*1000,shift1_uV=row['shift1']*1000,resolved=row['resolved'],
                   mesh_uV=1000*row['mesh'],time_uV=1000*row['time'],placement_uV=1000*row['placement'],
                   algebraic_uV=1000*row['algebraic'],endpoint_sum_uV=1000*row['endpoint_sum'],
                   resolved_endpoint_sum=row['resolved_endpoint_sum']))
    comparisons=[('coupled','robin'),('coupled','tangent'),('tangent','robin')]
    for (a,b),arm,hist,obs in product(comparisons,(*ARMS,'mean'),HWEIGHTS,POTENTIALS):
        law_pairs.append(dict(law=a+'-'+b,units='mV',**reduce_contrast(voltage,{a:1,b:-1},arm,hist,obs)))
    def maximum(records,key):
        return max(abs(r[key]) for r in records)
    stats=dict(parent=48,source_cases=len(audits),event_rows=len(events),
               total_steps=sum(a['audit_steps'] for a in audits),rejected=sum(a['audit_rejected'] for a in audits),
               low=min(a['audit_low'] for a in audits),high=max(a['audit_high'] for a in audits),
               maximum={k:maximum(audits,k) for k in audits[0] if k.startswith(('audit_','max_','final_'))},
               peak_abs_rest_current_A=max(abs(r['particle_A']) for r in events if r['layer_mA']==0),
               signed_rest_events=sum(r['layer_mA']==0 and r['negative_A']<0<r['positive_A'] for r in events),
               sensitivity='32/48 mesh, two placements, half time only at 32 shift0, algebraic floor proxy',
               placement_id={'0':0.,'1':.5},available_n_d_sub=SETTINGS,algebraic_floor=ALG,
               geometry_index_sha256=package['geometry_index_sha256'],source=package['source'],
               arm_weights=SIGNS,history_weights=HWEIGHTS,
               paired_records=len(contrast),law_pairs=len(law_pairs),history_records=len(history))
    require(len(history)==60 and len(contrast)==3024,'Unbalanced output')
    files={name+'.csv':table(rows) for name,rows in [('events',events),('audits',audits),('contrasts',contrast),
                                                   ('history',history),('laws',law_pairs)]}
    files['summary.json']=encode(stats)
    for r in history:
        if r['arm']=='mean' and r['rest_s'] in (30,120):
            print(r['law'],r['rest_s'],*[round(r[k],5) for k in ('delta_uV','allowance_uV','shift1_uV','endpoint_sum_uV')])
    return files

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path,help='Directory containing the 120 original JSON records')
    parser.add_argument('--legacy',type=Path,help='Verified N_W path, required for --source')
    parser.add_argument('--out',type=Path,help='Fresh output path. Omit for read-only verification.')
    parser.add_argument('--guard',action='store_true',help='Local closeout coordinator only')
    args=parser.parse_args()
    package=ingest(args.source,args.legacy)
    files=summarize(package)
    if args.out is None:
        for name,content in files.items():
            require(content==(HERE/'paired'/name).read_bytes(),'Replay discrepancy '+name)
        print('Verified source and table values for 120 simulations, 1080 events and 3024 paired records.')
        return
    files['source.json.gz']=gzip.compress(encode(package),compresslevel=8,mtime=0)
    total=sum(((len(v)+4095)//4096)*4096 for v in files.values())
    require(total<2700000,'Tabulation payload too large')
    if args.guard:
        sys.path.insert(0,str(Path.cwd()))
        import resume
        with resume.mutex():
            require(resume.close_guard(42)['status']=='OK','Guard')
    args.out.mkdir(parents=True,exist_ok=False)
    for name,content in files.items():
        with (args.out/name).open('xb') as f:
            f.write(content)
    print('Rounded data bytes',total)

if __name__=='__main__':
    main()
