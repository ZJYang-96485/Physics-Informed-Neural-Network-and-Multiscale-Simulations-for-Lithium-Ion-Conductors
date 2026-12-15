from cases import *
import referencew as rw
from functools import lru_cache
from scipy.spatial import cKDTree
@lru_cache(None)
def bank():return pd.read_csv(V/'sources/EBSD_Grain_Parameter_Database.csv').query('not edge_truncated').set_index('grain')
def rotations(grains):
 return bank().loc[grains,[f'R{j}{k}' for j in range(3) for k in range(3)]].values.reshape(-1,3,3)
def prepare(row):
 i=int(row['id']);kind=row['cohort'];p=params(ratio=row['ratio'])
 if kind in ('channel','axial_channel'):
    g,m=design(i,shape=['axial','equiaxed'][i%2],texture=['mixed','aligned','random'][i%3])
    if kind=='axial_channel':g.R=g.R[:,:,[1,2,0]]
    p.update(beta=m['beta'],tau=m['tau'],law='channel',exchange=g.L_um/4)
    assert g.digest()==row['digest']
 else:
    g=base(i);g.R=rotations(list(map(int,row['draw'].split())))
    g.evidence='B';g.source='Site 5 grain orientation draws'
 return g,p
def distances(op,q):
 # Exact nearest GB patch from the rectangle distance. External dihedral edges and corners.
 pt=op.fc[op.gb];err=abs(pt-q)
 mask=(op.ax[op.gb,None]==np.arange(3))
 d=np.linalg.norm(np.maximum(err-(~mask)*op.h/2,0),axis=1).min(initial=np.inf)
 corners={}
 for f in np.where(op.ext)[0]:
    a=op.ax[f];u=np.eye(3,dtype=int)[[j for j in range(3) if j!=a]]
    center=op.fc[f]*op.n
    for sign in [[1,1],[1,-1],[-1,1],[-1,-1]]:
        node=tuple(np.rint(center+.5*np.array(sign)@u).astype(int));corners[node]=corners.get(node,0)|(1<<int(a))
 edge=corner=10.
 for node,code in corners.items():
    if code==7:corner=min(corner,np.linalg.norm(np.array(node)*op.h-q))
    if code.bit_count()<2:continue
    for j in range(3):
        both=(7^(1<<j))
        if (code&both)!=both:continue
        z=np.array(node);z[j]+=1
        if (corners.get(tuple(z),0)&both)==both:
            center=(np.array(node)+z)*op.h/2
            edge=min(edge,np.linalg.norm(np.maximum(0,abs(center-q)-np.eye(3)[j]*op.h/2)))
 return dict(GB_distance_L=d,edge_distance_L=edge,corner_distance_L=corner,cap_distance_L=min(q[0],1-q[0]))
def violations(op,f):
 wall=f['trace'][op.F]+f['q']*op.beta[op.F]/(2*op.h**2)
 z=f['trace'];qq=f['q'];gb=op.gb[op.F]
 out={};bad=[]
 # For each entity report extrema and a deterministic lexicographic first failure.
 for what,a in [('cell',f['c']),('trace',z),('wall',wall)]:
    ix=np.flatnonzero((a< -1e-7)|(a>1+1e-7))
    out[what+'_bad']=len(ix);out[what+'_excess']=float(max(0,-a.min(),a.max()-1))
    if not len(ix):continue
    for flag,t in [('first',ix[0]),('worst',ix[np.argmax(abs(a.ravel()[ix]-.5))])]:
        if what=='cell':j=int(t);face=-1;pt=op.x[j];k=-1
        elif what=='trace':face=int(t);j=int(max(op.adj[face]));k=int(np.where(op.F[j]==face)[0][0]);pt=op.fc[face]
        else:j,k=divmod(int(t),6);face=int(op.F[j,k]);pt=op.fc[face]
        bad.append(dict(entity=what,order=flag,value=a.ravel()[t],cell=j,face=face,side=k,grain=op.g[j],x=pt[0],y=pt[1],z=pt[2],contact=bool(face>=0 and op.gb[face]),exterior=bool(face>=0 and op.ext[face]),**distances(op,pt)))
 sheet=np.bincount(op.sheet.ravel(),weights=np.stack([f['sheet_q'],-f['sheet_q']],axis=1).ravel(),minlength=op.nf)
 into=np.bincount(op.F.ravel(),weights=qq.ravel(),minlength=op.nf)
 out.update(gb_res=max(abs((sheet-into)[op.gb]),default=0)/abs(qq).max(),old_res=check(op,f)['constitutive'],half_error=abs(((wall-z[op.F])*2*op.h**2-qq*op.beta[op.F])).max()/abs(qq).max(),wall_jump_J=float(abs((wall-z[op.F])[gb]).max(initial=0)))
 return out,bad
def replay(row,rule):
 g,p=prepare(row);a=[];d={};bad=[]
 for k in (2,4):
    h=refine(g,k);op=rw.system(h,h.tensors(principal(p)),p['beta'],p['tau'],rule=rule)
    f=op.steady();a.append(rw.reduced(op,f,k//2))
    z,fail=violations(op,f);d.update({f'{key}_{k*8}':val for key,val in z.items()})
    bad.extend([dict(n=k*8,**item) for item in fail])
    d.update({f'{x}_{k*8}':a[-1][x] for x in ['balance','local','constitutive','strict','low','high']})
 b=assess(*a)
 if rule=='legacy' and 'archived' in row:
    assert abs(b['fine_G']-row['archived'])<1e-9 and b['field']==row['accepted'],(row,b)
 return dict(**row,rule=rule,**b,**d,events=bad)
def execute(job):
 r,rule=job
 return timejob('orientation/'+r['key']+'_'+rule,replay,r,rule)
def historical():
 out=[]
 for _,r in old('Site5_Assignment').iterrows():
    out.append(dict(key=f"S_{r.id}_{r['mode']}_{r.seed}_{r.ratio}",id=r.id,cohort='Site5',ratio=r.ratio,mode=r['mode'],seed=r.seed,draw=r.draw,archived=r.fine_G,accepted=r.field))
 for _,r in old('Field_Qualification_Table').query("split in ['channel','axial_channel']").iterrows():
    out.append(dict(key=f'{r.split}_{r.id}',id=r.id,cohort=r.split,ratio=8.,mode=r.split,seed=r.id,digest=r.digest,archived=r.fine_G,accepted=r.field))
 return out
def reserved():
 prior=set(int(v) for row in historical() for v in row.get('draw','').split())
 avail=np.array(sorted(set(bank().index)-prior));out=[]
 rng=np.random.default_rng(35117);rng.shuffle(avail);m=0
 for j in range(12):
    for i in (9430,9548,12):
        n=len(base(i).R);draw=' '.join(map(str,avail[m:m+n]));m+=n
        for r in (1.5,8.):
            out.append(dict(key=f'hold_{j}_{i}_{r}',id=i,cohort='reserved',ratio=r,seed=30000+j,draw=draw,mode='disjoint'))
 assert m<=len(avail)
 return out
def run(name,jobs):
 rows=batch(name,execute,jobs,3)
 tab(name+'_Locations',[dict(key=a['key'],rule=a['rule'],**q) for a in rows for q in a.pop('events')]);tab(name,rows)
if __name__=='__main__':
 a=historical()
 if 'pilot' in sys.argv:
    tab('Reserved_Frames',reserved())
    run('Stencil_Pilot',[(r,rule) for rule in ['legacy','conditional','spectral','0.6','1.25','1.5','1.9'] for r in a if r['cohort']=='Site5' and r['seed']<2 and r['ratio']==8])
 else:
    rule=json.loads((L/'Rule_Lock.json').read_text())['rule']
    run('Orientation_Replay',[(r,l) for r in a+reserved() for l in ['legacy',rule]])
