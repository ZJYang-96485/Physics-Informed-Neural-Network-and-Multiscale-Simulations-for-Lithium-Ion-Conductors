"""Finite-volume extraction on clipped Cartesian cells, a massless wall bath and GB sheets."""
import numpy as np
from scipy import sparse as sp
from scipy.sparse.linalg import cg,spsolve
from shape import make
from pathlib import Path
import time, csv, json
C=63104.;L=4e-6;D=4e-15;TD=4000.;Q=C*D*L;F=96485.33212;U0=.7949617296261753
def peak(x):return np.max(np.abs(x),initial=0.)
class FV:
 def __init__(self,g):
  self.g=g;N=g.N;M=g.M
  a,A,pt,half,eta,k,slot=g.ext
  self.wet=eta>0;self.ext=~slot;self.wall=self.wet&slot
  self.V=g.vol.sum();self.area=A[self.wet].sum()
  self.Ae=A[self.ext].sum();self.As=A[self.wall].sum()
  self.cellcount=np.array([N,M-N,1])
  self.vol=np.r_[g.vol,np.zeros(M+1-N)]
  self.i,self.j,self.k=[np.concatenate(x) for x in zip(g.internal[:3],g.jump[:3],g.lateral,(a,np.full(len(a),M,'i'),k))]
  self.sub=np.cumsum([len(v[0])for v in [g.internal,g.jump,g.lateral]])
  self.off=sp.csr_matrix((-self.k,(self.i,self.j)),shape=(M+1,M+1))
  self.mat=self.off+self.off.T
  self.diag=np.bincount(self.i,weights=self.k,minlength=M+1)+np.bincount(self.j,weights=self.k,minlength=M+1)
  self.mat.setdiag(self.diag);self.mat.sort_indices()
  assert np.min(self.diag)>0 and peak(self.mat@np.ones(M+1))<1e-11
  self.reset()
 def reset(self):
  self.t=0;self.q=0;self.u=np.zeros(self.g.M+1);self.dt=None
