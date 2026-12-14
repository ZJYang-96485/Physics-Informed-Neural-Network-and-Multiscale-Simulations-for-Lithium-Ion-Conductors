"""Directional stability of the actual displaced Li. No attempt frequency from a partial Hessian."""
from vacancy import *
def main():
 t=timer()
 stage=json.loads((L/'Band_Frozen.json').read_text())['selected'];z=read(F/(stage+'.npz'))
 x=read(F/'vacancy.npz')['initial_A'];b=z['X_A'][z['E_eV'].argmax()]
 delta=.055;rows=[];results=[]
 for name,X,ref in [('bridge',b,'saddle90'),('site',x,'site_standard')]:
    e0=numbers((B/ref/'scf.out').read_text())['energy_eV']
    H=np.zeros((3,3));diag=[]
    for j in [1,2,0]:
        d=np.eye(3)[j];E=[];force=[]
        for sign in [-1,1]:
            p=X.copy();p[0]+=sign*delta*d
            lab=f'curv_{name}_{j}_'+('plus' if sign>0 else 'minus')
            s=setup(p).replace('ibrav=0','nosym=.true., ibrav=0')
            txt=run(lab,s,limit=1800,device='cpu')
            u=numbers(txt)
            f=np.fromstring(re.findall(r'atom +1 type +\d+ +force =([^\n]+)',txt)[-1],sep=' ')*13.605693123/.52917721
            de=u['energy_eV']-e0;E.append(de);force.append(f)
            rows.append(dict(site=name,axis=j,sign=sign,step_A=sign*delta,delta_eV=de,fx=f[0],fy=f[1],fz=f[2],name=lab))
            tab('Li_Displacements',rows)
        H[:,j]=-(force[1]-force[0])/(2*delta)
        diag.append((j,sum(E)/delta**2))
    K=(H+H.T)*.5;w,Q=np.linalg.eigh(K)
    np.savez_compressed(F/f'Li_{name}_curvature.npz',K=K,raw=H,eigenvectors=Q,eigenvalues=w)
    for j,k in sorted(diag):
        results.append(dict(site=name,axis=j,energy_k=k,force_k=H[j,j],mixed_asymmetry=abs(H-H.T).max(),eig_min=w[0],eig_mid=w[1],eig_max=w[2],n_negative=int(sum(w<0))))
    tab('Frozen_Host_Curvature',results)
 done('Curvature',t)
if __name__=='__main__':main()
