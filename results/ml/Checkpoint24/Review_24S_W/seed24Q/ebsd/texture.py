"""Crystal-to-specimen reconstruction, native coordinates x=column, y=row."""
from sources import Z,HERE,require
import numpy as np
from scipy.spatial.transform import Rotation

def tensor(R,r=8.):
    a=R[..., :,2]
    return np.eye(3)-(1-1/r)*a[..., :,None]*a[..., None,:]

def rotations(e):
    raw=Rotation.from_euler('ZXZ',e.reshape(-1,3)).as_matrix().reshape(*e.shape[:-1],3,3)
    angle,tilt=e[...,0],e[...,1]
    pole=np.stack([np.sin(angle)*np.sin(tilt),-np.cos(angle)*np.sin(tilt),np.cos(tilt)],axis=-1)
    require(np.max(abs(raw[..., :,2]-pole))<2e-7,'ZXZ')
    return raw

def reconstruct():
    az=np.deg2rad([0,60,120])
    symmetry=np.concatenate([Rotation.from_euler('Z',2*az).as_matrix(),
        Rotation.from_rotvec(np.pi*np.c_[np.cos(az),np.sin(az),az*0]).as_matrix()])
    rows=[]
    patches={}
    counts={}
    with np.load(HERE/'site.npz',allow_pickle=False) as z:
        for key,(y,x,w,labels,donors) in Z.items():
            g=z[key]
            raw=rotations(z[key+'_euler'])
            require(g.shape==(w,w),'crop size')
            require(np.array_equal(np.unique(g),labels),'grain labels')
            for i,j in zip(labels,donors):
                n=int(np.count_nonzero(g==i))
                counts[i]=n
                native=z[str(i)+'_native']
                r=rotations(native[:,:3])
                ref=r[np.argmin(native[:,3])]
                closest=np.einsum('nij,kji->nk',ref.T@r,symmetry).argmax(axis=1)
                u,s,v=np.linalg.svd(np.mean(r@symmetry[closest],axis=0))
                u[:,-1]*=np.linalg.det(u@v)
                R=z[str(i)+'_R']
                a=R[:,2]
                D=tensor(R)
                err=np.max(abs(u@v-R))
                check=np.max(abs(D-tensor(R@symmetry)))
                require(err<1e-9 and check<1e-12 and abs(np.linalg.det(R)-1)<1e-12,'grain mean')
                require(np.max(abs(R@np.diag([1.,1.,.125])@R.T-D))<1e-12,'rotation')
                dev=np.degrees(np.arccos(np.clip(abs(raw[g==i,:,2]@a),0,1)))
                rows.append(dict(window=key,row=y,column=x,side_pixels=w,grain=i,
                    donor=j,full_pixels=len(native),pixels=n,area_um2=n*.05**2,
                    mad_median_deg=np.median(np.degrees(z[key+'_mad'][g==i].astype(float))),
                    pole_p90_deg=np.quantile(dev,.90),mean_rotation_maxerr=err,
                    symmetry_D_maxerr=check,**dict(zip(['cx','cy','cz'],a)),
                    **dict(zip('Dxx Dxy Dxz Dyy Dyz Dzz'.split(),D[np.triu_indices(3)]))))
            patches[key]=dict(grain=g,labels=np.array(labels),native=raw,
                ordered=np.stack([z[str(i)+'_R'] for i in labels]),
                permuted=np.stack([z[str(i)+'_R'] for i in donors]))
    require(sorted(r['donor'] for r in rows)==sorted(counts) and
        all(r['pixels']==counts[r['donor']] for r in rows),'pole-area permutation')
    return patches,rows

if __name__=='__main__':
    print([(r['grain'],r['pixels'],round(r['pole_p90_deg'],4),r['mean_rotation_maxerr'])
           for r in reconstruct()[1]])

