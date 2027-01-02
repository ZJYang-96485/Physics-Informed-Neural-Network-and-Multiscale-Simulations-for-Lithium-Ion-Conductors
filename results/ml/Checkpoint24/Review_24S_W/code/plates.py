"""Recreate the four plates from compact evidence. Output to memory, one format per call."""
from common24 import *
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt,colors
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import AutoMinorLocator
from matplotlib.backends.backend_pdf import PdfPages
import base64
mpl.rcParams.update({'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'24S','font.size':9,'font.family':'DejaVu Sans',
 'axes.linewidth':.8,'axes.titleweight':'bold','axes.labelsize':9,'xtick.labelsize':8,'ytick.labelsize':8,
 'xtick.direction':'in','ytick.direction':'in','xtick.top':True,'ytick.right':True,'legend.frameon':False,'mathtext.fontset':'dejavusans',
 'figure.facecolor':'white','axes.labelcolor':'#162e47','axes.edgecolor':'#253e52','text.color':'#112e49','xtick.color':'#233c50','ytick.color':'#233c50'})
navy,blue,green,red,grey,gold='#112d47','#4469a5','#007d78','#b74820','#657988','#c7891f'
def frame(n,title,subtitle):
 f=plt.figure(figsize=(8.25,6.15))
 f.text(.055,.954,'24S FOUNDATIONS    /    MATERIALS AND PARTICLE TRANSPORT',fontsize=8,color=green,weight='bold')
 f.text(.955,.954,'24S    /    %02d'%n,ha='right',color=grey,weight='bold',fontsize=8)
 f.text(.055,.897,title,weight='bold',fontsize=15)
 f.text(.055,.857,subtitle,fontsize=9.15,color='#405d72')
 f.add_artist(Line2D([.055,.955],[.834,.834],lw=.8,color='#bfcdd3',transform=f.transFigure))
 return f
def footer(f,line1,line2):
 f.add_artist(Line2D([.055,.955],[.104,.104],lw=.8,color='#bfcdd3',transform=f.transFigure))
 f.text(.055,.067,line1,fontsize=8.5,weight='bold')
 f.text(.055,.036,line2,fontsize=8,color='#405d72')
 return f
def letter(f,x,y,a,label):
 f.text(x,y,a,weight='bold',fontsize=12,color=green)
 f.text(x+.027,y+.001,label,weight='bold',fontsize=10)
def lines(ax,g,L,alpha=.72):
 from matplotlib.collections import LineCollection
 out=[]
 for d in range(2):
  a,b=np.where(np.diff(g,axis=d)!=0)
  if d==0:out.extend([((i+1,j),(i+1,j+1))for i,j in zip(a,b)])
  else:out.extend([((i,j+1),(i+1,j+1))for i,j in zip(a,b)])
 if out:ax.add_collection(LineCollection(np.array(out)*L/len(g),lw=.42,colors=navy,alpha=alpha))
def geom():
 f=frame(1,'Pooled sizes agree while directional profiles diverge',
  'One measured NMC811 section and paired virtual sections at the same 50 nm pitch. Each square spans 4 µm.')
 maps=load(DATA/'map.json')['images'];cm=mpl.colormaps['viridis'].copy();cm.set_bad('#e7ebef')
 for i,(v,label) in enumerate(zip(maps,['Site 5 EBSD','Uniform sites','Weighted sites'])):
  x=.082+.277*i
  ax=f.add_axes([x,.480,.219,.294]);letter(f,x-.010,.790,'abc'[i],label)
  g=np.array(v['labels']);a=np.array(v['cx2'])[g];a[g<0]=np.nan
  im=ax.imshow(a.T,vmin=0,vmax=1,cmap=cm,extent=[0,4,0,4],origin='lower',interpolation='nearest')
  lines(ax,g,4)
  ax.set_xticks([0,2,4]);ax.set_yticks([0,2,4])
  ax.set_xlabel(r'$x$ (µm)',labelpad=0)
  if i==0:
   ax.set_ylabel(r'$y$ (µm)',labelpad=1)
   ax.add_patch(Rectangle((1.6,1.6),.8,.8,edgecolor='white',lw=2.6,facecolor='none'))
   ax.add_patch(Rectangle((1.6,1.6),.8,.8,edgecolor=red,lw=1.25,facecolor='none'))
  else:ax.set_yticklabels([])
 f.colorbar(im,cax=f.add_axes([.877,.494,.014,.263]),ticks=[0,.5,1]).set_label(r'$({\bf c}\cdot\hat{x})^2$')
 letter(f,.073,.366,'d','Profile diameter by section normal')
 ax=f.add_axes([.20,.178,.74,.16]);ref=np.array(load(DATA/'site.json')['primary']['diameter_um'])
 r=table(review/'tables/geo_summary.csv')
 q=np.array([[float(z['q'+k+'_um'])for k in ('10','50','90')]for n in ('pooled','x','y','z')for z in r if z['group']=='blind'and z['neighbors']=='4'and z['model']=='power'and z['axis']==n])
 ax.set(xlim=(.1,.93),ylim=(-.65,4.6));ax.set_yticks(range(5),['Normal z','Normal y','Normal x','Pooled','Site 5'])
 ax.set_xlabel('Area-equivalent profile diameter (µm)',labelpad=1)
 ax.axvspan(.90*ref[1],1.10*ref[1],color='#e1eeeb')
 for y,v in enumerate(np.vstack([q[::-1],ref])):
  c=[blue,blue,blue,green,navy][y]
  ax.plot([v[0],v[2]],[y,y],lw=1.2,c=c,marker='|',ms=6)
  ax.plot(v[1],y,'o',color=c,ms=5)
 ax.xaxis.set_minor_locator(AutoMinorLocator(2))
 return footer(f,'Only pooled sections met the size screen on both placements for all eight blind parents.',
  'Dots show Q50 and bars span Q10 to Q90. Shading marks the Q50 target. Grey pixels lack a label. The box marks the replay.')
def atoms():
 f=frame(2,'Hop geometry improves energy screening across chemistries',
  'Archived DFT profiles, Li₀.₇₅CoO₂ molecular dynamics and LiFePO₄ phase fields test different steps of the model.')
 d=load(DATA/'dft.json');r=d['scores'];v=load(DATA/'atom.json')
 letter(f,.061,.777,'a','Held parent means')
 ax=f.add_axes([.113,.489,.207,.258])
 y=[i['target']for i in r];p=[i['path']for i in r]
 ax.plot([0,6.0],[0,6.0],c=red,lw=1.5)
 ax.scatter(y,p,s=6,facecolors='none',edgecolors=navy,alpha=.58,lw=.53,rasterized=True)
 ax.set(xlim=(-.2,6),ylim=(-1.65,6),xticks=[0,2,4,6],yticks=[-1,0,2,4,6])
 ax.axhline(0,lw=.55,c=grey,ls='--');ax.set_xlabel('DFT mean span (eV)',labelpad=1);ax.set_ylabel('Predicted span (eV)',labelpad=0)
 letter(f,.432,.777,'b','Composition-held-out errors')
 ax=f.add_axes([.504,.489,.437,.258])
 for m,label,c,s in zip(('mean','median','composition','path'),('Mean','Median','Composition + symmetry','Planned hop'),(grey,gold,blue,green),('^','s','D','o')):
  yy=[x['metrics'][m]['mae']for x in d['folds']]
  ax.plot(range(1,6),yy,ls='-',lw=1,marker=s,color=c,label=label,ms=4.8)
 ax.set(xticks=range(1,6),ylim=(.26,.655));ax.set_xlabel('Fold',labelpad=1);ax.set_ylabel('Parent MAE (eV)',labelpad=0)
 ax.legend(loc='upper center',fontsize=7.4,ncol=2,columnspacing=.9,handlelength=1.4,handletextpad=.4)
 letter(f,.061,.374,'c','Li motion over four time blocks')
 ax=f.add_axes([.113,.187,.33,.159])
 for i,row in enumerate(v['trajectories']):
  u=np.array(row['blocks_2p5ps_diag_A2'])
  ax.plot(range(1,5),u.sum(1),marker=['o','s','D','^'][i],lw=1,c=[navy,green,red,blue][i],ms=4,label=str(row['seed']))
 ax.set_xticks(range(1,5));ax.set_ylabel('MSD (Å²)',labelpad=1);ax.set_xlabel('Block at 2.5 ps lag',labelpad=1)
 ax.set_ylim(0,ax.get_ylim()[1]*1.42);ax.legend(ncol=4,fontsize=7,handletextpad=.3,handlelength=1,columnspacing=.65,loc='upper center')
 letter(f,.526,.374,'d','Loss after remapping and lifting')
 ax=f.add_axes([.591,.187,.351,.159])
 for j,c in enumerate([blue,red]):
  rr=v['phase'][0]['frames']
  ax.plot([float(x['time'])for x in rr],[x['remap'][j]['lifted_rms']for x in rr],'-o',ms=3.2,lw=1.3,color=c,label=['24³','16³'][j])
 ax.set_ylabel('RMS filling error',labelpad=1);ax.set_xlabel('Reduced time',labelpad=1);ax.set_xticks([0,.02,.04,.06,.08]);ax.legend(fontsize=7.5,ncol=2,loc='lower right',handlelength=1.2)
 return footer(f,'The path model achieved 0.336 eV MAE over 867 parents. No profile qualified as a directional kinetic barrier.',
   'No persistent hops occurred in the four 20 ps trajectories. Both restrictions preserved inventory but lost spatial detail.')
def vector():
 f=frame(3,'Local transverse flow persists after current interruption',
   'Simulated Li flux in a 600 × 600 × 100 nm crop. History A, reactive right face and 25 nm cells.')
 z=load(DATA/'case_P240700mA.json')
 g=np.array(z['ids']).repeat(2,0).repeat(2,1).repeat(2,2)
 cm=colors.LinearSegmentedColormap.from_list('sign',['#143968','#276899','#99c6dc','#f7f6f3','#f4ad79','#c04b20','#7b221d'])
 for j in range(3):
  x=.087+.294*j
  letter(f,x-.019,.785,'abc'[j],r'$J_'+('xyz'[j])+r'$  (µmol m$^{-2}$ s$^{-1}$)')
  for i,e in enumerate(('240','242')):
   a=np.array(z['view_fine'][e]);w=a[...,1+j];v=(.32,.16,.1)[j]
   y=.542-.334*i;ax=f.add_axes([x,y,.172,.231])
   im=ax.imshow(w[:,:,1].T,origin='lower',extent=(0,600,0,600),cmap=cm,vmin=-v,vmax=v,interpolation='nearest')
   lines(ax,g[:,:,1],600,.62)
   ax.axhline(287.5,c='k',lw=.6,ls=(0,(3,3)),alpha=.67)
   ax.set_xticks([0,300,600]);ax.set_xticklabels([]);ax.set_yticks([0,300,600])
   if j:ax.set_yticklabels([])
   else:ax.set_ylabel(e+' s    ·    y (nm)',labelpad=1)
   ax=f.add_axes([x,y-.042,.172,.0385])
   ax.imshow(w[:,11,:].T,origin='lower',extent=[0,600,0,100],cmap=cm,vmin=-v,vmax=v,interpolation='nearest')
   lines(ax,g[:,11,:],600,.58);ax.set_ylim(0,100)
   ax.set_xticks([0,300,600]);ax.set_yticks([50])
   if not j:ax.set_yticklabels(['z'],weight='bold')
   else:ax.set_yticklabels([])
   if i==1:ax.set_xlabel('x (nm)',labelpad=0)
   else:ax.set_xticklabels([])
  cb=f.colorbar(im,cax=f.add_axes([x+.185,.294,.012,.387]),ticks=np.linspace(-v,v,5),format='%.2f')
  cb.ax.tick_params(labelsize=7.3)
 return footer(f,'Strips cut through y = 287.5 nm at the dashed line. The xy planes are at z = 37.5 nm. Dark lines mark grains.',
   'Each strip spans 0 to 100 nm in z. Blue is negative and orange is positive. Scales are fixed across times for each component.')
def prediction():
 f=frame(4,'Geometry improves lag prediction on the blind networks',
    'Frozen A minus B predictions at 240 s. Power and uniform cohorts each have eight independent parent networks.')
 models=['raw','offset','ridge','geometry_ridge']
 data=table(review/'tables/ml_metrics.csv')
 for j,(label,key,factor,units) in enumerate([('Surface lithium lag','lag_mol_m3',1,r'MAE (mol m$^{-3}$)'),('Top 5% outward current','hot5_A_m2',1e6,r'MAE (µA m$^{-2}$)')]):
  x=.108+.477*j
  letter(f,x-.04,.776,'ab'[j],label);ax=f.add_axes([x,.535,.36,.212])
  for i,(group,c) in enumerate([('blind',green),('shift',blue)]):
   yy=[factor*float(next(r['mae']for r in data if (r['metric'],r['group'],r['method'])==(key,group,m)))for m in models]
   ax.bar(np.arange(4)+.18*(2*i-1),yy,width=.345,color=c,label=['Blind power','Uniform shift'][i])
  ax.set_xticks(range(4),['Coarse','Offset','Scalar','Geometry'],fontsize=7.5);ax.set_ylabel(units)
  ax.set_ylim(0,ax.get_ylim()[1]*1.29);ax.yaxis.set_minor_locator(AutoMinorLocator(2))
  ax.legend(fontsize=7.7,ncol=2,loc='upper center',handlelength=1,columnspacing=.8)
 letters=['c','d']
 rows=table(review/'tables/field_tests.csv')
 for j,e in enumerate(('240','242')):
  x=.108+.477*j
  letter(f,x-.04,.423,letters[j],e+' s'+(' at load' if not j else ' during rest'))
  ax=f.add_axes([x,.19,.36,.211])
  for i,g in enumerate(('blind','shift')):
   z=[r for r in rows if r['event']==e and r['family']==g and r['check']=='mesh']
   for t,r in enumerate(z):
    yy=[float(r[k]) for k in ('pct','z_pct')]
    xx=i*2.7+np.array([0,1])+(t-7.5)*.028
    ax.plot(xx,yy,c='#bdcdd3',lw=.65)
    ax.scatter(xx,yy,c=[grey,[green,blue][i]],s=11,zorder=4)
   ax.hlines([5,10],[i*2.7-.38,i*2.7+.62],[i*2.7+.38,i*2.7+1.38],linestyles='--',lw=1.15,color=red)
  ax.set_xticks([0,1,2.7,3.7],['Vector',r'$J_z$']*2,fontsize=8)
  ax.set_ylim(0,ax.get_ylim()[1]*1.14)
  for xc,label,c in [(.225,'Blind',green),(.782,'Shift',blue)]:ax.text(xc,.91,label,transform=ax.transAxes,ha='center',color=c,fontsize=8,weight='bold')
  ax.set_ylabel('Discrepancy (%)',labelpad=1);ax.set_xlabel('50 versus 25 nm grid',labelpad=1)
 return footer(f,'The lag gain is smaller than numerical sensitivity. The current correction deteriorates on the shifted geometries.',
   'Lines join the two errors per history. Red dashes mark the 5% vector and 10% component screens. See tables for weak signals.')
def dose():
 f=frame(5,'Equal mean filling permits different local fields',
    'Simulated filling at 240 s for the Site 5 extrusion and a synthetic crop. Both use history A and 100 nm depth.')
 arr=[]
 for i,(case,title,L) in enumerate([('original','Site 5 labels',.8),('P240700m','Power diagram',.6)]):
  z=load(DATA/('case_'+case+'A.json'));arr.append(z)
  g=np.array(z['ids']).repeat(2,0).repeat(2,1).repeat(2,2)
  a=np.array(z['view_fine']['240'])
  x=.110+.294*i;w=.224*L/.8;h=.30*L/.8
  letter(f,x-.029,.785,'ab'[i],title)
  ax=f.add_axes([x,.461,w,h])
  im=ax.imshow(a[:,:,1,0].T,origin='lower',extent=(0,L,0,L),vmin=.7924,vmax=.7937,cmap='cividis',interpolation='nearest')
  lines(ax,g[:,:,1],L)
  ax.set_xticks(np.arange(0,L+.001,.2));ax.set_yticks(np.arange(0,L+.001,.2))
  ax.set_xlabel('x (µm)',labelpad=1)
  if not i:ax.set_ylabel('y (µm)',labelpad=1)
 f.colorbar(im,cax=f.add_axes([.624,.468,.017,.28]),format='%.4f').set_label('Li site fraction')
 ax=f.add_axes([.81,.466,.136,.274]);letter(f,.785,.785,'c','Loading')
 ax.plot([0,90,90,180,180,240,240,360],[1,1,.25,.25,.5,.5,0,0],c=blue,lw=1.6)
 ax.set(xticks=[0,180,360],yticks=[0,.5,1],ylim=(-.08,1.1))
 ax.set_xlabel('Time (s)',labelpad=1);ax.set_ylabel('Drive (mA)',labelpad=0)
 letter(f,.088,.35,'d','Surface response over the numerical pulse')
 ax=f.add_axes([.122,.18,.824,.142])
 for z,col,name in zip(arr,(green,blue),('Site 5 extrusion','Power diagram')):
  t,I,V=np.array(z['history_s_mA_uV']).T
  ax.plot(t,V/1000,color=col,lw=1.25,label=name)
 ax.axvline(240,lw=.75,c=grey,ls='--');ax.set_xticks([0,90,180,240,300,360])
 ax.set(xlim=(0,360),ylim=(0,4.4))
 ax.set_xlabel('Time (s)',labelpad=0);ax.set_ylabel('Rise (mV)',labelpad=1)
 ax.legend(ncol=1,fontsize=7.7,loc='upper right')
 return footer(f,'Both means reach 0.793207 at interruption. Size, orientation, interfaces and volume per active area differ.',
  'Maps use the 25 nm grid at z = 37.5 nm. The 50 nm histories show particle potential. Applied drive is scaled by active volume.')
def render(which,fmt):
 fs=[geom,atoms,vector,prediction,dose]
 buf=io.BytesIO()
 if fmt=='pdf':
  with PdfPages(buf,metadata={'CreationDate':None,'Title':'24S | Evidence for particle transport','Author':'Senior Design'})as pdf:
   for fun in fs:
    fig=fun();pdf.savefig(fig,dpi=350);plt.close(fig)
 else:
  fig=fs[which-1]();fig.savefig(buf,format=fmt,dpi=350,metadata={'Date':None} if fmt=='svg'else None)
  plt.close(fig)
 return buf.getvalue()
if __name__=='__main__':
 b=render(int(sys.argv[1]),sys.argv[2]);print(base64.b64encode(b).decode())
