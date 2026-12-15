"""Continuous sensitivity check. Independent synthetic x, Rn and ks using the same particle."""
from inversew import *
from scipy.interpolate import RegularGridInterpolator
from scipy.stats import qmc
def run():
 t=timer()
 ref=job((.052,1.08,.004,2));fresh=job((.052,1.08,.004,3))
 assert ref['valid'] and fresh['valid']
 a=df('Inverse_Runs').query('k==2 and valid').sort_values(['beta','Bi','tau'])
 axes=[np.sort(a[k].unique()) for k in ['beta','Bi','tau']]+[scales]
 values=np.array([job((r.beta,r.Bi,r.tau,2))['observations'] for r in a.itertuples()]).reshape(*(len(k) for k in axes),7,5)
 interp=RegularGridInterpolator(axes,values)
 check=interp([[.052,1.08,.004,1.]])[0]
 noise=np.array([.005,.01,.01,.01,.01])
 # Independent uniforms in the original 4D coordinates and log-uniform external length.
 points=qmc.Sobol(5,scramble=True,seed=49218).random_base2(17)
 lo=np.array([k[0] for k in axes]);hi=np.array([k[-1] for k in axes])
 x=lo+points[:,:4]*(hi-lo)
 ll=np.exp((points[:,4]-.5)*.2);beta,bi,tau,clock=x.T
 dd=ll**2*clock
 val=np.stack([beta,bi,tau,clock,ll,dd,(beta/.052)*ll/dd,(bi/1.08)*dd/ll,(tau/.004)*dd*ll],1)
 cols=['beta','Bi','tau','clock','length','D0','Rn','ks','P']
 dat=np.concatenate([interp(y) for y in np.array_split(x,32)])
 out=[];cor=[];samples=[];rng=np.random.default_rng(81238)
 for rep in range(12):
    err=rng.normal(size=(7,5))*noise
    for mesh,h in [(16,ref),(24,fresh)]:
        obs=np.array(h['observations'])[5]+err
        delta=((dat-obs)/noise)**2;loss=delta.sum(axis=(1,2));inv=delta[:,:,0].sum(axis=1)
        for key,pen in [('inventory',inv),('profile',loss),('profile+clock',loss+(np.log(clock)/.05)**2),('profile+Bi',loss+(np.log(bi/1.08)/.05)**2),('profile+beta',loss+(np.log(beta/.052)/.05)**2)]:
            w=np.exp(-.5*(pen-pen.min()));w/=w.sum()
            mean=w@val;u=val-mean;cov=(u*w[:,None]).T@u;sd=np.sqrt(cov.diagonal());rho=cov/np.outer(sd,sd)
            out.append(dict(mesh=mesh,rep=rep,mode=key,ess=1/(w@w),beta_Bi=rho[0,1],Rn_ks=rho[6,7],Bi_clock=rho[1,3],D0_L=rho[5,4],min_loss=pen.min(),**{k+'_mean':v for k,v in zip(cols,mean)},**{k+'_sd':v for k,v in zip(cols,sd)}))
            if rep==0:
                for i in range(len(cols)):
                    for j in range(i):cor.append(dict(mesh=mesh,mode=key,a=cols[i],b=cols[j],rho=rho[i,j]))
                if key in ['inventory','profile']:
                    ids=np.where(pen<=pen.min()+4)[0];samples.extend([dict(mesh=mesh,mode=key,delta=pen[i]-pen.min(),**dict(zip(cols,val[i]))) for i in ids])
 tab('Continuous_Nuisance',out);tab('Scale_Correlation',cor);tab('Confounded_Examples',samples)
 z=pd.DataFrame(out)
 for k,m in zip(cols,[.052,1.08,.004,1,1,1,1,1,1]):z[k+'_error']=abs(z[k+'_mean']-m)
 tab('Nuisance_Summary',z.groupby(['mode','mesh']).median(numeric_only=True).reset_index())
 done('Nuisance',t,samples=len(x),extra_forward_cpu=ref['cpu_s']+fresh['cpu_s'],interpolation_error=float(np.max(abs(check-np.array(ref['observations'])[5]))),step_grid_error=float(np.max(abs(np.array(fresh['observations'])[5]-np.array(ref['observations'])[5]))))
if __name__=='__main__':run()
