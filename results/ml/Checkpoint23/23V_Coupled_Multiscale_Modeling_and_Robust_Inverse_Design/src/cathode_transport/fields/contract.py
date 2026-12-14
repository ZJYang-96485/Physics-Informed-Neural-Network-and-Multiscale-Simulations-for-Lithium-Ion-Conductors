"""Dimensionless field contract. No implicit conversion between physical observables."""
from dataclasses import dataclass
import numpy as np
from ..archive import fingerprint
UNITS={'barrier':'eV','temperature':'K','fraction':'1','D_tracer':'m2/s','D_chemical':'m2/s','D_collective':'m2/s','electrical_mobility':'m2/(V s)','normal_resistance':'s/m','sheet_product':'m3/s','gamma':'J/m2','L':'m','D_scaled':'1','thermodynamic_factor':'1','potential':'J/mol'}
@dataclass(frozen=True)
class Quantity:
    kind:str
    value:object
    unit:str
    evidence:str
    uncertainty:str
    source:str
    frame:str
    state:str
    def __post_init__(self):
        if self.unit!=UNITS[self.kind] or not all((self.source,self.frame,self.evidence,self.uncertainty,self.state)):raise ValueError('supply explicit context and canonical units')
        if not np.isfinite(self.value).all():raise ValueError('nonfinite quantity')
    def require(self,kind,state):
        if (kind,state)!=(self.kind,self.state):raise ValueError('incompatible transport observable or state')
        return np.asarray(self.value)
def nondimensional(D,L,R,P,kind,state):
    d=D.require(kind,state); l=float(L.require('L',state))
    if kind not in ('D_tracer','D_chemical') or D.frame!='crystal' or d.shape!=(3,3):raise ValueError('need explicit crystal diffusivity')
    if not np.allclose(d,d.T,rtol=1e-10,atol=0) or np.linalg.eigvalsh(d).min()<=0 or l<=0:raise ValueError('positive lengths and SPD tensors only')
    a=np.linalg.eigvalsh(d).max()
    return d/a,R.require('normal_resistance',state)*a/l,P.require('sheet_product',state)/(a*l),l*l/a
@dataclass
class Geometry:
    labels:np.ndarray # -1 inactive, 0-based active
    R:np.ndarray # columns, crystal to lab
    parent:str
    evidence:str
    source:str
    L_um:float|None=None
    def __post_init__(self):
        if self.labels.ndim not in (2,3) or self.labels.min() < -1 or self.labels.max()>=len(self.R) or not np.issubdtype(self.labels.dtype,np.integer):raise ValueError('invalid indexing')
        if self.evidence not in ('A','B','C') or not self.source:raise ValueError('missing evidence')
        if not np.allclose(self.R.transpose(0,2,1)@self.R,np.eye(3),atol=1e-6) or np.any(np.linalg.det(self.R)<0):raise ValueError('improper frame')
    def tensors(self,crystal):
        return self.R@np.asarray(crystal)@self.R.transpose(0,2,1)
    def digest(self):
        return fingerprint([self.parent,self.evidence,self.labels.tolist(),self.R.tolist(),self.source,self.L_um])
@dataclass(frozen=True)
class Operating:
    material:str
    mechanism:str
    contrast:float
    beta:float
    tau:float
    axis:int
    T_K:float|None=None
    state:str='normalized perturbation'
    def principal(self):
        if self.contrast<1 or self.tau<0 or self.beta<0:raise ValueError('invalid contrast or interface signs')
        return np.diag({'basal':[1,1,1/self.contrast],'channel':[1/self.contrast,1,1/self.contrast],'cubic':[1,1,1]}[self.mechanism])
@dataclass
class Prediction:
    parent:str
    model:str
    trace:np.ndarray
    uncertainty:np.ndarray|None
    source:str
    def evaluate(self,op):
        if self.parent!=op.geo.parent or len(self.trace)!=op.nf:raise ValueError('incompatible fields')
        return op.recover(self.trace)
def section_adapter(path):
    with np.load(path) as m:return {k:m[k].copy() for k in m.files}
def scalar_adapter(*args,**kwargs):
    from ..workflow23j import transport
    return transport(*args,**kwargs)

