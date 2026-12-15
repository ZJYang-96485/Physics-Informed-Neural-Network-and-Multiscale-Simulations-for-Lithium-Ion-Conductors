from figs import *
from matplotlib.colors import PowerNorm
from matplotlib import cm
def field(size,ex):
 with np.load(X/f'fields/S01_{size}_V9430_{ex}_half.npz') as p:
  n=len(p['labels']);a=np.full((n,n,n,3),np.nan);a[tuple(p['ix'].T)]=np.array([p['J'+k] for k in 'xyz']).T
  return a,p['labels'],float(p['time_star'])
def project(lab):
 n=len(lab);i,j,k=np.indices(lab.shape)
 # Remove the front upper quadrant, exposing the slot and the central x-normal wall.
 mask=(lab>=0)&~((i>=n//2)&(j>=n//4)&(k>=(n*5)//8))
 vec=np.array([1.16,1.6,1.12]);vec/=np.linalg.norm(vec);hor=np.array([-vec[1],vec[0],0]);hor/=np.linalg.norm(hor);up=np.cross(vec,hor)
 mat=np.stack([hor,up,vec],axis=1)
 xy=[];idx=[]
 for k in range(3):
  f=np.eye(3)[k];nxt=np.roll(mask,-1,axis=k)
  edge=np.indices(lab.shape)[k]==n-1
  ids=np.argwhere(mask&(~nxt|edge));idx.extend(ids)
  u,v=np.eye(3)[[l for l in range(3) if l!=k]]
  corners=ids[:,None,:]+.5+.5*f+.5*np.array([-u-v,u-v,u+v,-u+v])
  xy.extend(((corners-n/2)/n)@mat)
 xy=np.array(xy);order=np.argsort(xy[:,:,2].mean(1))
 return xy[order,:,:2],tuple(np.array(idx)[order].T),mat
def panel(a,q,lab,cmap,norm,triad):
 xy,ids,mat=project(lab);mag=np.linalg.norm(q,axis=3)
 w=PolyCollection(xy,facecolors=cmap(norm(mag[ids])),edgecolors='face',lw=.20,rasterized=False)
 a.add_collection(w)
 a.set(xlim=(-.75,.75),ylim=(-.8,.8),aspect='equal');a.axis('off')
 if triad:
  for label,d in zip('xyz',mat[:,:2]):
   base=np.array([-.615,-.744]);a.annotate('',base+.19*d,xytext=base,arrowprops=dict(arrowstyle='->',lw=.85,color=ink,shrinkA=0,shrinkB=0,mutation_scale=7))
   a.text(*(base+.255*d),label,fontsize=8,va='center',ha='center',weight='bold')
def section(a,q,lab,size,cmap,norm,left):
 n=len(lab);w=q[n//2,:,:];v=np.linalg.norm(w,axis=-1)
 a.set_facecolor('#e6eaeb')
 a.imshow(v,extent=(0,size,0,size),origin='lower',interpolation='none',cmap=cmap,norm=norm)
 y,z=np.mgrid[n//16:n:n//8,n//16:n:n//8];ids=w[y,z]
 u=ids[:,:,2];p=ids[:,:,1];den=np.sqrt(u*u+p*p);den[den<.028]=np.nan
 a.quiver((z+.5)/n*size,(y+.5)/n*size,u/den,p/den,angles='xy',units='width',scale=11,width=.008,color='white',edgecolor='#192134',linewidth=.24,pivot='mid',headwidth=3.7,headlength=4.4)
 a.set(xlabel=r'$z$ (µm)',xticks=[0,size//2,size],yticks=[0,size//2,size])
 if left:a.set_ylabel(r'$y$ (µm)')
 a.tick_params(labelsize=8);minor(a)
def volume():
 fig=plt.figure(figsize=(8.1,4.95))
 gs=fig.add_gridspec(2,4,top=.853,left=.084,bottom=.12,right=.886,wspace=.18,hspace=.025,height_ratios=[1.12,1])
 cmap=mpl.colormaps['inferno'];norm=PowerNorm(.58,vmin=0.,vmax=2.5)
 for i,(size,ex) in enumerate([(4,'sealed'),(4,'connected'),(8,'sealed'),(8,'connected')]):
  a,b=fig.add_subplot(gs[0,i]),fig.add_subplot(gs[1,i])
  u,lab,t=field(size,ex);panel(a,u,lab,cmap,norm,i==0)
  section(b,u,lab,size,cmap,norm,i==0)
  x=a.get_position()
  fig.text(x.x0,.905,'abcd'[i],weight='bold',color=teal,fontsize=12)
  fig.text(x.x0+x.width*.56,.905,{'sealed':'Sealed','connected':'Accessible'}[ex],weight='bold',fontsize=9.6,ha='center')
  fig.text(x.x0+x.width*.54,.856,rf'{size} µm   $t^*={t:.3f}$',fontsize=8.4,ha='center')
 a=fig.add_axes([.908,.227,.017,.505]);cb=fig.colorbar(cm.ScalarMappable(cmap=cmap,norm=norm),cax=a,ticks=[0,.25,.5,1,1.5,2,2.5])
 a.tick_params(labelsize=8,direction='out',length=3,pad=2)
 a.set_title(r'$|\mathbf{J}^*|$'+'\n(−)',fontsize=9,loc='center')
 savefig(fig,'04_3D_flux')
if __name__=='__main__':volume()
