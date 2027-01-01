"""No generator, arm labels beyond four fixed positions, truth sign or effect sizes."""
import numpy as np
def statistic(arm_rises):
    # Rows are independent experiments, two readings per arm. Position FB,RB,FS,RS.
    u=np.asarray(arm_rises)
    if u.ndim!=3 or u.shape[1:]!=(2,4):raise ValueError('Expected two four-arm blocks')
    fb,rb,fs,rs=u.mean(1).T
    return np.abs(fb-rb)-np.abs(fs-rs)
def decide(values,radius):
    return (values>radius).astype('i1')-(values< -radius).astype('i1')
def radius(samples):
    # Independent null draws for each composite-null member.
    z=np.abs(samples)
    k=int(np.ceil(.975*(z.shape[-1]+1)))-1
    return max(1e-6,float(np.partition(z,k,axis=-1)[...,k].max()))
def wilson(x,n):
    z=1.959963984540054
    p=x/n;den=1+z*z/n;h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return max(0.,(p+z*z/(2*n)-h)/den),min(1.,(p+z*z/(2*n)+h)/den)
