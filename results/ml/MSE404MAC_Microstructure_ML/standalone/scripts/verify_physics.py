"""Archive check only. Replay two archived FEM settings and check the fitted equations
against held-out values. Outputs are entirely local to this figure package.
"""
from pathlib import Path
import json,hashlib,sys
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from scipy.linalg import cho_factor,cho_solve
R=Path(__file__).resolve().parents[1]
D=R/'data'
root=R.parents[3]
sys.path.insert(0,str(root))
from src.cathode_transport.archive import I,H,legacy,sha256
from src.cathode_transport.continuum import prepare,assembly
from src.cathode_transport.evaluation import rows,FINAL
src=I/'runs/paired/331100.json'
cases=json.loads(src.read_text())
T=pd.read_csv(R.parent/'data/test_predictions.csv').set_index('id')
prov=json.loads((R.parent/'data/provenance.json').read_text())
for p,h in prov['source_sha256'].items():
    assert sha256(root/p)==h,p
extras=[src,H/'solvers/tensor_fem.py',H/'scripts/descriptors.py',H/'scripts/multiscale.py']
diag={'sha256':{p.relative_to(root).as_posix():sha256(p) for p in extras}}
demo=[s for s in cases if s['axis']==0]
pd.DataFrame([dict(id=s['id'],architecture=s['architecture'],regime=s['regime'],**{k:a[k] for k in
    ('order','subdivision','F','dofs','free_residual_absolute','flux_balance','energy_balance','boundary_dissipation_fraction')})
    for s in demo for a in s['levels']]).to_csv(D/'fem_levels.csv',index=False)
for s in demo:
    if s['regime']!='bulk' or s['architecture']=='mixed':continue
    arch=s['architecture']
    g,K,f=prepare(s)
    assert f['physical_sha256']==T.loc[s['id']].physical_sha256
    assert (s['levels'][-1]['order'],s['levels'][-1]['subdivision'])==(3,1)
    mesh=assembly(g.labels,K,0,0,3,1)
    c=np.zeros(mesh.total_dofs)
    lo,hi=[mesh.boundary(0,i) for i in [0,1]]
    c[hi]=1
    c,stats=mesh.solve_linear(c,np.r_[lo,hi],method='jacobi_cg')
    rr=mesh.A@c
    flux=(rr[hi].sum()-rr[lo].sum())/2
    assert stats['free_residual_absolute']<1e-9 and abs(flux-T.loc[s['id']].reference)<1e-10
    assert abs(rr[hi].sum()+rr[lo].sum())<flux*1e-8 and abs(c@rr-flux)<flux*1e-8
    diag[arch]=dict(id=s['id'],terminal_flux=flux,energy=c@rr,**stats)
    # Complete Q3 coefficient data for the layer containing z/L = 0.5.
    which=mesh.cells[:,2]==4
    nodes=c[mesh.loc[which]]
    assert np.array_equal(mesh.bits,np.indices((4,4,4)).reshape(3,-1).T)
    np.savez_compressed(D/(arch+'_plane.npz'),cells=mesh.cells[which],labels=mesh.cell_ids[which],
        K=K,coeff=nodes.reshape(-1,4,4,4))
    print(arch,flux,stats)
d=rows()
train=d[d.qualified & (d.partition.eq('anchor')|d.partition.str.startswith('pool_'))]
cal=d[d.qualified&d.partition.eq('calibration')]
te=d[d.qualified&d.partition.isin(FINAL)].set_index('id').loc[T.index]
assert list(map(len,[train,cal,te]))==[1080,213,574]
h=legacy('learning_h')
cols=list(h.GEOM+h.THETA)
assert len(cols)==25
X=train[cols].to_numpy()
ctr=np.median(X,axis=0)
sd=np.std(X,axis=0)
def std(df):return (df[cols].to_numpy()-ctr)/np.where(sd>1e-9,sd,1)
X=std(train)
def inputs(v):
    P=np.clip(v.prospective_prior.to_numpy(),1e-11,v.F_upper.to_numpy())
    return P,np.log10(np.maximum(v.F_low.to_numpy(),1e-11)/P)
P,l=inputs(train)
u=np.log10(train.F.to_numpy()/P)-l
t=l-l.mean()
slope=t@(u-u.mean())/(t@t+.30)
a=u.mean()-slope*l.mean()
rho=np.clip(1+slope,.15,2.4)
def base(v):
    P,l=inputs(v)
    return np.clip(P*10**np.clip(a+rho*l,-8,6),1e-10,v.F_upper.to_numpy())
res=np.log10(train.F.to_numpy()/base(train))
amp=max(1.35*res.std(),.025)
noise=np.maximum(.009,train.mesh_delta.to_numpy()/train.F.to_numpy()/np.log(10))
def kernel(Z):
    r=np.sqrt(3*(cdist(Z[:,:19],X[:,:19],'sqeuclidean')/19+cdist(Z[:,19:],X[:,19:],'sqeuclidean')/6))/2.5
    return amp**2*(1+r)*np.exp(-r)
L=cho_factor(kernel(X)+np.diag(noise**2+1e-10))
alpha=cho_solve(L,res-res.mean())
def infer(v):
    k=kernel(std(v))
    mu=np.log10(base(v))+res.mean()+k@alpha
    sig=np.sqrt(np.maximum(amp**2-(k*cho_solve(L,k.T).T).sum(axis=1),0)+.012**2)
    return mu,sig
mu,sig=infer(cal)
q=(np.abs(np.log10(cal.F)-mu)/sig).groupby(cal.parent).max().max()
mu,sig=infer(te)
bound=lambda x:np.minimum(10**np.clip(x,-11,8),te.F_upper.to_numpy())
check={name:float(np.abs(bound(arr)-T[name].to_numpy()).max()) for name,arr in
       [('assisted',mu),('lower',mu-q*sig),('upper',mu+q*sig)]}
assert max(check.values())<1e-9
out=te[['parent','partition']].copy()
out['prior']=inputs(te)[0];out['coarse']=te.F_low
out['scaled']=base(te);out['assisted']=bound(mu)
out['upper_bound']=te.F_upper
out['sigma']=sig;out['log_mu']=mu
out.to_csv(D/'corrections.csv',float_format='%.16g')
err=np.log10(out[['prior','coarse','scaled','assisted']].div(te.F,axis=0)).abs().groupby(te.parent).mean()
rng=np.random.default_rng(404)
boot=err.values[rng.integers(0,len(err),(10000,len(err)))].mean(axis=1)
gains=boot[:,:3]-boot[:,3:4]
diag.update(a=float(a),rho=float(rho),offset=float(res.mean()),amp=float(amp),noise_range=[noise.min(),noise.max()],
    q=float(q),max_abs_errors=check,mae=err.mean().to_dict(),case_counts=[len(train),len(cal),len(te)],
    feature_order=cols,seed=404,gain_vs_assisted_95=np.quantile(gains,[.025,.975],axis=0).tolist(),
    better_than_scaled=int((err.assisted<err.scaled).sum()),n_upper_clipped=int((10**mu>te.F_upper).sum()))
print({k:v for k,v in diag.items() if k not in ['sha256','feature_order']})
(D/'audit.json').write_text(json.dumps(diag,indent=2)+'\n',encoding='utf8')
