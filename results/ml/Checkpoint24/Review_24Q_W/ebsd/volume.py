"""24F bridge.build with prescribed 3D grain connectivity for the depth stress test."""
from bridge import np,coo_matrix,check
def build3(z,stack,level=1,beta=.06,mode='full',ratio=8.,nz=2):
    # x is array dimension zero. Isotropic-grid cube side h in units of the crop width.
    g=np.searchsorted(z['labels'],z['grain']).repeat(level,0).repeat(level,1)
    g=np.repeat(g[:,:,None],nz*level,2)
    if stack=='split':
        # Same crystal on both sides of an assumed resistive seam.
        g[:,:,nz*level//2:]+=len(z['labels'])
    elif stack in ['rake+','rake-']:
        # A positive sign translates the footprint toward +y as z increases.
        sign=1 if stack=='rake+' else -1
        for k in range(nz*level):
            shift=sign*int(np.rint((k-(nz*level-1)/2)*.5))
            take=np.clip(np.arange(g.shape[1])-shift,0,g.shape[1]-1)
            g[:,:,k]=g[:,:,k][:,take]
    else: raise ValueError(stack)
    shape=g.shape
    n=shape[0];h=1/n;nc=g.size
    a=z['rotations'][:,:,2].copy()
    if stack=='split': a=np.vstack((a,a))
    if mode=='nearest':
        a=np.eye(3)[np.argmax(abs(a),axis=1)]
    D=np.eye(3)-(1-1/ratio)*a[:,:,None]*a[:,None,:]
    if mode=='diag': D*=np.eye(3)
    check(np.linalg.eigvalsh(D).min()>0,'tensor positivity')
    # Hybrid cell + six facet potentials. Share traces unless there is a resistive interface.
    c=np.arange(nc).reshape(shape)
    ids=[c];count=nc;edges=[]
    for d in range(3):
        m=list(shape);m[d]+=1
        faces=np.arange(count,count+np.prod(m)).reshape(m);count+=faces.size
        lo=np.moveaxis(faces,d,0)[:-1].copy()
        hi=np.moveaxis(faces,d,0)[1:].copy()
        grain=np.moveaxis(g,d,0)
        jumps=grain[1:]!=grain[:-1]
        if beta>0:
            u=lo[1:][jumps]
            v=np.arange(count,count+len(u));count+=len(u)
            lo[1:][jumps]=v
            edges.extend(zip(u,v))
        ids.extend((np.moveaxis(lo,0,d),np.moveaxis(hi,0,d)))
    nd=np.stack(ids,axis=-1).reshape(-1,7)
    G=np.zeros((3,7));P=np.zeros((3,7))
    for d in range(3):
        G[d,2*d+1:2*d+3]=[-1,1]
        P[d,2*d+1:2*d+3]=[.5,.5];P[d,0]=-1
    local=h*(G.T@D@G+4*P.T@(D*np.eye(3))@P)
    K=coo_matrix((local[g.ravel()].ravel(),(nd.repeat(7,axis=1).ravel(),np.tile(nd,(1,7)).ravel())),shape=(count,count)).tocsc()
    if edges:
        u,v=np.array(edges).T
        K+=coo_matrix((np.repeat([1.,-1.,-1.,1.],len(u))*h*h/beta,(np.r_[u,u,v,v],np.r_[u,v,u,v])),shape=K.shape).tocsc()
    K.eliminate_zeros()
    check(max(abs(K@np.ones(count)))<1.e-12,'constant state')
    return dict(volume_grain=g,n=n,h=h,nc=nc,shape=shape,left=ids[1][0].ravel(),right=ids[2][-1].ravel(),K=K,mat=D[g.ravel()],grad=G/h,nd=nd)

