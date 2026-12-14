"""Check the lowest positive direction directly. Signed displacement and energy differences refer to the original climbing image."""
from vacancy import *
def main():
 t=timer()
 z=read(F/'CI5.npz');x=z['X_A'][2]
 h=read(F/'Li_bridge_curvature.npz')
 v=h['eigenvectors'][:,1]
 e0=numbers((B/'saddle90/scf.out').read_text())['energy_eV']
 rows=[];result=[]
 for delta in [.0275,.055]:
    fs=[];es=[]
    for sign in [-1,1]:
        a=x.copy();a[0]+=sign*delta*v
        txt=run('soft'+str(int(round(1.e4*delta)))+('_p' if sign>0 else '_m'),setup(a).replace('ibrav=0','nosym=.true., ibrav=0'),limit=1800,device='cpu')
        e=numbers(txt)['energy_eV']-e0;es.append(e)
        f=np.fromstring(re.findall(r'atom +1 type +\d+ +force =([^\n]+)',txt)[-1],sep=' ')*13.605693123/.52917721
        fs.append(f@v)
        rows.append(dict(dx=v[0],dy=v[1],dz=v[2],step_A=sign*delta,delta_E_meV=e*1000,F_eV_A=f@v))
        tab('Transverse_Steps',rows)
    result.append(dict(delta_A=delta,energy_k=sum(es)/delta**2,force_k=-(fs[1]-fs[0])/(2*delta),partial_hessian_k=h['eigenvalues'][1]))
    tab('Transverse_Diagnostic',result)
 done('Transverse',t)
if __name__=='__main__':main()
