from charts import *
import matplotlib.colors as colors
from scipy.ndimage import maximum_filter,minimum_filter
def sections():
 z=np.load(V/'planes160.npz')
 with np.load(V/'fresh_bins.npz')as d:
  mag=lambda x:np.linalg.norm(x,axis=-1)
  allowance=mag(d['high']-d['low'])+mag(d['half']-d['low'])+.0063104
  u=np.full(32**3,np.nan);u[d['id']]=np.where(mag(d['high'])>11*allowance,1.,0.)
  local=u.reshape(32,32,32)
 case=load(V/'replay_case.json')
 assert case['case']=='D113F'
 f,axes=plt.subplots(3,4,figsize=(12.2,9.9))
 f.subplots_adjust(left=.082,right=.97,bottom=.15,top=.846,wspace=.24,hspace=.28)
 f.text(.036,.963,'Where the slot redirects lithium flow',weight='bold',size=18,va='top')
 f.text(.037,.924,f'D113F    /    simulated particle at 900 s    /    three sections through one network    /    160³ fields and {case["grid"]}³ reference decisions',size=10.8,color=grey)
 cuts=[80,72,85]
 limits=[]
 for k in ('C','J','H'):
  zall=np.hstack([(np.linalg.norm(z[k+str(i)],axis=2)if k!='C'else z[k+str(i)]).ravel()for i in range(3)])
  limits.append(np.nanpercentile(zall,[.2,99.8])if k=='C'else np.array([0,np.nanpercentile(zall,99.8)]))
 bounds=[np.array([np.floor(l/1000)*1000,np.ceil(h/1000)*1000])if i==0 else np.array([0,np.ceil(h*10)/10])for i,(l,h) in enumerate(limits)]
 images=[]
 for row,cut in enumerate(cuts):
  k=str(row);along=[s for s in range(3)if s!=row];i,j=along
  lab=z['labels'+k].T
  mask=np.where(lab>=0,lab,np.nan)
  center=(np.arange(160)+.5)*.025-2
  for col,name in enumerate(['C','J','H','test']):
   ax=axes[row,col]
   ax.set(facecolor='#edf1f3',xticks=[-2,0,2],yticks=[-2,0,2])
   if col==3:
    d=np.take(local,cut//5,axis=row).T
    img=ax.imshow(d,extent=(-2,2,-2,2),cmap=colors.ListedColormap(['#C7B7A4',teal]),origin='lower',interpolation='none',vmin=0,vmax=1)
   else:
    d=z[name+k];y=d.T if col==0 else np.linalg.norm(d,axis=2).T
    img=ax.imshow(y,cmap=['cividis','magma','viridis'][col],origin='lower',extent=(-2,2,-2,2),interpolation='none',vmin=bounds[col][0],vmax=bounds[col][1])
    if col==0:
     # Draw the actual discrete grain interfaces once. Do not contour categorical grain ID values.
     from matplotlib.collections import LineCollection
     lines=[]
     for dim in [0,1]:
      a,b=(lab[:-1,:],lab[1:,:])if dim==0 else (lab[:,:-1],lab[:,1:])
      r,c=np.where((a>=0)&(b>=0)&(a!=b))
      for rr,cc in zip(r,c):
       x=-2+.025*cc;y0=-2+.025*rr
       lines.append([(x,y0+.025),(x+.025,y0+.025)]if dim==0 else[(x+.025,y0),(x+.025,y0+.025)])
     ax.add_collection(LineCollection(lines,colors='white',linewidths=.5,alpha=.85))
    else:
     ii,jj=np.meshgrid(np.arange(6,160,11),np.arange(6,160,11),indexing='ij')
     vx,vy=d[ii,jj,i],d[ii,jj,j];r=np.hypot(vx,vy)
     good=r>max(bounds[col][1]*.035,.063104)
     ax.quiver(center[ii[good]],center[jj[good]],vx[good]/r[good],vy[good]/r[good],color='white',edgecolor=ink,linewidth=.24,width=.010,headwidth=3.4,headlength=3.8,scale=19,angles='xy',pivot='mid',zorder=4)
   if row==0:images.append(img);panel(ax,['a   Concentration  ·  M, O','b   Flux  ·  M, O','c   Interaction  ·  H','d   Local reference room'][col])
   if col==0:
    ax.set_ylabel('$'+'xyz'[j]+'$ (µm)')
    ax.text(-.30,.5,f'{"xyz"[row]} = {(cut+.5)*.025-2:+.4f} µm',transform=ax.transAxes,rotation=90,va='center',ha='center',weight='bold',color=grey,size=10)
   if col!=0:ax.set_yticklabels([])
   ax.set_xlabel('$'+'xyz'[i]+'$ (µm)',labelpad=0)
   ax.tick_params(labelsize=8.5,length=3,pad=3)
 for col,im in enumerate(images):
  k=axes[2,col].get_position()
  if col<3:
   bx=f.add_axes([k.x0+.007,.072,k.width-.014,.013]);bar=f.colorbar(im,cax=bx,orientation='horizontal',extend='both'if col==0 else'max')
   bar.ax.tick_params(labelsize=8.4);bar.set_label(['$c$ ('+conc+')','$|\\mathbf{J}|$ ('+flux+')','$|\\mathbf{H}|$ ('+flux+')'][col],size=9)
  else:
   for y,txt,color in [(.085,'Positive room',teal),(.06,'Unresolved','#C7B7A4'),(.035,'Outside common solid','#edf1f3')]:
    f.text(k.x0+.02,y,'■',color=color,size=14,va='center');f.text(k.x0+.042,y,txt,va='center',size=9)
 save(f,'04_sections','**Physical sections through a simulated slotted particle.** Rows show x-, y- and z-normal planes. In a, white boundaries show grain contacts beside the slot. In b and c, color gives full 3D magnitude on one shared scale per column. Equal-length arrows give the signed in-plane direction where it exceeds 3.5% of the color maximum and 0.063104 µmol m⁻² s⁻¹. The color scales use rounded outer percentiles and saturate extremes. d, The local 32³ registered signal exceeds eleven times its local mesh, time and floor allowance in teal. This diagnostic shows where there could be room for prediction error. It cannot replace the volume-weighted regional decision. The displayed particle was selected by ID before scoring. Sources are witness/planes160.npz and fresh_bins.npz.')
if __name__=='__main__':sections()
