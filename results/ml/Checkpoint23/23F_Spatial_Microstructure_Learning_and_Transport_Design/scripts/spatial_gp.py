"""Reusable Matérn-3/2 residual predictor with a declared continuum or graph prior."""
from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
from scipy.linalg import cho_factor, cho_solve
from scipy.spatial.distance import cdist

def kernel(a,b,length):
    r=(np.sqrt(3)/length)*cdist(a,b)/np.sqrt(a.shape[1])
    return (1+r)*np.exp(-r)

def base_value(df,key):
    return np.maximum(1e-8,np.minimum(df[key].to_numpy(float),df.F_upper.to_numpy(float)))

@dataclass
class SpatialGP:
    features: tuple
    prior: str
    length: float
    center: np.ndarray
    scale: np.ndarray
    train: np.ndarray
    residual: np.ndarray
    measurement: np.ndarray
    amplitude: float
    noise: float
    cal: float = 1.645

    @classmethod
    def fit(cls,df,features,prior,length,nugget=.012):
        x=df[list(features)].to_numpy(float)
        f=df.F.to_numpy(float)
        assert np.all(f>0) and np.isfinite(x).all()
        center=x.mean(0)
        sd=x.std(0)
        scale=np.where(sd>1e-7,sd,1.)
        y=np.log10(f/base_value(df,prior))
        m=df.mesh_delta.to_numpy(float)/(np.log(10)*f)
        amp=max(float(np.sqrt(np.mean(y*y))),.023)
        return cls(tuple(features),prior,length,center,scale,(x-center)/scale,y,m,amp,nugget)

    def predict(self,df):
        q=(df[list(self.features)].to_numpy(float)-self.center)/self.scale
        if not np.isfinite(q).all():
            raise ValueError("Finite registered input descriptor columns required")
        K=self.amplitude**2*kernel(self.train,self.train,self.length)
        K[np.diag_indices(len(K))]+=self.noise**2+self.measurement**2
        chol=cho_factor(K,check_finite=False)
        cross=self.amplitude**2*kernel(q,self.train,self.length)
        mu=cross@cho_solve(chol,self.residual,check_finite=False)
        var=self.amplitude**2-np.sum(cross*cho_solve(chol,cross.T,check_finite=False).T,axis=1)
        sd=np.sqrt(np.maximum(var,0)+self.noise**2)
        base=base_value(df,self.prior)
        vmax=df.F_upper.to_numpy(float)
        mean=np.minimum(base*10**mu,vmax)
        lo=np.minimum(base*10**(mu-self.cal*sd),vmax)
        hi=np.minimum(base*10**(mu+self.cal*sd),vmax)
        graph_key="graph_spanning"
        span=df[graph_key].to_numpy(bool) if graph_key in df else vmax>0
        return dict(pred=np.where(span,mean,0.),lower=np.where(span,lo,0.),
                    upper=np.where(span,hi,0.),sigma=sd,
                    nearest_distance=cdist(q,self.train).min(axis=1)/np.sqrt(q.shape[1]))

    def save(self,path):
        np.savez_compressed(path,**vars(self))

    @classmethod
    def load(cls,path):
        with np.load(path,allow_pickle=False) as f:
            v={k:f[k].item() if f[k].ndim==0 else f[k] for k in f}
        v["features"]=tuple(map(str,v["features"]))
        return cls(**v)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("model",type=Path)
    p.add_argument("features",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    if a.features.suffix.lower()==".json":
        df=pd.DataFrame([json.loads(a.features.read_text(encoding="utf-8"))["features"]])
    else:
        df=pd.read_csv(a.features)
    m=SpatialGP.load(a.model)
    result=pd.DataFrame(m.predict(df))
    if "id" in df:
        result.insert(0,"id",df.id)
    result.to_csv(a.output,index=False)
