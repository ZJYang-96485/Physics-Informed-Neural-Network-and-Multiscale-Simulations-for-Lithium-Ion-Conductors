"""Independent scalar check and nominal sign localization. No physical intervals inferred."""
from cases import *
from src.cathode_transport.design.delta import finite_volume
def solve(i,n,b):
 g=base(i);p=params(beta=b)
 a=finite_volume(refine(g,n//8),g.tensors(principal(p)),b,p['tau'])
 return dict(id=i,n=n,beta=b,**a,valid=bool(a['low']>=-1e-7 and a['high']<=1+1e-7 and a['residual']<1e-7 and a['imbalance']<1e-7))
def run():
 t=timer();rows=[];brackets=[]
 for n in [32,64,96,128]:
    def gap(b):
        values=[]
        for i in [9430,9548]:
            r=timejob(f'switch/s{n}_{i}_{b:.9f}',solve,i,n,b,need=7 if n>96 else 4)
            assert r['valid'];values.append(r['G']);rows.append(r)
        return values[0]-values[1]
    grid=[0.,.005,.01,.015,.02,.03,.04,.05,.06,.12,.18] if n<=96 else [0.,.005,.01,.015,.02,.04,.06,.18]
    diffs=np.array([gap(b) for b in grid])
    brackets_0=np.where(diffs[1:]*diffs[:-1]<0)[0]
    for k in brackets_0:
        lo,hi=grid[k:k+2];a=diffs[k];b=diffs[k+1]
        for _ in range(3):
            mid=(lo+hi)/2;d=gap(mid)
            if a*d<=0:hi=mid;b=d
            else:lo=mid;a=d
        brackets.append(dict(n=n,lo=lo,hi=hi,lo_gap=a,hi_gap=b,linear=lo-a*(hi-lo)/(b-a),monotone=np.all(np.diff(diffs)>0)))
    tab('Independent_Switch',rows);tab('Nominal_Crossing',brackets)
    print(n,brackets[-1:] if brackets else 'no crossing',flush=True)
 done('Switch',t,n=len(rows),workers=sum(a['cpu_s'] for a in rows))
if __name__=='__main__':run()
