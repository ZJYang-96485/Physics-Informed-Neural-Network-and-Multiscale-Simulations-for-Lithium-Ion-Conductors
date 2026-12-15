"""New parent families. Only coarse information is computed during screening."""
from matchedw import *
def group(i):
 a,b=siblings(i,allfast=False)
 if np.random.default_rng(77000+i).integers(2):a,b=b,a
 return a,b
def one(g,p):
 op=op_for(g,p);f=op.steady();m=metrics(op,f);v=descriptors(op)
 return dict(g=f['G'],area=v['gbx'],bulk=v['fast_x'],harm=v['harmonic'],total=v['boundary'],size=v['size_um'],cv=v['cv'],turn=v['turn'],spread=m['sd'],flux=m['flux_cv'],sheet=m['sheet_L1'],hot=m['hot_share'],low=m['low_share'],incident=m['gb_incident'],coarse_ok=rw.check(op,f)['strict'],hash=g.digest())
def feat(i,beta):
 a,b=group(i);p=params(beta=beta)
 ra,rb=one(a,p),one(b,p)
 d={k:ra[k]-rb[k] for k in ra if k not in ['coarse_ok','hash']}
 return dict(id=i,beta=beta,**d,ga=ra['g'],gb=rb['g'],axa=ra['area'],axb=rb['area'],meanG=(ra['g']+rb['g'])/2,hashA=ra['hash'],hashB=rb['hash'],valid=ra['coarse_ok'] and rb['coarse_ok'])
def plan():
 path=D/'Split_W.csv'
 if path.exists():return df('Split_W')
 t=timer();seen=set()
 for i in [9430,9548,12,32,34]:seen.add((base(i).labels>=0).tobytes())
 for p in (F/'parents').glob('*.npz'):seen.add((read(p)['labels']>=0).tobytes())
 rng=np.random.default_rng(61209);rows=[]
 for i in range(60000,66000):
    a,b=group(i);mask=(a.labels>=0).tobytes()
    if mask in seen or (a.labels<0).sum()<106 or np.array_equal(a.labels,b.labels):continue
    seen.add(mask);pool=len(rows)%4;num=len(rows)//4
    split='train' if num<16 else 'cal' if num<28 else 'pool' if num<52 else 'test'
    rows.append(dict(id=i,pool=pool,split=split,beta=[.015,.035,.06,.12][pool],support=hashlib.sha256(mask).hexdigest()))
    if len(rows)==256:break
 assert len(rows)==256
 tab('Split_W',rows);done('Split',t,parents=len(rows),split_hash=sha256(path))
 return pd.DataFrame(rows)
def label_pair(i,beta):
 a,b=group(i);p=params(beta=beta);u=caps(a,p);v=caps(b,p)
 s=u['fine_G']-v['fine_G'];e=abs(u['fine_G']-u['coarse_G'])+abs(v['fine_G']-v['coarse_G'])
 return dict(id=i,true_gap=s,movement=e,eligible=u['field'] and v['field'],resolved=abs(s)>e,**{'a_'+k:w for k,w in u.items()},**{'b_'+k:w for k,w in v.items()})
def refine_one(x):
 i,beta=x
 return timejob('labels/'+str(i),label_pair,i,beta)
def start():
 t=timer();q=plan()
 rows=[]
 for r in q.itertuples():
    a=timejob('features/'+str(r.id),feat,r.id,r.beta)
    rows.append(a)
 x=q.merge(pd.DataFrame(rows),on=['id','beta'],validate='1:1');assert len(x)==256
 tab('Screen_W',x)
 assert x.hashA.nunique()==x.hashB.nunique()==256 and not set(x.hashA)&set(x.hashB)
 if not (L/'Screen.json').exists():done('Screen',t,unique=x.support.nunique(),valid=int(x.valid.sum()),sha=sha256(D/'Screen_W.csv'))
if __name__=='__main__':start()
