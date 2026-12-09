"""Normalized intrinsic diffusivity scenarios and an explicit dimensional interface."""
from dataclasses import dataclass
import numpy as np
from vendor.continuum import plane_tensor

@dataclass(frozen=True)
class DiffusionInput:
    eigenvalues: tuple[float,float,float]
    basis: str
    reference_m2_s: float | None = None
    temperature_K: float | None = None
    lithium_fraction: float | None = None
    provenance: str = ""

    def __post_init__(self):
        k=np.asarray(self.eigenvalues,float)
        if k.shape!=(3,) or not np.isfinite(k).all() or np.min(k)<=0:
            raise ValueError("Three finite positive normalized principal diffusivities required")
        if self.basis not in ("scenario","chemical","tracer","network"):
            raise ValueError("Specify the physical basis of the constitutive tensor")
        if self.reference_m2_s is not None and self.reference_m2_s<=0:
            raise ValueError("Positive reference diffusivity required")
        if self.temperature_K is not None and self.temperature_K<=0:
            raise ValueError("Positive absolute temperature required")

    def tensors(self,frames,dimension=None):
        r=np.asarray(frames,float)
        if r.ndim!=3 or r.shape[1:]!=(3,3) or not np.allclose(r.transpose(0,2,1)@r,np.eye(3),atol=1e-8):
            raise ValueError("Expected orthonormal crystal-to-sample frames")
        if not np.allclose(np.linalg.det(r),1):
            raise ValueError("Crystal frames must be proper rotations")
        k=(r*np.asarray(self.eigenvalues)[None,None,:])@r.transpose(0,2,1)
        return plane_tensor(k,"zero_normal_local_flux") if dimension==2 else k

def frames_from_axis(u):
    c=np.asarray(u,float)
    assert np.allclose(np.linalg.norm(c,axis=1),1)
    helper=np.eye(3)[np.argmin(abs(c),axis=1)]
    a=np.cross(helper,c)
    a/=np.linalg.norm(a,axis=1)[:,None]
    b=np.cross(c,a)
    return np.stack((a,b,c),axis=-1)

def scenario(ratio,kind):
    if ratio<1:
        raise ValueError("Intrinsic ratio >= 1 required")
    v={"layered":(1.,1.,1/ratio),"channel":(1/ratio,1/ratio,1.),
       "cubic":(1.,1.,1.),"orthorhombic":(1.,ratio**-.4,1/ratio)}[kind]
    return DiffusionInput(v,"scenario",provenance="normalized sensitivity assumption")
