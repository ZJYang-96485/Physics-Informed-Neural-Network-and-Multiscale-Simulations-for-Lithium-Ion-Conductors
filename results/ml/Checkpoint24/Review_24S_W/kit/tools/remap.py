"""Conservation diagnostic for a periodic unitless Li site fraction on a uniform, full-volume grid.
Only a transfer test. Requires identical cell capacity and co-located voxels.
"""
import argparse, json, hashlib
from pathlib import Path
import numpy as np
from verify import check

def test(snapshot):
    x=np.asarray(snapshot)
    check(x.shape==(48,48,48) and x.dtype.kind=='f','Expected float 48 cubed site fraction')
    x=x.astype(np.float64)
    check(np.isfinite(x).all() and x.min()>=0 and x.max()<=1,'Unphysical input')
    out=[]
    for n in (24,16):
        k=48//n
        c=x.reshape(n,k,n,k,n,k).mean(axis=(1,3,5))
        v=c.repeat(k,0).repeat(k,1).repeat(k,2)
        delta=float(abs(v.mean()-x.mean()))
        check(delta<1e-12 and v.min()>=x.min()-1e-12 and v.max()<=x.max()+1e-12,'Remap failed')
        out.append(dict(n=n,inventory_abs=delta,coarse_min=float(c.min()),coarse_max=float(c.max()),
                        lifted_rms=float(np.mean((v-x)**2)**.5)))
    return out

def synthetic():
    t=np.arange(48)/48
    x,y,z=np.ix_(t,t,t)
    a=test(.5+.15*np.sin(2*np.pi*x)+.1*np.cos(4*np.pi*y)+.13*np.sin(6*np.pi*z))
    check(a[1]['lifted_rms']>a[0]['lifted_rms']>0,'Test lacks variation')
    for x in (np.ones((47,48,48)),np.full((48,48,48),1.1)):
        try:test(x)
        except ValueError:continue
        raise ValueError('Invalid input passed')
    return a
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--self-test',action='store_true')
    g.add_argument('--npy',type=Path,help='Trusted 48x48x48 float Li fraction only')
    args=p.parse_args()
    if args.self_test:report=dict(origin='synthetic',results=synthetic())
    else:
        check(args.npy.stat().st_size<2*1024**2,'Verify snapshot size')
        report=dict(origin='local snapshot, provenance required',sha256=hashlib.sha256(args.npy.read_bytes()).hexdigest(),
                    results=test(np.load(args.npy,allow_pickle=False,mmap_mode='r')))
    print(json.dumps(report))
