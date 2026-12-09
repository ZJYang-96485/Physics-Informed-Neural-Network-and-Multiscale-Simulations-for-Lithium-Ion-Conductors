"""Exact Matérn regression of log10 normalized transport residuals around Hill."""
from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize
from scipy.spatial.distance import cdist

FIELDS = ("F_baseline_Hill","F_upper","F_reuss","log_aniso","gb_faces_L","gb_normal_beta",
          "grain_count","grain_aspect","project_variance","offdiag_norm","adjacent_alignment",
          "orientation_S2","grain_S2","crack_normal_area","bottleneck_plane")
NAMES = ("log_Hill","log_Voigt_Reuss","log_intrinsic_ratio","log_interface_exposure",
         "log_grain_count","log_aspect","sqrt_project_variance","tensor_cross_norm",
         "adjacent_alignment","orientation_S2","grain_S2","crack_impedance","solid_bottleneck")

def transform(frame):
    x = [np.asarray(frame[n],float) for n in FIELDS]
    hill,upper,reuss,aniso,faces,beta,count,aspect,var,off,adj,ori,grain,crack,bottle = x
    return np.column_stack([np.log10(hill.clip(1e-6)),np.log10(upper.clip(1e-6)/reuss.clip(1e-6)),aniso,
                            np.log1p(10*np.maximum(0,faces*beta)),np.log1p(count),np.log(aspect.clip(1)),
                            np.sqrt(var.clip(0)),off,adj,ori,grain,np.log1p(10*crack.clip(0)),1-bottle])

def matern(v2):
    r = np.sqrt(3*np.maximum(v2,0))
    return (1+r)*np.exp(-r)

@dataclass
class HillGP:
    mode: str
    gate: bool
    center: np.ndarray
    scale: np.ndarray
    x: np.ndarray
    y: np.ndarray
    measurement: np.ndarray
    ell: np.ndarray
    amplitude: float
    noise: float
    domain_cut: float
    families: tuple
    optimizer: dict
    quantile: float = 1.645

    @classmethod
    def fit(cls, x, y, measurement, parent, family, mode="ard", gate=True):
        x,y=np.asarray(x,float),np.asarray(y,float)
        mesh=np.maximum(np.asarray(measurement,float),.001)
        if x.ndim!=2 or not np.isfinite(x).all() or not np.isfinite(y).all() or not np.isfinite(mesh).all():
            raise ValueError("Finite fitted features, residuals and mesh uncertainties are required")
        center=x.mean(0)
        scale=np.maximum(x.std(0),.02)
        z=(x-center)/scale
        n,d=z.shape
        diff=(z[:,None,:]-z[None,:,:])**2
        p=d if mode=="ard" else 1
        family=tuple(sorted(set(map(str,family))))
        same=np.asarray(parent)[:,None]==np.asarray(parent)[None,:]
        distance=np.sqrt(diff.mean(-1))
        distance[same]=np.inf
        cut=max(float(np.quantile(distance.min(1),.9)),.10)
        diag=np.diag_indices(n)
        def objective(theta):
            amp,nug=np.exp(theta[:2])
            ell=np.exp(theta[2:])
            weighted=diff/ell**2
            d2=weighted.sum(-1)
            r=np.sqrt(3*np.maximum(d2,0))
            expo=np.exp(-r)
            K=amp**2*(1+r)*expo
            H=K.copy()
            H[diag]+=nug**2+mesh**2
            ch=cho_factor(H,check_finite=False)
            alpha=cho_solve(ch,y,check_finite=False)
            inverse=cho_solve(ch,np.eye(n),check_finite=False)-np.outer(alpha,alpha)
            center_ell=np.log(np.sqrt(d))
            log_prior=.5*np.sum(((theta[2:]-center_ell)/.9)**2)
            cost=.5*y@alpha+np.log(np.diag(ch[0])).sum()+log_prior
            derivative_ell=1.5*amp**2*inverse*expo
            if p==1:
                lp=np.array([np.sum(derivative_ell*d2)])
            else:
                lp=np.einsum("ij,ijk->k",derivative_ell,weighted)
            grad=np.r_[np.sum(inverse*K),nug**2*np.trace(inverse),lp+(theta[2:]-center_ell)/.9**2]
            return cost,grad
        origin=np.log([.08,.025]+[np.sqrt(d)]*p)
        opt=minimize(objective,origin,jac=True,method="L-BFGS-B",
                     bounds=[(-5.8,-.3),(-6.9,-1.4)]+[(-.7,3.8)]*p,options={"maxiter":125,"ftol":1e-9})
        a,b,*ell=np.exp(opt.x)
        return cls(mode,gate,center,scale,z,y,mesh,np.asarray(ell),a,b,cut,family,
                   dict(converged=bool(opt.success),reason=str(opt.message),steps=int(opt.nit),objective=float(opt.fun)))

    def residual(self,x,family=None):
        z=(np.asarray(x)-self.center)/self.scale
        if not np.isfinite(z).all():
            raise ValueError("Finite transformed prediction features are required")
        d=np.sqrt(cdist(z,self.x,"sqeuclidean")/self.x.shape[1])
        nearest=d.min(1)
        within=np.isin(family,self.families) if family is not None else np.zeros(len(z),bool)
        weight=np.exp(-.5*np.maximum(nearest/self.domain_cut-1,0)**2)*np.where(within,1.,.5)
        weight=np.where(weight<.02,0.,weight)
        var=self.amplitude**2
        A=var*matern(cdist(self.x/self.ell,self.x/self.ell,"sqeuclidean"))
        A[np.diag_indices(len(A))]+=self.noise**2+self.measurement**2
        ch=cho_factor(A,check_finite=False)
        cross=var*matern(cdist(z/self.ell,self.x/self.ell,"sqeuclidean"))
        raw=cross@cho_solve(ch,self.y,check_finite=False)
        base=np.maximum(var-(cross*cho_solve(ch,cross.T,check_finite=False).T).sum(1),1e-12)
        used=weight if self.gate else np.ones(len(z))
        mean=used*raw
        # Restores prior variance when the correction is attenuated.
        sd=np.sqrt(used**2*base+(1-used**2)*var+self.noise**2)
        return mean,sd,weight,nearest,raw

    def predict(self,frame):
        n=len(frame["F_baseline_Hill"])
        hill=np.asarray(frame["F_baseline_Hill"],float)
        upper=np.asarray(frame["F_upper"],float)
        if (not np.isfinite(hill).all() or not np.isfinite(upper).all()
            or np.any(hill<0) or np.any(upper<0) or np.any(hill>upper+1e-8)):
            raise ValueError("Require 0 <= Hill <= Voigt")
        if "spanning" not in frame or "family" not in frame:
            raise ValueError("Canonical spanning and family fields are required")
        span=np.asarray(frame["spanning"])
        if span.dtype.kind not in "bif" or np.any(~np.isin(span,[0,1])):
            raise ValueError("spanning must be explicitly Boolean or 0/1")
        span=span.astype(bool)
        if np.any(span & (hill<=0)):
            raise ValueError("A spanning geometry requires positive Hill under this contract")
        m,s,w,d,raw=self.residual(transform(frame),frame["family"])
        mismatch=np.asarray(frame.get("in_scope",np.ones(n,bool)),bool)==False
        m=np.where(mismatch,0,m)
        w=np.where(mismatch,0,w)
        s=np.where(mismatch,np.hypot(self.amplitude,self.noise),s)
        low=np.where(span,np.minimum(upper,hill*10**(m-self.quantile*s)),0.)
        high=np.where(span,np.minimum(upper,hill*10**(m+self.quantile*s)),0.)
        y=np.where(span,np.minimum(upper,hill*10**m),0.)
        return dict(pred=y,lower=low,upper=high,mean_residual=m,raw_residual=raw,sd=s,support_weight=w,
                    distance=d,conditional_donor_interval=(~mismatch)&(w>=.5)&np.isin(frame["family"],self.families))

    def save(self,path):
        vals={k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in vars(self).items()}
        Path(path).write_text(json.dumps(vals,indent=2,allow_nan=False),encoding="utf8")

    @classmethod
    def load(cls,path):
        vals=json.loads(Path(path).read_text(encoding="utf8"))
        for k in ("center","scale","x","y","measurement","ell"):
            vals[k]=np.asarray(vals[k])
        return cls(**vals)

if __name__=="__main__":
    import pandas as pd
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("model",type=Path)
    p.add_argument("features",type=Path)
    p.add_argument("predictions",type=Path)
    a=p.parse_args()
    inp=pd.read_csv(a.features)
    out=pd.DataFrame(HillGP.load(a.model).predict(inp))
    pd.concat([inp[[k for k in ("case","axis","family") if k in inp]],out],axis=1).to_csv(a.predictions,index=False)
