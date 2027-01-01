"""Orthographic rendering of physical faces. Coordinates and distances in micrometres."""
import numpy as np
from matplotlib import colors
from location import patch,shape
def unit(x):return np.array(x)/np.linalg.norm(x)
N=unit([.47,1.,.51])
R=unit(np.cross([0,0,1],N))
U=unit(np.cross(N,R))
def uv(x):return np.array(x)@np.array([R,U]).T
def arc(n=18000):
    t=np.linspace(0,np.pi*2,n+1)
    yz=np.array([np.cos(t),np.sin(t)])
    return yz*(1.94/(np.sum(np.abs(yz)**2.4,axis=0)**(1/2.4)))
def camera(n=1000):
    # First intersection with extrusion, then remove the exact rectangular slot.
    edge=(-2.91,2.91,-2.44,2.44)
    m=round(n*(edge[3]-edge[2])/(edge[1]-edge[0]))
    u,v=np.meshgrid(*[a+(b-a)*(np.arange(l)+.5)/l for a,b,l in [(*edge[:2],n),(*edge[2:],m)]])
    x,y,z=[r*u.ravel()+s*v.ravel() for r,s in zip(R,U)]
    e=unit(N[1:]);t=np.array([-e[1],e[0]])
    w=t[0]*y+t[1]*z;b=e[0]*y+e[1]*z
    yz=arc();w0=t@yz;b0=e@yz
    start=np.argmin(w0);w0=np.roll(w0,-start);b0=np.roll(b0,-start)
    last=np.argmax(w0);ww=w0[:last+1];bb=b0[:last+1]
    proj=(np.interp(w,ww,bb)-b)/np.linalg.norm(N[1:])
    back=(-np.interp(-w,ww,bb)-b)/np.linalg.norm(N[1:])
    near=(2-x)/N[0];far=(-2-x)/N[0]
    front=np.minimum(proj,near);rear=np.maximum(back,far)
    ok=(w>min(ww))&(w<max(ww))&(front>rear)
    # Class 0 curved, 1 +x exterior, 2–4 inner slot (–x,–y,–z sides).
    cut=np.array([(-1.5-x)/N[0],(-.25-y)/N[1],(-.125-z)/N[2]])
    f=cut.max(axis=0);g=np.minimum((1.5-x)/N[0],(.125-z)/N[2])
    void=(front>f)&(front<g)
    which=np.where(void,2+cut.argmax(axis=0),(near<proj).astype(int))
    front=np.where(void,f,front)
    ok&=front>rear
    points=(np.stack([x[ok],y[ok],z[ok]],axis=1)+(front[ok,None]-1e-9)*N)
    return edge,ok.reshape(m,n),points,which[ok]
def sample(view,sh,active=False):
    extent,ok,xyz,cls=view
    grid=np.array([np.searchsorted(edges*4,z,side='right')-1 for z,edges in zip(xyz.T,sh.edges)])
    a,A,pt,h,eta,j,slot=sh.ext
    use=eta>0 if active else np.ones(len(eta),bool)
    owner=a[use];gx,gy,gz=4*pt[use].T
    facet=np.where(~slot[use],np.isclose(gx,2.,atol=1e-9).astype(int),
                    np.select([abs(gx+1.5)<1e-9,abs(gy+.25)<1e-9,abs(gz+.125)<1e-9],[2,3,4],5))
    index=np.full((6,*(len(k)-1 for k in sh.edges)),-1,dtype=int)
    index[facet,*sh.ix[owner].T]=np.arange(len(owner))
    lookup=index[cls,*grid];valid=lookup>=0
    assert valid.all() or (active and (~valid==(cls>=2)).all()),(np.unique(cls[~valid],return_counts=True),xyz[~valid][:3])
    return lookup,owner
def paint(ax,view,idx,values,cmap,norm,outline=False):
    extent,ok,xyz,cls=view
    valid=idx>=0;val=values[idx]
    image=np.ones((*ok.shape,4))
    pixels=cmap(norm(val))
    if outline:
        # Discrete grain edges, with modest lighting only on category maps.
        b=np.full(ok.shape,-1);b[ok]=values[idx]
        edges=((b!=np.roll(b,1,axis=0))|(b!=np.roll(b,1,axis=1)))
        n=np.c_[np.zeros(len(cls)),np.sign(xyz[:,1:])*abs(xyz[:,1:])**1.4]
        n[cls==1]=[1,0,0]
        for i in range(3):n[cls==2+i]=np.eye(3)[i]
        light=(n@unit([.2,.63,1]))/np.linalg.norm(n,axis=1)
        pixels[:,:3]*=(.79+.21*np.clip(light,0,1))[:,None]
        pixels[edges[ok],:3]*=.42
    pixels[~valid]=colors.to_rgba('#65737d')
    image[ok]=pixels
    fc=np.full(ok.shape,-1);fc[ok]=cls
    edges=((fc!=np.roll(fc,1,axis=0))|(fc!=np.roll(fc,1,axis=1)))
    image[edges,:3]*=.32
    ax.imshow(np.uint8(np.clip(image,0,1)*255),extent=extent,origin='lower',interpolation='none')
    ax.set_axis_off()
