"""Independent first-order conditions, forward RC recursion and chronology checks.
Use only the permitted 18 training pulse voltages and 24N's predicted RC curves.
Usage: echeck.py BUNDLE PARQUET PREVIOUS_ELECTRODE [REPORT_PATH]
"""
from pathlib import Path
import sys, math, json, hashlib
import numpy as np
from e24 import HERE, TAUS, REST, M, X0, TIME, VOLT, open_source, cols, check, sha, hash_payload, replay, require, save, packed

def protect_reduced(bundle,data,model):
    """A later direct-model extension cannot change any previously issued forecast."""
    old=HERE/'reduced_lock'
    check(old,{'receipt.json':'06dea56273b184a4b15b2d2ac2363d07b3664f2327b8cda8fccf8c4139213052',
               'predictions.json':'29b62fc682d6912ae73d020c4aac9b3aac3b23bbbe632b68e300bc41c9bdea8b'})
    a=json.loads((old/'receipt.json').read_bytes())
    b=json.loads((bundle/'receipt.json').read_bytes())
    for k in ['predictor_input','predict_code','code']:
        require(a[k]==b[k],'changed '+k)
    check(HERE,{**a['predict_code'],**a['code']})
    def strip(d):
        return {k:v for k,v in d.items() if not k.startswith(('robin','coupled'))}
    reduced=dict(model,origin_excess=strip(model['origin_excess']),matched=strip(model['matched']))
    require(hashlib.sha256(packed(reduced)+b'\n').hexdigest()==a['files']['model.json'],'model changed')
    prior=json.loads((old/'predictions.json').read_bytes())
    for x,expected in zip(data,prior['per_pulse'],strict=True):
        scenarios={k:{tag:v for tag,v in cases.items() if tag in a['requests']}
                   for k,cases in strip(x['scenarios']).items()}
        digest=hash_payload([strip(x['predictions']),scenarios,strip(x['excess'])])
        require(digest==expected['sha256'],'changed reduced prediction '+str(x['pulse']))
    return dict(reduced_payloads_matching=len(data),reduced_lock=sha(old/'receipt.json'))

def compare_historical(data,previous):
    path=previous/'results/predictions/fit.json'
    require(sha(path)=='caced94bc48832fd8336b698923e539d2522cbaf4ecfa75cae1b92eaf5c9a88e','24N prediction hash')
    m=json.loads(path.read_bytes())['RC']
    out={}
    for label in ['RC1','RC2']:
        raw=np.array(m[label]['raw'])
        y=np.array([x['predictions'][label+'_24N'][1] for x in data])
        drops=y[:,REST==2.]-y[:,(REST>=2.)&(REST%2.==0.)]
        e=float(abs(raw-drops).max())
        require(e<1e-10,'historical RC mismatch')
        out[label]=dict(n=raw.size,maximum_difference_mV=e)
    return out

def check_training(data,model,details,parquet):
    f,_=open_source(parquet)
    gradient={};loss={};worst={}
    z=np.zeros(6)
    for x in data:
        t=np.r_[x['prev'],x['t'],x['zero']]
        i=np.r_[0.,x['i']*1000.,0.]
        rc=[z.copy()]
        for dt,av in zip(np.diff(t),.5*(i[1:]+i[:-1]),strict=True):
            z=z+(av-z)*(-np.expm1(-dt/TAUS))
            rc.append(z.copy())
        r=np.array(rc)
        instant=np.vstack([r[1:-1],np.exp(-REST[:,None]/TAUS)*z])-r[0]
        z*=np.exp(-(x['final']-x['zero'])/TAUS)
        q=np.r_[x['q'],np.full(len(REST),x['qzero'])]/M
        n=len(x['q'])
        p=x['pulse']
        if p<=18:
            a=2+2*p
            load=cols(f,a,[VOLT])[0]*1000.
            times,v=cols(f,a+1,[TIME,VOLT])
            u=np.interp(REST,times-times[0],v)*1000.
            truth=np.r_[load,u]
        for key,item in model['matched'].items():
            if key not in x['predictions']:continue
            k=item['feature']
            alpha=np.asarray(item['coef'])
            columns=[np.r_[i[1:-1],np.zeros(len(REST))],*[instant[:,j] for j in item['poles']]]
            if k not in ('B','current'):
                extra=(instant[:,model['extra']] if k=='RC' else
                       np.concatenate(x['predictions'][k+'_prefix'])-np.concatenate(x['predictions'][k+'_uniform_prefix']))
                if item['state']:
                    w=x['pre']/M/X0
                    columns.extend([extra*(1.-w),extra*w])
                else:columns.append(extra)
            X=np.column_stack(columns)
            l,h=model['slopes'][item['law']]
            qmid=(q+x['pre']/M)/2.
            eq=(q-x['pre']/M)*(l+(h-l)*qmid/X0)
            obs=np.concatenate(x['predictions'][key])
            drift=np.max(abs(obs-(x['anchor']+eq+X@alpha)))
            worst[key]=max(worst.get(key,0.),drift)
            if p>18:continue
            error=obs-truth
            gj=np.zeros(len(columns));lj=0.
            for axis,start,stop,drop in [(x['q'][1:],1,n,False),(REST[REST>=2.],n+int(np.sum(REST<2.)),len(q),True)]:
                a=error[start:stop]
                b=X[start:stop]
                if drop:a,b=a[0]-a,b[0]-b
                lj+=np.trapezoid(a*a,axis)/(axis[-1]-axis[0])
                gj+=np.trapezoid(a[:,None]*b,axis,axis=0)/(axis[-1]-axis[0])
            gradient[key]=gradient.get(key,0.)+gj/36.
            loss[key]=loss.get(key,0.)+lj/36.
    out={}
    for key,g in gradient.items():
        fit=details['fit'][key]
        beta=np.array(fit['coef'])
        active=np.ones(len(g),bool)
        if key.endswith('_unit'):active[-1]=False
        active[fit['removed']]=False
        kkt=np.where(beta>0.,np.abs(g),np.maximum(-g,0.))
        err=abs(fit['train_mse_mV2']-loss[key])
        require(worst[key]<1e-9 and err<1e-9 and kkt[active].max()<1e-9,'independent check '+key)
        out[key]=dict(max_forward_error_mV=worst[key],mse_difference_mV2=err,
                      weighted_gradient=g,max_kkt_violation=kkt[active].max())
    return out

if __name__=='__main__':
    bundle,parquet,prev=map(Path,sys.argv[1:4])
    d=replay(bundle,parquet)
    m=json.loads((bundle/'model.json').read_bytes())
    dev=json.loads((bundle/'development.json').read_bytes())
    report=dict(independence=protect_reduced(bundle,d,m),historical=compare_historical(d,prev),
                optimization=check_training(d,m,dev,parquet),receipt=sha(bundle/'receipt.json'))
    print(report['independence'],report['historical'])
    for name in ['max_forward_error_mV','mse_difference_mV2','max_kkt_violation']:
        print(name,max(item[name] for item in report['optimization'].values()))
    if len(sys.argv)==5:
        dest=Path(sys.argv[4])
        if dest.is_file():require(json.loads(dest.read_bytes())==json.loads(packed(report)),'check changed')
        else:save(dest,report)
