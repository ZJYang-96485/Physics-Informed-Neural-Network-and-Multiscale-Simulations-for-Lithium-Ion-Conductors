"""Post hoc checks of the calibration mix. No changes to the released study."""
from pathlib import Path
import itertools,sys,copy,statistics
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parents[1]/'mj1'))
from common import *
from models import bases,calibrate,predict,base,regression,GRID
from metrics import enhanced
METRICS=('Q_abs_mAh','taper_MAE_A')
RANGES={2:(265,297),3:(316,348)}
def run():
    require(sha(root/'PLAN.md')=='feb022edb9b4fea8b35445a4d3c949884d25f0f1e1986e64a76b01bb09aa1b93','Unexpected plan')
    verify_folder(DATA)
    dev=inputs(DATA/'development.csv.gz')
    raw=inputs(DATA/'prefix.csv.gz')
    u=np.median(np.loadtxt(DATA/'reference.csv.gz',delimiter=',',skiprows=1)[:,list(TRAIN)],axis=1)
    data={(c,s):dev[c,s] for c in TRAIN for s in REGIMES['lower']['train']}
    for c,(a,b) in RANGES.items():
        window=data[c,32][a:b+1]
        require(np.array_equal(window[:,0],np.arange(a,b+1)) and np.max(np.abs(np.diff(window[:,2])*1000-.4))<1e-8,'Ramps')
    def fit(pair):
        blocks={k:z for k,z in data.items() if not(k[0] in pair and k[1]==32)}
        return calibrate(blocks,u,'lower',bases(),'quadratic',bool(pair))
    fits={'all':fit(())}
    for pair in itertools.combinations(TRAIN,2):
        fits['joint'+''.join(map(str,pair))]=fit(pair)
    # Reconstruct the original bounded regression. Mask rows in the objective only.
    U,initial,B,_=fits['all']
    for mode,count in [('check',0),('ramp',13),('voltage',360)]:
        target=[]
        design={m:[]for m in MODELS}
        for (c,s),y in data.items():
            times=np.arange(5,len(y),5)
            if c in RANGES and s==32:
                lo,hi=RANGES[c]
                if mode=='ramp':times=times[(times<lo)|(times>hi)]
                if mode=='voltage':times=times[:0]
            arr=base(y,'quadratic')
            target.append((y[:,2]-np.interp(y[:,3]-y[0,3],GRID,U))[times])
            for m in MODELS:
                design[m].append(np.column_stack((arr,B[m].terms(y)))[times])
        sol=copy.deepcopy(fits['all'])
        Y=np.concatenate(target)
        require(len(Y)==initial['rows']-count,'Row count')
        sol[1]['rows']=len(Y)
        for m in MODELS:
            beta=regression(np.vstack(design[m]),Y,'quadratic').x
            if mode!='ramp':
                ref=fits['all' if mode=='check'else 'joint23'][1]['fits'][m]['beta']
                require(np.allclose(beta,ref,rtol=1e-7,atol=1e-10),'Coefficient mismatch')
            sol[1]['fits'][m]['beta']=beta
        if mode!='check':fits[mode]=sol
    thermal=copy.deepcopy(fits['all'])
    for key in ('thermal','thermal_rows'):
        thermal[1][key]=fits['joint23'][1][key]
    fits['thermal']=thermal
    predictions={};coef={}
    for label,cal in fits.items():
        info=cal[1]
        coef[label]=dict(thermal=info['thermal'],voltage_rows=info['rows'],thermal_rows=info['thermal_rows'],
                         beta={m:info['fits'][m]['beta'] for m in MODELS})
        for m in MODELS:
            for c in HELD:
                predictions[label,m,c]=predict(raw[c,36],36,m,1.,cal)
    # No measured suffix values enter the fitting or forecast loops.
    suffix=inputs(DATA/'suffix.csv.gz')
    anchors={(('joint23' if int(q['drop_dynamic'])else 'all'),q['model'],int(q['cell'])):q for q in
             rows(HERE/'explore/tables/cases.csv.gz') if q['drop_reference']=='0'}
    vals={}
    for key,(p,meta) in predictions.items():
        label,m,c=key
        loss=enhanced(np.vstack((raw[c,36],suffix[c,36])),p,10.5,None)
        vals[key]=dict(setting=label,model=m,cell=c,offset_mV=meta['offset_mV'],
                       **{k:loss[k]for k in (*METRICS,'Q_error_mAh','I900_error_A','timing_s','predicted_proxy_s')})
        if key in anchors:
            for met in METRICS:
                require(abs(loss[met]-float(anchors[key][met]))<1e-4,'Earlier score changed')
    require(len(vals)==240 and len(anchors)==48 and anchors.keys()<=vals.keys(),'Case membership')
    out=[]
    for label in fits:
        r=dict(setting=label,voltage_rows=coef[label]['voltage_rows'],thermal_rows=coef[label]['thermal_rows'])
        for met in METRICS:
            def avg(m):
                return statistics.mean(vals[label,m,c][met]for c in HELD)
            r['BE37_'+met]=avg('be37')
            for m in ('sphere','electrical','kernel','area','exp37'):
                r[m+'_minus_BE37_'+met]=avg(m)-avg('be37')
        out.append(r)
        print(label,*[round(v,6)for k,v in r.items()if k.startswith(('sphere','electrical','BE37'))])
    return list(vals.values()),coef,out

if __name__=='__main__':
    cases,coef,summary=run()
    folder=root/'tables'
    if len(sys.argv)==3 and sys.argv[1]=='--output':
        commit(Path(sys.argv[2]),{'cases.csv.gz':table(cases),'summary.csv':gzip.decompress(table(summary)),
                 'coefficients.json.gz':gzip.compress(encoded(coef),mtime=0)})
    else:
        require(len(sys.argv)==1,'Use --output NEW_DIRECTORY to rebuild')
        verify_folder(folder)
        for name,new in [('summary.csv',summary),('cases.csv.gz',cases)]:
            for v,z in zip(new,rows(folder/name),strict=True):
                for k,val in v.items():
                    if k in ('setting','model'):
                        require(val==z[k],'Case order')
                    else:
                        require(abs(float(z[k])-val)<(1e-5 if k.endswith('_A')else 1e-4),'Changed '+k)
        ref=json.loads(gzip.decompress((folder/'coefficients.json.gz').read_bytes()))
        for label,z in coef.items():
            for a,b in [(z['thermal'],ref[label]['thermal'])]+[(z['beta'][m],ref[label]['beta'][m])for m in MODELS]:
                require(np.allclose(a,b,rtol=1e-5,atol=1e-7),'Fit mismatch')
        print('Verified matched-size and flagged-voltage tests, 240 predictions.')
