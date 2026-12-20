"""Issue coarse-only gap forecasts and score the 900 s held-out endpoints.

Usage (from the kit)
  python -B prospective.py issue roster.csv Forecasts.csv locked
  python -B prospective.py score locked References900.csv scored
The caller must record the issued digest outside the issue folder before fine
solutions. File checks detect changed content. They do not prove chronology.
Only the binary-wall panel goes here. See README.md for reference schema.
"""
import hashlib, json, sys
from pathlib import Path
from datetime import datetime, timezone
from itertools import product
import numpy as np
import pandas as pd
from lag_model import predict

ROOT=Path(__file__).resolve().parent
FROZEN=ROOT/'tables/frozen.json'
PIN='c491bee6d1965aae2828264184e8fd64696ff6c7e5e8ff1d50c4fafb36fb5bc0'
COHORTS=['core','repeat']
HISTORY=['Rb','M']
TIMES=[100,144,800,850,900]
KEYS=['parent','hist','texture','form','t']
IN=KEYS+['n','dt','v0','v1','v2','ext_lag']
ID=['cohort']+KEYS
TRUTH=['high','low','half']
ARMS=['Rb','Ro','Fb','Fo'] # within one history. Uppercase texture, lowercase wall.
MODELS=['physics','slope','ridge']
PAIRS=[('physics','slope'),('slope','ridge'),('physics','ridge')]

def need(ok,msg):
    if not ok:
        raise ValueError(msg)

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def write(d,f):
    d.to_csv(f,index=False,lineterminator='\n',mode='x')

def read(f):
    return pd.read_csv(f, float_precision='round_trip')

def issue(roster,forecast,folder):
    need(digest(FROZEN)==PIN,'Wrong frozen model')
    need(digest(ROOT/'lag_model.py')=='f29646958275797e043b3ffac297cac4907c0e28ac70c1372ae0e3653038cc92','Wrong model code')
    r=read(roster)[['cohort','parent']].copy()
    need(r.parent.is_unique and not r.isna().any().any(),'Parent clash or missing ID')
    need(r.parent.str.fullmatch(r'D[1-9][0-9]+').all() and (r.parent.str[1:].astype(int)>32).all(),'Check unseen parent IDs')
    need(r.groupby('cohort').size().to_dict() in ({'core':6},{'core':6,'repeat':6}),'Expected 6 core parents, optional 6 repeat')
    d=read(forecast)[IN].copy()
    expected=set(product(r.parent,HISTORY,['R','F'],['b','o'],TIMES))
    need(len(d)==len(expected) and set(map(tuple,d[KEYS].to_numpy()))==expected,'Missing, extra or duplicate forecast keys')
    need(d.n.eq(32).all() and d.dt.eq(5).all(),'Need 32^3 forecasts at nominal dt=5 s')
    for _,g in d.groupby(['parent','texture']):
        v=g[['v0','v1','v2']].to_numpy(float)
        need(np.allclose(v,v[0],rtol=0,atol=1e-10) and np.allclose(v.sum(1),2.125,rtol=0,atol=1e-8),'Check geometry features')
    d=d.merge(r,on='parent',validate='many_to_one')
    for k,v in predict(d,json.loads(FROZEN.read_bytes())).items():
        need(np.isfinite(v).all(),'Nonfinite prediction')
        d[k]=v
    folder.mkdir(parents=True,exist_ok=False)
    d=d.sort_values(ID)
    write(d,folder/'issued.csv')
    x=d.loc[d.t==900,ID].copy()
    x['admitted']=0
    for k in TRUTH:x[k]=np.nan
    write(x,folder/'reference_template.csv')
    meta=dict(utc=datetime.now(timezone.utc).isoformat(),n=len(d),model=digest(FROZEN),
              roster=digest(roster),source=digest(forecast),inference=digest(ROOT/'lag_model.py'),
              script=digest(Path(__file__)),predictions=digest(folder/'issued.csv'))
    (folder/'seal.json').write_bytes((json.dumps(meta,indent=2)+'\n').encode())
    print('FORECAST SEAL',digest(folder/'seal.json'),len(d),'rows')

def endpoints(folder,refs):
    meta=json.loads((folder/'seal.json').read_bytes())
    need(meta['script']==digest(Path(__file__)) and meta['model']==PIN and meta['predictions']==digest(folder/'issued.csv'),'Seal mismatch')
    d=read(folder/'issued.csv')
    x=d.loc[d.t==900,ID+MODELS]
    y=read(refs)[ID+['admitted']+TRUTH]
    v=x.merge(y,how='outer',on=ID,validate='one_to_one',indicator=True)
    need(v['_merge'].eq('both').all(),'Use every template key exactly once')
    need(v.admitted.isin([0,1]).all(),'Use admitted = 0 or 1')
    need(np.isfinite(v.loc[v.admitted==1,TRUTH].to_numpy(float)).all(),'Missing admitted value')
    v['arm']=v.texture+v.form
    return v

def contrasts(g):
    a=g.set_index('arm').loc[ARMS]
    rad=(a.high-a.low).abs()+(a.half-a.low).abs()
    weights={k:np.eye(4)[i] for i,k in enumerate(ARMS)}
    weights.update(TB=[-1,0,1,0],TO=[0,-1,0,1],wall_R=[-1,1,0,0],
                   wall_F=[0,0,-1,1],interaction=[1,-1,-1,1])
    for name,w in weights.items():
        z={k:float(np.dot(w,a[k])) for k in TRUTH+MODELS}
        z['radius']=float(np.dot(np.abs(w),rad))
        z['resolved_sign']=int(np.sign(z['high'])) if abs(z['high'])>z['radius'] else 0
        z['kind']='level' if name in ARMS else name
        z['effect']=name
        yield z

def score(folder,refs,out):
    v=endpoints(folder,refs)
    rows=[]; admission=[]; summaries=[]
    for (c,h,p),g in v.groupby(['cohort','hist','parent']):
        ok=g.admitted.eq(1).all()
        tag=dict(cohort=c,hist=h,parent=p)
        admission.append(dict(**tag,admitted=int(g.admitted.sum()),quartet=bool(ok)))
        if ok:rows.extend(dict(**tag,**a) for a in contrasts(g))
    out.mkdir(parents=True,exist_ok=False)
    write(pd.DataFrame(admission),out/'coverage.csv')
    d=pd.DataFrame(rows,columns=['cohort','hist','parent','kind','effect']+TRUTH+MODELS+['radius','resolved_sign'])
    write(d,out/'effects.csv')
    for c,h,kind,(base,new) in product(sorted(v.cohort.unique()),HISTORY,['level','interaction'],PAIRS):
        t=d.loc[(d.cohort==c)&(d['hist']==h)&(d.kind==kind)].copy()
        tag=dict(cohort=c,hist=h,kind=kind,baseline=base,challenger=new,parents=t.parent.nunique())
        if t.empty:
            summaries.append(dict(**tag,status='incomplete'))
            continue
        def gain(y):
            return abs(t[base]-y)-abs(t[new]-y)
        t['gain']=gain(t.high)
        t['floor']=np.minimum(gain(t.high-t.radius),gain(t.high+t.radius))
        by=t.groupby('parent')[['gain','floor']].mean()
        nwin=int((by.gain>0).sum())
        complete=len(by)==6
        passed=bool(by.gain.mean()>0 and nwin>=5 and by.floor.mean()>0)
        resolved=t.resolved_sign!=0
        wrong=lambda k:int(((np.sign(t[k])!=t.resolved_sign)&resolved).sum())
        summaries.append(dict(**tag,status=('pass' if passed else 'fail') if complete else 'incomplete',
              parent_wins=nwin,base_mae=abs(t[base]-t.high).mean(),new_mae=abs(t[new]-t.high).mean(),
              bias=(t[new]-t.high).mean(),gain=by.gain.mean(),gain_floor=by.floor.mean(),
              gain_lower=gain(t.low).mean(),gain_half=gain(t.half).mean(),
              resolved=int(resolved.sum()),base_wrong_sign=wrong(base),new_wrong_sign=wrong(new)))
    s=pd.DataFrame(summaries)
    write(s,out/'by_history.csv')
    def combine(a):
        return 'incomplete' if 'incomplete' in set(a) else ('pass' if set(a)=={'pass'} else 'fail')
    z=s.groupby(['cohort','kind','baseline','challenger'],as_index=False).status.agg(combine)
    write(z,out/'both_histories.csv')
    (out/'score_inputs.json').write_bytes((json.dumps(dict(seal=digest(folder/'seal.json'),references=digest(refs)),indent=2)+'\n').encode())
    print(z.to_string(index=False))

if __name__=='__main__':
    if len(sys.argv)!=5 or sys.argv[1] not in ('issue','score'):
        raise SystemExit(__doc__)
    (issue if sys.argv[1]=='issue' else score)(*map(Path,sys.argv[2:]))
