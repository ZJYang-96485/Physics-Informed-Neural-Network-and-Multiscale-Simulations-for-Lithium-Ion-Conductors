"""Orthographic volume cuts. Replot from compact surfaces using the exported data."""
from style import *
if 'preview' in sys.argv:
 root=F/'tmp/views';tab=root/'data';tab.mkdir(exist_ok=True,parents=True)
 finish.__globals__.update(root=root,tab=tab)
from matplotlib.collections import PolyCollection
from matplotlib.cm import ScalarMappable
basis=np.array([.80,-.51,.32]);basis/=np.linalg.norm(basis)
right=np.cross([0.,0.,1.],basis);right/=np.linalg.norm(right)
up=np.cross(basis,right)
proj=np.column_stack([right,up])
def make(p,n,prefix):
 arr=[];records=[]
 for u in 'bo':
  a=read(F/f'metrics/{"Q" if n==160 else "W"}_{p}_{u}_1_Rb.json')
  x=next(v for v in a['data'] if v['n']==n and v['dt']==5 and v['event']=='deadline')
  assert a['valid']['deadline'] or prefix=='preview'
  tag=x['tag'] if prefix=='preview' else 'V'+x['tag'][1:]
  data=np.load(F/f'fields/{tag}_deadline.npy')
  assert x['digest']==hashlib.sha256(data.tobytes()).hexdigest()
  arr.append(data[:,1:]*63.104)
  records.append(dict(file=tag+'_deadline.npy',source_hash=x['digest'],admitted=a['valid']['deadline'],time_s=x['t'],draw='x <= 0',n=n))
 lab=np.load(F/f'input/inputs/{p}_4_narrow_{n}.npz')['labels']
 mask=lab>=0;idx=np.zeros_like(lab);idx[mask]=np.arange(mask.sum())
 mask[n//2:,:,:]=False
 allpos=[]
 for k,sign in enumerate((1,-1,1)):
  ok=np.roll(mask,-sign,axis=k)
  sl=[slice(None)]*3;sl[k]=-1 if sign==1 else 0;ok[tuple(sl)]=False
  pos=np.argwhere(mask&~ok).astype('int16')
  allpos.append(np.c_[pos,np.full(len(pos),k,'int16')])
 xyz=np.vstack(allpos)
 ids=idx[tuple(xyz[:,:3].T)]
 values=np.stack([v[ids] for v in arr]);values=np.concatenate((values,np.diff(values,axis=0)),axis=0)
 for i,r in enumerate(records+[dict(file='open minus blocked',n=n)]):
  r.update(clipped_face_fraction=float(np.mean(abs(values[i])>24)),max_face=float(np.max(abs(values[i]))))
 return pd.DataFrame(records+[dict(file='open minus blocked',n=n,clipped_face_fraction=float(np.mean(abs(values[2])>24)),max_face=float(np.max(abs(values[2]))))]),dict(positions=xyz,values=values)
def run(p,n,num,preview=False):
 name=('preview' if preview else num)+'_Signed_'+p
 if (tab/(name+'.npz')).exists():
  data=dict(np.load(tab/(name+'.npz')));df=pd.read_csv(tab/(name+'.csv.gz'))
 else:df,data=make(p,n,'preview' if preview else 'score')
 xyz=data['positions'];cent=(xyz[:,:3]+.5).astype(float)
 k=xyz[:,3];cent[:,0]+=.5*(k==0);cent[:,1]-=.5*(k==1);cent[:,2]+=.5*(k==2)
 order=np.argsort(cent@basis)
 base=(cent*4/n-2)@proj
 polygon=np.array([[1,1],[-1,1],[-1,-1],[1,-1]])
 unit=np.stack([np.delete(np.eye(3),j,axis=0) for j in range(3)])
 corners=base[:,None,:]+(polygon@unit[k]@proj)*(2.01/n)
 norm=colors.Normalize(-24,24,clip=True)
 fig=plt.figure(figsize=(9.4,8.2));axes=[]
 for i,u in enumerate(['Blocked','Open','Open − blocked']):
  for j,sym in enumerate('xyz'):
   index=i*3+j
   ax=fig.add_axes([.009+.327*j,.677-.303*i,.324,.271])
   axes.append(ax)
   ax.add_collection(PolyCollection(corners[order],facecolors=div(norm(data['values'][i,order,j])),antialiased=False,edgecolor='none',rasterized=True))
   ax.set(xlim=(-3.08,2.06),ylim=(-2.18,2.58),aspect='equal')
   ax.set_axis_off()
   ax.text(.01,1.01,f'{ascii_lowercase[index]}   {u}   $J_{sym}$',transform=ax.transAxes,weight='bold',size=11.9)
   if not index:
    for a,k0 in zip(proj,'xyz'):
     orig=np.array([-2.69,-1.78]);tip=orig+a*.5
     ax.annotate('',tip,orig,arrowprops=dict(arrowstyle='-|>',color=ink,lw=1.1,shrinkA=0,shrinkB=0))
     ax.text(*(orig+.68*a),k0,size=9,ha='center',va='center',fontstyle='italic')
   if index==2:
    ax.plot([.86,1.86],[-1.95]*2,color=ink,lw=2.4)
    ax.text(1.36,-1.86,'1 µm',ha='center',va='bottom',size=9.5)
 c=fig.colorbar(ScalarMappable(norm=norm,cmap=div),cax=fig.add_axes([.23,.048,.54,.019]),orientation='horizontal',extend='both',ticks=np.arange(-24,25,8))
 c.set_label(r'Signed flux component ($\rm \mu mol\,m^{-2}\,s^{-1}$)',labelpad=1)
 finish(fig,name,df,data)
if __name__=='__main__':
 if 'preview' in sys.argv:run('D21F',128,'tmp',True)
 else:
  run('D21R',128,'08');run('D21F',160,'09')
