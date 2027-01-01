"""Prospective observation scenarios for the area-matched difference of magnitudes."""
from pathlib import Path
import numpy as np
import json,sys,io,gzip,csv,math
from scorer import statistic,decide,radius,wilson
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'simulation'))
from sphere import predict
PLAN=json.loads((ROOT/'plan.json').read_bytes())
N=PLAN['draws_per_batch'];SEED=PLAN['seed']
DESIGNS=PLAN['designs']
SC=('clean','read5','offset','channel','common','specimen','jitter','q191','hidden','moving','combined','combined_step','combined_moving')
RANGE=[5,10,20,30,50,75,100,150,200,250,300,400,500,750,1000,1500,2000]
V0=4.e6
def controls(h):
    sphere=1000.*predict('B',h)[2]['mV']
    p=0.
    for t,i in zip([90,90,60],[1,.25,.5]if h=='A'else [.25,1,.5]):
        p=i+(p-i)*np.exp(-t/3)
    elec=V0+1000.*(5.805785359816788*.5+5.842800276378832*p)
    same=lambda x:np.full(4,x)
    yield 'zero',same(V0)
    yield 'sphere',same(sphere)
    yield 'electrical',same(elec)
    for v in (150.,300.):
        for s in (-1,1):
            yield ('equal'if s==1 else 'opposite')+str(int(v)),same(sphere)+v/2*np.array([1,-1,s,-s])
def template(h,mag):
    y=dict(controls(h))['sphere'].copy()
    y[:2]+=np.array([.5,-.5])*mag
    return y
def disturbance(code,design,h,stream):
    # Randomize channel IDs, then swap F and R within both masks on the second run.
    # Independent trials by row. Pair trials by random stream between designs.
    combined=code.startswith('combined')
    hidden=code in ('moving','hidden','combined_step','combined_moving')
    family='combined' if combined else 'read5' if hidden else code
    rng=np.random.default_rng([SEED,SC.index(family),ord(h),stream])
    def uni(scale,shape):return rng.uniform(-scale,scale,shape)
    perm=rng.random((N,4)).argsort(axis=-1)
    channels=np.stack((perm,perm if design=='fixed' else perm[:,[1,0,3,2]]),1)
    def assign(values):return values[np.arange(N)[:,None,None],channels]
    constant=assign(uni(1000.,(N,4))) if combined or code=='offset' else 0.
    channel=assign(uni(150.,(N,4))) if combined or code=='channel' else np.zeros_like(channels,float)
    common=uni(150.,(N,1,1))if combined or code=='common'else 0.
    specimen=uni(150.,(N,1,4))if combined or code=='specimen'else 0.
    timing=uni(.01,(N,2,4))*95.35 if combined or code=='jitter'else 0.
    read=5 if family in ('combined','read5')else 0.
    phase=assign(uni(95.5,(N,4)))if combined or code=='q191'else None
    if hidden:
        indices=np.array([0,int(code in ('moving','combined_moving'))])
        channel=channel+300*(channels==indices[None,:,None])
    def quant(y):
        if phase is None:return y
        return 191.*np.rint((y+phase)/191.)-phase
    # Calculate in absolute microvolts, including reading and phase prior to differencing.
    def error():return uni(read,(N,2,4))
    x0=quant(V0+constant+error())
    perturb=common+constant+channel+timing+specimen+error()
    witness=quant(V0+constant+common+channel+error())-quant(V0+constant+error())
    def generate(v):
        y=quant(np.asarray(v)[None,None,:]+perturb)-x0
        if design=='balanced_ref':y-=witness
        return y
    return generate
def calibrate(code,design,h):
    ref='read5' if code in ('hidden','moving')else 'combined' if code.startswith('combined_')else code
    z=[statistic(disturbance(ref,design,h,100+j)(y)) for j,(label,y)in enumerate(controls(h))]
    return radius(np.array(z))
def metrics(arms,r,sign):
    z=statistic(arms);call=decide(z,r)
    good=int(np.sum(call==sign)) if sign else int(np.sum(call!=0))
    bad=int(np.sum(call==-sign)) if sign else 0
    abstain=N-good-bad;lo,hi=wilson(good,N)
    assert abstain==np.sum(call==0)
    fb,rb,fs,rs=arms.mean(axis=1).T
    return dict(n=N,call=good,opposite=bad,abstain=abstain,rate=good/N,low=lo,high=hi,
                mean_observed_uV=z.mean(),mean_abs_B_uV=np.abs(fb-rb).mean(),mean_abs_S_uV=np.abs(fs-rs).mean())
def inputs():
    cases=json.loads(gzip.decompress((ROOT.parent/'simulation/cases.json.gz').read_bytes()))
    groups={}
    for k,r in cases.items():
        p,arm,h,n,d,sub,tag=k.split('_',6)
        if (n,sub,tag)==('64','1','base') and arm[0]in 'BS':
            groups.setdefault((h,int(p),int(d)),{})[arm]=1000*r['events'][2]['mV']
    for (h,p,d),data in sorted(groups.items()):
        if len(data)==4:
            yield h,p,d,np.array([data[k] for k in ('BF','BR','SF','SR')])
def invariant():
    rng=np.random.default_rng(124)
    a=rng.normal(size=(111,2,4));perm=rng.permutation(len(a))
    assert np.allclose(statistic(a[perm]),statistic(a)[perm])
    assert np.allclose(statistic(a[:,:,::-1]),-statistic(a))
    assert np.allclose(statistic(a[:,:,[1,0,3,2]]),statistic(a))
    assert np.allclose(statistic(a+4.),statistic(a))
    for d in DESIGNS:
        for h in 'AB':
            clean=disturbance('clean',d,h,170)
            for _,v in controls(h):assert np.max(abs(statistic(clean(v))))<1e-7
            assert np.allclose(statistic(clean(template(h,100))),100)
    for d in ('balanced','balanced_ref'):
        fake=disturbance('channel',d,'A',300)(template('A',200))
        assert np.allclose(statistic(fake),200,atol=1e-7,rtol=0)
    print('Blind score invariants passed',flush=True)
def evaluate(sig):
    invariant()
    result={k:[] for k in ('nulls','signals','resolution','thresholds')}
    for h in 'AB':
        for code in SC:
            for design in DESIGNS:
                r=calibrate(code,design,h);labels=dict(history=h,scenario=code,design=design,radius_uV=r)
                nulls=[]
                for j,(name,target)in enumerate(controls(h)):
                    obs=disturbance(code,design,h,200+j)(target)
                    m=metrics(obs,r,0)
                    result['nulls'].append(dict(**labels,control=name,**m));nulls.append(m['high'])
                fp=max(nulls);ok=fp<=.05
                # The scorer receives anonymous perturbed arm voltages. Truth is used only to grade calls.
                use=disturbance(code,design,h,400)
                for hh,p,d,u in sig:
                    if hh!=h:continue
                    for rev in [0,1]:
                        y=u if not rev else u[[2,3,0,1]]
                        truth=abs(y[0]-y[1])-abs(y[2]-y[3])
                        assert abs(truth)>1.e-7
                        m=metrics(use(y),r,int(np.sign(truth)))
                        result['signals'].append(dict(**labels,parent=p,placement=d,reverse=rev,
                           truth_uV=truth,worst_null_upper=fp,gate=int(ok and m['low']>=.8),**m))
                use=disturbance(code,design,h,300)
                md=None
                keep=ok
                for mag in reversed(RANGE):
                    y=template(h,mag)
                    for sign in (1,-1):
                        m=metrics(use(y if sign==1 else y[[2,3,0,1]]),r,sign)
                        keep=keep and m['low']>=.8
                        result['resolution'].append(dict(**labels,truth_uV=sign*mag,**m))
                    if keep:md=mag
                result['thresholds'].append(dict(**labels,worst_null_upper=fp,pass_null=int(ok),minimum_uV=md))
        print(h,len(result['signals']),'signal conditions',flush=True)
    return result
def encode(rows):
    buf=io.StringIO()
    w=csv.DictWriter(buf,list(rows[0]),lineterminator='\n');w.writeheader()
    for z in rows:w.writerow({k:format(v,'.12g') if isinstance(v,(float,np.floating)) else v for k,v in z.items()})
    return buf.getvalue().encode()
def verify(tables):
    for name,values in tables.items():
        old=list(csv.DictReader(io.StringIO(gzip.decompress((ROOT/(name+'.csv.gz')).read_bytes()).decode())))
        for row,ref in zip(values,old,strict=True):
            for k,v in row.items():
                if isinstance(v,(float,np.floating)):
                    assert math.isclose(float(ref[k]),v,abs_tol=1e-6,rel_tol=1e-8),(name,k,ref[k],v)
                elif v is None:assert ref[k]==''
                else:assert str(v)==ref[k]
if __name__=='__main__':
    verify(evaluate(list(inputs())))
    print('Detector reproduction passed')
