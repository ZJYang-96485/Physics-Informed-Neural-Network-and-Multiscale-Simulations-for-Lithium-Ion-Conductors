"""Original orthographic rendering of solved voxel fields and a paired-time movie."""
from figures import *
from matplotlib import patheffects
names=['V9430','V9548','U12']
def source(i,tag='F00'):return R/(tag+'_'+i[1:]+'_bath_32_12500')
def cube(x,ix):
 a=np.full((32,32,32)+x.shape[1:],np.nan);a[tuple(ix.T)]=x;return a
def load(i):
 root=source(i)
 with np.load(root/'mesh.npz') as g:ix=g['ix'];lab=g['labels']
 data=[]
 for s in ['time','fill']:
  with np.load(root/(s+'.npz')) as f:
   data.append(dict(t=float(f['time']),c=cube(f['c'],ix),J=cube(np.array([f['J'+k] for k in 'xyz']).T,ix)))
 return data,ix,lab
def project(lab):
 n=len(lab);a,b,c=np.indices(lab.shape)
 mask=(lab>=0)&~((a>=16)&(b<16)&(c>=10))
 vec=np.array([1.15,-1.55,1.02]);vec/=np.linalg.norm(vec);hor=np.array([-vec[1],vec[0],0]);hor/=np.linalg.norm(hor);up=np.cross(vec,hor)
 mat=np.stack([hor,up,vec],axis=1)
 xy=[];idx=[]
 for k in range(3):
  f=np.eye(3)[k]*np.sign(vec[k])
  nextmask=np.roll(mask,-int(np.sign(vec[k])),axis=k)
  boundary=[a,b,c][k]==(31 if vec[k]>0 else 0)
  ids=np.argwhere(mask&(~nextmask|boundary));idx.extend(ids)
  u,v=np.eye(3)[[l for l in range(3) if l!=k]]
  corners=ids[:,None,:]+.5+.5*f+.5*np.array([-u-v,u-v,u+v,-u+v])
  xy.extend(((corners-16)/n)@mat)
 xy=np.array(xy);order=np.argsort(xy[:,:,2].mean(1))
 return xy[order,:,:2],tuple(np.array(idx)[order].T),mat
def cut(ax,c,geom,palette,norm,triad=False):
 xy,ids,mat=geom
 w=PolyCollection(xy,facecolors=palette(norm(c[ids])),edgecolors='face',lw=.17,rasterized=False,antialiaseds=True)
 ax.add_collection(w)
 # Draw the exposed reentrant edges of the cut on the surface.
 origin=np.array([16.,16.,10.])
 for k,limit in [(0,32),(1,0),(2,32)]:
  pts=np.repeat(origin[None,:],2,axis=0);pts[1,k]=limit
  ij=np.linspace(pts[0],pts[1],121)
  edgeidx=np.minimum(31,np.maximum(0,np.floor(ij+np.array([-.01,.01,-.01])).astype(int)))
  valid=np.isfinite(c[tuple(edgeidx.T)])
  uv=((ij-16)/32)@mat
  uv[~valid]=np.nan
  ax.plot(uv[:,0],uv[:,1],color='white',lw=.58,alpha=.8)
 ax.set(xlim=(-.78,.78),ylim=(-.85,.85),aspect='equal');ax.axis('off')
 if triad:
  for label,d in zip('xyz',mat[:,:2]):
   base=np.array([-.623,-.60]);ax.annotate('',base+.18*d,xytext=base,arrowprops=dict(arrowstyle='->',lw=.8,color=navy,shrinkA=0,shrinkB=0,mutation_scale=7))
   ax.text(*(base+.26*d),label,fontsize=7.5,va='center',ha='center')
def plane(ax,j,cm,norm,ticks=True,arrows=True):
 v=j[:,:,16];m=np.linalg.norm(v,axis=-1)
 ax.set_facecolor('#d9e1e5');im=ax.imshow(m.T,extent=[0,4,0,4],origin='lower',interpolation='none',cmap=cm,norm=norm)
 if arrows:
  y,x=np.mgrid[2:32:4,2:32:4];s=v[x,y,:2];size=np.linalg.norm(s,axis=-1);s[size<.02]=np.nan
  dr=s/size[:,:,None]
  a=ax.quiver((x+.5)/8,(y+.5)/8,dr[:,:,0],dr[:,:,1],angles='xy',scale_units='xy',scale=5.6,width=.006,color='white',edgecolor=ink,linewidth=.28,pivot='mid',headwidth=3.4,headlength=4)
 ax.set_xticks([0,2,4]);ax.set_yticks([0,2,4]);minor(ax)
 ax.tick_params(labelsize=8,labelbottom=ticks,length=3)
 return im
def overview():
 fig=plt.figure(figsize=(7.75,8.4));grid=fig.add_gridspec(3,3,left=.09,right=.85,bottom=.085,top=.926,hspace=.18,wspace=.12,height_ratios=[1.05,1,1])
 nc=Normalize(0,1);nj=Normalize(0,1.4);cm=mpl.colormaps['viridis'];jm=mpl.colormaps['inferno']
 for k,name in enumerate(names):
  d,ix,lab=load(name)
  ax=fig.add_subplot(grid[0,k]);cut(ax,d[0]['c'],project(lab),cm,nc,k==0)
  ax.text(.5,1.04,name,weight='bold',fontsize=12,ha='center',transform=ax.transAxes)
  for s in range(2):
   q=fig.add_subplot(grid[1+s,k]);plane(q,d[s]['J'],jm,nj,s==1)
   q.tick_params(labelleft=k==0)
   if k==0:q.set_ylabel(r'$y$ (μm)',fontsize=9)
   if s==1:q.set_xlabel(r'$x$ (μm)',fontsize=9)
   st=fr'$\bar c^*={np.nanmean(d[s]["c"]):.3f}$' if not s else fr'$t^*={d[s]["t"]:.3f}$'
   q.text(.5,1.027,st,fontsize=8.6,transform=q.transAxes,ha='center',va='bottom')
 for top,bt,label,cmap,norm in [(.899,.695,r'Normalized uptake, $c^*$',cm,nc),(.601,.129,r'Flux magnitude, $|\mathbf{J}^*|$',jm,nj)]:
  ca=fig.add_axes([.876,bt,.019,top-bt]);cb=fig.colorbar(mpl.cm.ScalarMappable(norm=norm,cmap=cmap),cax=ca);cb.set_label(label,fontsize=9);cb.ax.tick_params(labelsize=8)
 for y,u,l in [(.795,'Uptake at $t^*=0.10$','a'),(.51,'Flux at $t^*=0.10$','b'),(.198,r'Flux at $\bar c^*=0.80$','c')]:
  fig.text(.017,y,u,va='center',ha='center',rotation=90,weight='bold',fontsize=9.5)
  fig.text(.017,y+.124,l,ha='center',color=teal,weight='bold',fontsize=12)
 fig.text(.47,.013,'Simulated uptake   •   matched draw 230810   •   midplane arrows show projected direction',ha='center',fontsize=8)
 savefig(fig,'03_Matched_3D')
def movie():
 t=time.time();a=time.process_time()
 fig=plt.figure(figsize=(10,6.72),dpi=108);gs=fig.add_gridspec(2,3,left=.075,right=.895,top=.85,bottom=.095,wspace=.12,hspace=.115)
 draws=[];axes=[];count=0;M=0
 for k,name in enumerate(names):
  _,ix,lab=load(name)
  with np.load(source(name)/'movie.npz') as m:
   times=m['t'];J=m['J'];vals=m['c'];frac=m['mean']
  M=max(M,np.max(np.linalg.norm(J,axis=2)))
  draws.append((ix,project(lab),times,J,vals,frac))
  axes.append([fig.add_subplot(gs[s,k]) for s in [0,1]])
  count=len(times) if not count else min(count,len(times))
 assert all(np.allclose(o[2][:count],times[:count]) for o in draws)
 nj=Normalize(0,np.ceil(M*10)/10);nc=Normalize(0,1)
 for j,(c,n,l) in enumerate([('viridis',nc,r'Normalized uptake, $c^*$'),('inferno',nj,r'Flux magnitude, $|\mathbf{J}^*|$')]):
  ax=fig.add_axes([.91,.52-.41*j,.011,.30]);fig.colorbar(mpl.cm.ScalarMappable(norm=n,cmap=c),cax=ax,label=l)
 fig.text(.06,.947,'Simulated lithium uptake',fontsize=17,weight='bold',color=navy)
 st=fig.text(.94,.947,'',ha='right',fontsize=14,color=teal,weight='bold')
 fig.text(.06,.902,'Matched frames  •  midplane directions below  •  intermediate frames are diagnostic',fontsize=10)
 out=[]
 for j in range(count):
  st.set_text(fr'$t^*={times[j]:.5f}$')
  for k,(ix,g,_,J,v,f) in enumerate(draws):
   ax,b=axes[k];ax.clear();b.clear()
   cut(ax,cube(v[j],ix),g,mpl.colormaps['viridis'],nc,k==0)
   ax.text(.5,1.01,names[k]+fr'     $\bar c^*={f[j]:.3f}$',transform=ax.transAxes,weight='bold',ha='center',fontsize=11)
   plane(b,cube(J[j],ix),'inferno',nj);b.set_xlabel(r'$x$ (μm)')
   if k==0:b.set_ylabel(r'$y$ (μm)')
  fig.canvas.draw();out.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:,:,:3].copy()).convert('P',palette=Image.Palette.ADAPTIVE,colors=240))
 p=F/'03_Matched_3D.gif';out[0].save(p,save_all=True,append_images=out[1:],duration=180,loop=0,disposal=2)
 save(A/'movie.json',dict(frames=count,first=times[0],last=times[count-1],max_J=M,code=sha(__file__),sha=sha(p),wall_s=time.time()-t,cpu_s=time.process_time()-a))
if __name__=='__main__':overview();movie()

