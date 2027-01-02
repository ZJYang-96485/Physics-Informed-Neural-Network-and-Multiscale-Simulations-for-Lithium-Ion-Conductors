"""24S: direct contrast calibration. One fixed model per metric. Prints JSON, never writes."""
import csv, os, json, argparse, hashlib
from itertools import combinations
from pathlib import Path
for key in ('MKL','OPENBLAS','OMP','NUMEXPR','BLIS'):
    os.environ[key+'_NUM_THREADS']='1'
import numpy as np

HEADER = 'parent,split,context,metric,coarse,fine,allowance,d50_um,d90_um,c2'
SCHEMA = HEADER + """
One scalar contrast per parent/context/metric after numerical repeats are combined.
Use fresh physical family IDs. Keep sibling crops, replicas and perturbations together.
Context identifies common loading, laws and contrast definition. Metric includes units.
Split = train or blind. For train, fill all fields. For blind, leave fine and allowance
empty to freeze predictions. Later fill both and pass --expect SHA256 from the first run.
Allowance = nonnegative numerical half-width in target units including placement effects.
d50_um,d90_um = virtual 2D section diameter quantiles. c2 = volume mean of squared
c-axis cosine against the fixed drive axis. Derive all three before the fine solve.
Use no old labels. Check parent identity and feature provenance outside this tool.
Rank compares blind parents only within the same context and metric, excluding overlapping
reference intervals. Prediction ties count as misses. No qualifying pairs means no rank claim.
"""
def check(ok,msg):
    if not ok: raise ValueError(msg)

def fit(train,y,test):
    # Residual ridge, unit penalty, unpenalized intercept, train-only standardization.
    mu=train.mean(0)
    sd=train.std(0)
    sd[sd<1e-12]=1.
    r=y-train[:,0]
    x=(train-mu)/sd
    z=(test-mu)/sd
    raw=test[:,0]
    offset=raw+r.mean()
    out={'raw':raw,'offset':offset}
    for n,key in [(1,'ridge'),(4,'geometry_ridge')]:
        if n>x.shape[1]:continue
        a=x[:,:n]
        w=np.linalg.solve(a.T@a+np.eye(n),a.T@(r-r.mean()))
        out[key]=offset+z[:,:n]@w
    return out

def archive(root):
    def table(name):
        with (root/'data'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f))
    rows=table('predictions')
    ref={(a['metric'],a['placement']):a for a in table('metrics')}
    check(len(rows)==256 and len(ref)==8,'Check 24R files')
    out={}
    for metric in sorted(set(a['metric'] for a in rows)):
        out[metric]=o={}
        key=lambda a:(a['parent'],a['history'],a['texture_or_mask'])
        grids=[sorted([a for a in rows if a['metric']==metric and a['placement']==k],key=key)
               for k in ('0','1')]
        keys=list(map(key,grids[0]))
        check(keys==list(map(key,grids[1])) and len(set(keys))==32,'Mismatched placements')
        groups=np.array([k[0] for k in keys])
        x=np.array([[float(a['raw'])] for a in grids[0]])
        ys=[]
        for d,grid in enumerate(grids):
            np.testing.assert_array_equal(x[:,0],[float(a['raw']) for a in grid])
            y=np.array([float(a['reference']) for a in grid])
            ys.append(y)
            results={k:np.empty(len(grid)) for k in ['raw','offset','ridge']}
            for parent in np.unique(groups):
                b=groups==parent
                check(b.sum()==4 and (~b).sum()==28,'Broken split')
                for k,p in fit(x[~b],y[~b],x[b]).items():results[k][b]=p
            score={}
            for k,v in results.items():
                score[k]=abs(v-y).mean()
                np.testing.assert_allclose(v,[float(a[k]) for a in grid],atol=2e-6,rtol=0)
                np.testing.assert_allclose(score[k],float(ref[metric,str(d)][k+'_mae']),atol=2e-6,rtol=0)
            o['MAE_grid'+str(d)]=score
        # No cross-fold corrected ranking. Compare raw to both references descriptively.
        counts=dict(agree_both=0,disagree_both=0,placement_flip=0,tie=0)
        for i,j in combinations(range(len(keys)),2):
            if keys[i][1:]!=keys[j][1:]:continue
            a,b,c=[float(w[i]-w[j]) for w in [x[:,0],*ys]]
            counts['tie' if 0 in (a,b,c) else 'placement_flip' if b*c<0 else
                   'agree_both' if a*b>0 else 'disagree_both']+=1
        check(sum(counts.values())==112,'Unexpected pair count')
        o['raw_pairs_no_uncertainty_filter']=counts
    return {'historical_only':out}

def forward(rows,expect=None):
    # Canonicalize order so the digest stays fixed when outcome columns are revealed.
    rows=sorted(rows,key=lambda a:(a['metric'],a['context'],a['parent']))
    check(rows,'No rows')
    split={};seen=set();states=set()
    for a in rows:
        check(list(a)==HEADER.split(',') and None not in a.values(),'Invalid schema or ragged input')
        for k,v in a.items():
            check(v==v.strip() and (v or k in ('fine','allowance')),'Missing or padded '+k)
        p=a['parent'].casefold()
        check(p.lstrip('d') not in {'48',*map(str,range(240415,240422)),*map(str,range(240700,240704))},'Historical parent')
        check(a['split'] in ('train','blind') and split.setdefault(p,a['split'])==a['split'],'Family crossed split')
        key=p,a['context'],a['metric']
        check(key not in seen,'Repeated family/context/metric')
        seen.add(key)
        known=bool(a['fine'])
        check(known==bool(a['allowance']),'Incomplete outcome')
        if a['split']=='blind': states.add(known)
        else: check(known,'Train label required')
        for k in HEADER.split(',')[4:]:
            if a[k]:check(np.isfinite(float(a[k])),'Nonfinite '+k)
        check(0<float(a['d50_um'])<=float(a['d90_um']) and 0<=float(a['c2'])<=1,'Invalid geometry')
        if known:check(float(a['allowance'])>=0,'Negative allowance')
    check(len(states)==1,'Provide all blind labels or none')
    labeled=states.pop()
    panel={};predictions=[]
    for metric in sorted(set(a['metric'] for a in rows)):
        tr,te=[[a for a in rows if a['metric']==metric and a['split']==s] for s in ('train','blind')]
        check(len({a['parent'].casefold() for a in tr})>=2 and te,'Need two training families and a blind family per metric')
        def features(b):
            return np.array([[float(a[k]) for k in ['coarse','d50_um','d90_um','c2']] for a in b])
        pred=fit(features(tr),np.array([float(a['fine']) for a in tr]),features(te))
        for i,a in enumerate(te):
            predictions.append(dict(metric=metric,parent=a['parent'],context=a['context'],**{k:v[i] for k,v in pred.items()}))
        panel[metric]=te,pred
    frozen=[{k:v for k,v in a.items() if a['split']=='train' or k not in ('fine','allowance')} for a in rows]
    digest=hashlib.sha256(json.dumps([frozen,predictions],sort_keys=True,allow_nan=False).encode()).hexdigest()
    if expect is not None:check(digest==expect,'Lock mismatch: rows, configuration or predictions changed')
    out=dict(lock_sha256=digest,predictions=predictions)
    if not labeled:return out
    out['lock_checked']=expect is not None
    out['scores']={}
    for metric,(te,pred) in panel.items():
        y,u=[np.array([float(a[k]) for a in te]) for k in ('fine','allowance')]
        ps=np.array([a['parent'].casefold() for a in te])
        pairs=[(i,j) for i,j in combinations(range(len(te)),2) if te[i]['context']==te[j]['context']]
        good=[(i,j) for i,j in pairs if abs(y[i]-y[j])>u[i]+u[j]]
        sc=dict(eligible_pairs=len(good),unresolved_pairs=len(pairs)-len(good))
        for k,v in pred.items():
            err=abs(v-y)
            mae={p:err[ps==p].mean() for p in np.unique(ps)}
            wins=sum(bool((v[i]-v[j])*(y[i]-y[j])>0) for i,j in good)
            sc[k]=dict(parent_mae=mae,macro_mae=np.mean(list(mae.values())),worst_row=err.max(),pairs_correct=wins)
        out['scores'][metric]=sc
    return out

def test():
    rows=[dict(zip(HEADER.split(','),[p,'train' if i<3 else 'blind','A','demo',str(i),str(i+1),'.1','.36','.68','.4']))
          for i,p in enumerate('abcdef')]
    masked=[a if i<3 else dict(a,fine='',allowance='') for i,a in enumerate(rows)]
    lock=forward(masked)['lock_sha256']
    o=forward(rows,lock)['scores']['demo']
    check(o['offset']['macro_mae']==0 and o['raw']['pairs_correct']==3,'Scoring failure')
    a=[*rows[:-1],dict(rows[-1],fine='1234',allowance='2000')]
    check(forward(a,lock)['scores']['demo']['unresolved_pairs']==2,'Uncertainty filtering failed')
    for bad in [rows+[rows[0]],rows+[dict(rows[0],context='B',split='blind')],rows+[dict(rows[0],parent='D48')],
                [*rows[:-1],dict(rows[-1],coarse='12')]]:
        try:forward(bad,lock)
        except ValueError:continue
        raise ValueError('Invalid challenge accepted')
    return {'self_test':'PASS'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    m=p.add_mutually_exclusive_group(required=True)
    m.add_argument('--self-test',action='store_true')
    m.add_argument('--schema',action='store_true')
    m.add_argument('--r',type=Path)
    m.add_argument('--csv',type=Path)
    p.add_argument('--expect',help='Prediction digest printed before labels were opened')
    args=p.parse_args()
    if args.expect and not args.csv:p.error('--expect requires --csv')
    if args.schema:print(SCHEMA)
    else:
        if args.csv:
            with args.csv.open(encoding='utf-8-sig',newline='') as f:
                reader=csv.DictReader(f)
                check(reader.fieldnames==HEADER.split(','),'Unexpected CSV header')
                result=forward(list(reader),args.expect)
        else:result=test() if args.self_test else archive(args.r)
        print(json.dumps(result,sort_keys=True,allow_nan=False))
