from style import *
from matplotlib.collections import PolyCollection
from matplotlib.cm import ScalarMappable
from matplotlib.colors import ListedColormap
basis=np.array([.82,-.53,.34]);basis/=np.linalg.norm(basis)
right=np.cross([0.,0.,1.],basis);right/=np.linalg.norm(right);up=np.cross(basis,right)
proj=np.column_stack([right,up])
def surfaces(p,n,e):
 source=tab/f'view_{p}_{n}_{e}.npz'
 if not source.exists():
  path=F/f'cuts/{p}_{n}_{e}.npz'
  source0=F/f'input/inputs/{p}_4_narrow_{n}.npz'
  with np.load(path) as z,np.load(source0) as g:
   a=g['labels'];ax=g['axis'];m=a>=0;m[n//2:]=False
   ids=z['ids'];index=np.full(m.size,-1,'i');index[ids]=np.arange(len(ids));index=index.reshape(m.shape)
   xyz=[];indices=[]
   for j in range(3):
    for sign in [1,-1]:
     nb=np.roll(m,-sign,axis=j);sl=[slice(None)]*3;sl[j]=-1 if sign>0 else 0;nb[tuple(sl)]=False
     h=m&~nb;q=np.argwhere(h);i=index[h];assert i.min()>=0
     xyz.append(np.c_[q,np.full(len(q),(j+1)*sign)]);indices.append(i)
   faces=np.vstack(xyz).astype('i2');ix=np.concatenate(indices)
   q0=np.stack([z[k] for k in ['Rb_B','Rb_O','M_B','M_O']])
   np.savez_compressed(source,faces=faces,ix=ix,fields=q0,grain=z['grain'],ids=ids,axes=ax,original=sha(path),geom=sha(source0))
 with np.load(source) as z:return dict(z)
def signed(p,n,e,s,name):
 q=s['fields'].astype(float)
 d=63.104*(q[2:,:,1:]-q[:2,:,1:]);v=np.concatenate([d,(d[1]-d[0])[None,:]])
 base=s['faces'];good=np.isin(base[:,3],[1,-2,3]);xyz=base[good];idx=s['ix'][good]
 k=abs(xyz[:,3])-1
 cent=xyz[:,:3].astype(float)+.5;cent[np.arange(len(k)),k]+=.5*np.sign(xyz[:,3])
 order=np.argsort(cent@basis)
 face=(cent*4/n-2)@proj;unit=np.stack([np.delete(np.eye(3),j,axis=0) for j in range(3)])
 corners=face[:,None,:]+(np.array([[1,1],[-1,1],[-1,-1],[1,-1]])@unit[k]@proj)*(2.014/n)
 norm=colors.Normalize(-.6,.6,clip=True)
 f=plt.figure(figsize=(9.1,8.33));records=[]
 for i,kind in enumerate(['Blocked','Open','Open − blocked']):
  for j,sym in enumerate('xyz'):
   y=v[i,idx,j];index=i*3+j;ax=f.add_axes([.012+.329*j,.678-.292*i,.323,.259])
   ax.add_collection(PolyCollection(corners[order],facecolors=div(norm(y[order])),antialiased=False,edgecolor='none',rasterized=True))
   ax.set(xlim=(-3.06,2.02),ylim=(-2.23,2.64),aspect='equal');ax.set_axis_off()
   ax.text(.01,1.005,ascii_lowercase[index]+f'   {kind}   '+r'$\Delta J_'+sym+'$',transform=ax.transAxes,weight='bold',size=11.8)
   if not index:
    for a0,k0 in zip(proj,'xyz'):
     orig=np.array([-2.66,-1.66]);tip=orig+a0*.54
     ax.annotate('',tip,orig,arrowprops=dict(arrowstyle='-|>',color=ink,lw=1.1,shrinkA=0,shrinkB=0))
     ax.text(*(orig+.75*a0),k0,size=9.2,ha='center',va='center',fontstyle='italic')
   if index==2:
    ax.plot([.86,1.86],[-1.98]*2,color=ink,lw=2.4)
    ax.text(1.36,-1.86,'1 µm',ha='center',va='bottom',size=9.5)
   records.append(dict(source='view_'+p+'_'+str(n)+'_'+e,original=str(s['original']),case=p,n=n,event=e,wall=kind,axis=sym,scale=.6,clipped_face_fraction=np.mean(abs(y)>.6),peak=abs(y).max()))
 cb=f.colorbar(ScalarMappable(norm=norm,cmap=div),cax=f.add_axes([.245,.069,.51,.019]),orientation='horizontal',extend='both',ticks=np.linspace(-.6,.6,7))
 cb.set_label(r'History difference, $\Delta J=J_{\rm M}-J_{\rm Rb}$ ($\rm \mu mol\,m^{-2}\,s^{-1}$)',labelpad=3)
 f.text(.022,.06,f'{p}   /   900 s',fontsize=11,weight='bold')
 f.text(.983,.06,f'{n}³   /   simulation',ha='right',fontsize=10.3,color=gray)
 finish(f,name,pd.DataFrame(records))
def plane(s,n):
 idx=np.flatnonzero(s['ids']//n**2==n//2-1);ids=s['ids'][idx]%(n**2)
 def draw(x):
  v=np.full(n*n,np.nan);v[ids]=x[idx];return v.reshape(n,n).T
 return draw
def maps(p,n,s):
 draw=plane(s,n)
 q=s['fields'].astype(float)[:,:,0]*63104
 xx=q[2:]-q[:2]
 f,axs=plt.subplots(2,3,figsize=(9.4,6.54));f.subplots_adjust(left=.073,right=.985,bottom=.19,top=.94,wspace=.12,hspace=.24)
 records=[]
 for i,w in enumerate(['Blocked','Open']):
  for j,hs in enumerate(['Rb','M','M − Rb']):
   ax=axs[i,j];k=i+2*j if j<2 else i
   arr=draw(q[k]/1000 if j<2 else xx[k]);cmap,norm=(mag,colors.Normalize(22,38)) if j<2 else (div,colors.Normalize(-300,300))
   ax.imshow(arr,origin='lower',extent=[-2,2,-2,2],cmap=cmap,norm=norm,interpolation='nearest')
   ax.set_xticks([-2,-1,0,1,2]);ax.set_yticks([-2,-1,0,1,2]);label(ax,i*3+j,w+'   /   '+hs)
   if not j:ax.set_ylabel('$z$ (µm)')
   else:ax.tick_params(labelleft=False)
   if i:ax.set_xlabel('$y$ (µm)',labelpad=1)
   else:ax.tick_params(labelbottom=False)
   ax.tick_params(direction='out',top=False,right=False,length=3)
   records.append(dict(parent=p,n=n,wall=w,hist=hs,minimum=np.nanmin(arr),maximum=np.nanmax(arr),x_um=-2/n,units='kmol/m3' if j<2 else 'mol/m3',source=str(s['original'])))
 for loc,cm,lim,title,values in [([.137,.066,.476,.022],mag,(22,38),r'Lithium concentration ($\rm kmol\,m^{-3}$)',[22,26,30,34,38]),([.717,.066,.24,.022],div,(-300,300),r'Change ($\rm mol\,m^{-3}$)',[-300,-150,0,150,300])]:
  cb=f.colorbar(ScalarMappable(norm=colors.Normalize(*lim),cmap=cm),cax=f.add_axes(loc),orientation='horizontal',ticks=values);cb.set_label(title,labelpad=2)
 finish(f,'02_Sections',pd.DataFrame(records))
def design(p,n,s):
 data=get('Drive');a=data[data.dt==5];fig,axs=frame(2,2,w=9.3,h=6.95)
 ax=axs[0,0]
 ax.axvspan(800,900,color=lt)
 for k,c,ls in [('Rb',ink,'-'),('M',red,'--')]:
  ax.plot(a.t,100*a['q_'+k],color=c,ls=ls,label='Reference Rb' if k=='Rb' else 'Modified M')
 ax.legend(loc='upper left');label(ax,0,'Prescribed lithium removal');style(ax,'Time (s)','Cumulative loss (% of site capacity)');ax.set_xlim(-5,907)
 ax=axs[0,1];y=100*(a.q_M-a.q_Rb)
 ax.axvspan(800,900,color=lt);ax.fill_between(a.t,0,y,color=teal,alpha=.12);ax.plot(a.t,y,color=teal)
 ax.plot(a.t,100*(a.q_W-a.q_Rb),color=purple,ls='--',label='W');ax.legend(handles=key(['M','W'],[teal,purple],['-','--']),loc='lower right',ncol=2);ax.set_ylim(-1.1,1.6);ax.set_xlim(-5,907)
 ax.annotate('Same forcing\\nfrom 800 s'.replace('\\n','\n'),(845,.03),(708,1.17),arrowprops=dict(arrowstyle='->',color=ink),ha='center',fontsize=10)
 label(ax,1,'Inventory difference');style(ax,'Time (s)','Excess loss, vs Rb (percentage points)')
 for j,t in enumerate(['R','F']):
  pp=p[:3]+t;u=surfaces(pp,n,'deadline');ax=axs[1,j];draw=plane(u,n)
  labels=draw(u['grain']);axis=draw(u['axes'][u['grain']])
  ax.imshow(axis,origin='lower',extent=(-2,2,-2,2),interpolation='nearest',cmap=ListedColormap([cobalt,teal,'#D69236']),vmin=-.5,vmax=2.5)
  # Individual grain boundaries from adjacent registered pixels.
  from matplotlib.collections import LineCollection
  for dr in (0,1):
   aa,bb=np.moveaxis(labels,dr,0)[:-1],np.moveaxis(labels,dr,0)[1:]
   idx=np.array(np.where(np.isfinite(aa)&np.isfinite(bb)&(aa!=bb))).T
   e0=idx[:,::-1] if dr==0 else idx;e1=e0.copy();e1[:,1-dr]+=1;e2=e1.copy();e2[:,dr]+=1
   ax.add_collection(LineCollection(np.stack([e1,e2],axis=1)*4/n-2,color='white',lw=.75))
  label(ax,j+2,'Random axes, R' if not j else 'Radial preference, F')
  ax.set_xlabel('$y$ (µm)');ax.set_ylabel('$z$ (µm)');ax.set_xticks(range(-2,3));ax.set_yticks(range(-2,3))
  ax.tick_params(top=False,right=False,direction='out',length=3)
  ax.legend(handles=[Patch(color=c,label='$'+k+'$') for c,k in zip([cobalt,teal,'#D69236'],'xyz')],loc='center left',bbox_to_anchor=(1.01,.5),title='Slow axis',handlelength=1.1)
 finish(fig,'01_Loading_and_grains',data)
if __name__=='__main__':
 levels=get('primary/Levels')
 q=levels.query("parent=='D45' and panel=='M' and t==900")
 assert q.admitted.all()
 n=int(q.n.iloc[0]);p='D45R'
 s=surfaces(p,n,'deadline')
 design(p,n,s);maps(p,n,s);signed(p,n,'deadline',s,'03_Signed_D45R')
 for e in ['join','tail']:surfaces(p,n,e)
 if (R/'Counterexample.csv').exists():
  a=get('Counterexample').iloc[0];p=a['p'];n=int(a['n']);s=surfaces(p,n,'deadline');signed(p,n,'deadline',s,'04_Signed_counterexample')
