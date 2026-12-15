from core import *
import numpy as np,pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.ticker import AutoMinorLocator,MultipleLocator,FormatStrFormatter
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.collections import PolyCollection
from PIL import Image
from io import BytesIO
F=X/'figures';F.mkdir(exist_ok=True);preview=B/'review';preview.mkdir(exist_ok=True)
navy='#122f4a';blue='#116b9b';ink='#172633';teal='#00796c';orange='#cb5127';grey='#627682';lilac='#79539b';sand='#fff1dc'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'mathtext.fontset':'dejavusans','text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':ink,'axes.linewidth':1.1,'axes.labelsize':10,'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlepad':8,'axes.titlesize':10.5,'xtick.direction':'in','ytick.direction':'in','xtick.top':True,'ytick.right':True,'xtick.major.size':4.6,'ytick.major.size':4.6,'xtick.major.width':1.1,'ytick.major.width':1.1,'xtick.minor.size':2.4,'ytick.minor.size':2.4,'xtick.minor.width':.8,'ytick.minor.width':.8,'xtick.color':ink,'ytick.color':ink,'svg.fonttype':'none','pdf.fonttype':42,'legend.frameon':False,'legend.fontsize':8,'axes.unicode_minus':True})
def readtab(k):return pd.read_csv(D/(k+'.csv'))
def title(ax,s,l):
 ax.set_title(s,loc='left',x=.09)
 ax.annotate(l,(0,1),xycoords='axes fraction',xytext=(0,8),textcoords='offset points',fontsize=11.5,fontweight='bold',color=teal)
def minor(a,n=2):
 a.xaxis.set_minor_locator(AutoMinorLocator(n));a.yaxis.set_minor_locator(AutoMinorLocator(n))
def savefig(fig,s):
 for ext in ['pdf','svg','png']:
  fig.savefig(F/(s+'.'+ext),dpi=400,facecolor='white')
 fig.savefig(preview/(s+'.png'),dpi=130,facecolor='white')
 plt.close(fig)

def frame(a):
 a.tick_params(axis='both',labelsize=8.5,pad=4);minor(a)
def twopanel(ratio=1):
 fig=plt.figure(figsize=(7.7,3.45))
 grid=fig.add_gridspec(1,2,left=.107,right=.974,bottom=.195,top=.849,wspace=.42,width_ratios=[1,ratio])
 ax=[fig.add_subplot(grid[j]) for j in range(2)]
 return fig,ax
def cell():
 v=readtab('experimental_scores').query("scope=='all' and source=='raw'")
 r=readtab('Raju_contrasts')
 fig,(a,b)=twopanel(1.08)
 for tag,col,mark,dy in [('charge',blue,'o',-.11),('discharge',orange,'s',.11)]:
  u=v[v.branch==tag].set_index('model').loc[['median','linear_interp','ridge','GP']]
  y=np.arange(4)+dy;a.plot(u.MAE_dex,y,ls='',marker=mark,mfc='white',mec=col,mew=1.6,ms=6,label=tag.capitalize())
  q=r[r.branch==tag];b.errorbar(q.slot,q.difference_dex,yerr=q.half_width,fmt=mark,color=col,capsize=3,lw=1.25,ms=6,mfc='white',mew=1.5,zorder=3)
 a.set(xlabel='Cell 2 mean absolute error (dex)',xlim=(.112,.176),ylim=(3.46,-.49))
 a.set_yticks(range(4),['Median','Linear','Ridge','GP']);a.set_xticks([.12,.14,.16])
 a.legend(loc='upper center',ncol=2,bbox_to_anchor=(.50,-.23),handletextpad=.3,columnspacing=1)
 title(a,'Voltage-only transfer','a')
 a.xaxis.set_minor_locator(AutoMinorLocator(4))
 b.axhline(0,color=ink,lw=1.1,ls='--')
 b.set(xlabel=r'Li removed, $x$ (fraction)',ylabel=r'$\log_{10}(D_{\rm SC}/D_{\rm PC})$ (dex)',xlim=(0,.74),ylim=(-.32,1.85),yticks=[0,.5,1,1.5])
 b.set_xticks([0,.2,.4,.6]);b.text(.705,1.65,'25% porosity',ha='right',va='top',fontsize=8.8)
 b.text(.385,-.21,'Equal apparent diffusivity',ha='center',fontsize=8,color=grey)
 frame(b);title(b,'Matched composition','b')
 fig.get_axes()[0].set_position([.107,.275,.345,.575]);fig.get_axes()[1].set_position([.602,.275,.372,.575])
 # Keep the shared key within the canvas.
 a.get_legend().set_bbox_to_anchor((1.24,-.285))
 savefig(fig,'01_Cell_and_class')
def experiment():
 fig=plt.figure(figsize=(7.8,5.8))
 gs=fig.add_gridspec(2,2,left=.107,right=.956,bottom=.107,top=.93,height_ratios=[1,1],wspace=.37,hspace=.55)
 a,b,c,d=[fig.add_subplot(v) for v in gs]
 samples=readtab('retrospective_depth').query("key=='ai' and (source!='slab' or (D_um2_s==.01 and n==160 and fwhm_um==.841))")
 raw=readtab('profile_ai').values;M=samples.time_min.max()
 cmap=LinearSegmentedColormap.from_list('signed',['#155e92','#f4f6f4','#bc4426'])
 im=a.imshow(raw,aspect='auto',interpolation='none',extent=[0,1,5,0],cmap=cmap,vmin=-1,vmax=1)
 a.set_ylabel('Depth (µm)');a.set_yticks([0,1,2,3,4,5])
 bar=a.inset_axes([1.045,.04,.038,.92]);cb=fig.colorbar(im,cax=bar,ticks=[-1,0,1]);cb.ax.tick_params(length=2,pad=2,labelsize=8)
 title(a,'2C optical response','a')
 q=samples[samples.source=='observation']
 for field,marker,col in [('edge','o',teal),('core','s',orange)]:
  b.plot(q.time_min/M,q[field],color=col,marker=marker,ms=3.6,mfc='white',mew=1.1,label='Outer planes' if field=='edge' else 'Center',lw=1.3)
 b.set(ylabel='Normalized intensity (a.u.)',ylim=(-1.1,1.14),yticks=[-1,-.5,0,.5,1])
 b.axhline(0,color=grey,lw=.7,zorder=0);title(b,'Regional signal','b')
 b.legend(ncol=2,loc='lower center',bbox_to_anchor=(.5,.004),handlelength=1.25,handletextpad=.42,columnspacing=1.1,fontsize=7.7)
 b.set_ylim(-1.49,1.19)
 for label,col,style in [('uniform',ink,'--'),('slab',orange,'-'),('observation',blue,'o-')]:
  f=samples[samples.source==label]
  c.plot(f.time_min/M,f.contrast,style,color=col,ms=3.7,mfc='white',mew=1.2,lw=1.3,label={'uniform':'Uniform','slab':'Slab proxy','observation':'Optical'}[label])
 c.set(ylabel='Outer − center (a.u.)',ylim=(-1.62,1.98),yticks=[-1,0,1])
 c.legend(loc='upper center',ncol=3,handlelength=1.4,columnspacing=.85,handletextpad=.3,fontsize=7.4)
 title(c,'Contrast after sign audit','c')
 for ax in [a,b,c]:
  ax.set(xlim=(0,1),xlabel='Cycle fraction (−)');ax.set_xticks([0,.25,.50,.75,1]);ax.axvline(.5,ls=':',lw=1,color=grey);frame(ax)
 d.axhspan(-1,1,color='#e7ecef',zorder=0);d.axhline(0,lw=.8,color=ink)
 ss=readtab('optical_summary')
 for i,(tag,col,m) in enumerate([('charge',blue,'o'),('discharge',orange,'s')]):
  q=ss.query('branch==@tag').sort_values('rate');xx=np.arange(3)+(-.105 if i==0 else .105)
  d.vlines(xx,q['min']/q.sample_min,q['max']/q.sample_min,color=col,lw=1.4)
  d.plot(xx,q.delay_frames,ls='',mfc='white',mec=col,marker=m,mew=1.4,ms=5.7,label=tag.capitalize())
 d.set(xlim=(-.5,2.5),ylim=(-2.6,13),yticks=[0,3,6,9,12],ylabel='Center delay (frames)',xlabel='Cycling rate (C)')
 d.set_xticks(range(3),['0.5','1','2']);d.yaxis.set_minor_locator(AutoMinorLocator(3));d.legend(loc='upper right',fontsize=8,handletextpad=.35)
 title(d,'Optical timing sensitivity','d')
 savefig(fig,'02_Depth_response')
def onset():
 fig=plt.figure(figsize=(7.85,5.95))
 gs=fig.add_gridspec(2,2,left=.11,right=.959,bottom=.119,top=.924,wspace=.365,hspace=.59)
 a,b,c,d=[fig.add_subplot(v) for v in gs]
 v=readtab('oblique_control').query('n==32 and t==.00125')
 for corr,col,marker,lab in [(False,grey,'s','Original'),(True,blue,'o','Corrected')]:
  u=v.query('repair==@corr').sort_values('dt')
  a.plot(1000*u['dt'],100*u.J_L2,marker=marker,mfc='white',color=col,ms=6,mew=1.4,lw=1.45,label=lab)
 a.axhline(10,color=orange,ls='--',lw=1.2,zorder=0);a.set(xlabel=r'Time step, $10^3\,\Delta t^*$ (−)',ylabel='Vector error, relative L² (%)',ylim=(0,26),xlim=(.18,1.38))
 a.set_xticks([.3125,.625,1.25],['0.313','0.625','1.250']);a.yaxis.set_minor_locator(AutoMinorLocator(2));title(a,'Analytical startup','a')
 a.legend(loc='upper left',handlelength=1.5)
 b.axhline(10,color=orange,ls='--',lw=1.2,label='10% limit')
 q=readtab('early_comparison').query("key=='R06_12' and n==32 and dt==.00125")
 for corr,col,m in [(False,grey,'s'),(True,blue,'o')]:
  u=q[q.raw!=corr].sort_values('t')
  b.plot(1000*u.t,100*u.J_L2,marker=m,color=col,mfc='white',ms=6,mew=1.4,lw=1.45)
 b.set(xlabel=r'Observation time, $10^3\,t^*$ (−)',ylabel='Vector change, relative L² (%)',xlim=(.25,10.7),ylim=(0,26))
 b.set_xticks([1.25,2.5,5,7.5,10],['1.25','2.50','5.00','7.50','10.00']);b.legend(loc='upper right');b.yaxis.set_minor_locator(AutoMinorLocator(2))
 title(b,'Largest startup repair','b')
 u=readtab('startup_resolution').query("key=='R06_12' and state=='start'")
 v=readtab('large_startup').query("state=='start'")
 g=pd.concat([u[u.axis=='mesh'],v[v.axis=='doubling'],u[u.axis=='time'],v[v.axis=='time']])
 c.axhline(10,color=orange,ls='--',lw=1.2)
 for k,(s,mark,col,text) in enumerate([('c_L2','o',teal,'Concentration'),('J_L2','s',blue,'Flux')]):
  c.plot(np.arange(4)+(k-.5)*.22,100*g[s],marker=mark,ls='',color=col,mfc='white',ms=6,mew=1.5,label=text)
 c.set(ylabel='Relative L² change (%)',ylim=(0,26),xlim=(-.45,3.45))
 c.set_xticks(range(4),['32→64','64→128','64³','128³']);c.tick_params(axis='x',labelsize=8.5)
 c.axvline(1.5,color='#a0adb3',lw=.7);c.set_xlabel('Mesh doubling       Step halving')
 c.legend(loc='upper right',handletextpad=.4,fontsize=7.6)
 title(c,'First field check','c');c.yaxis.set_minor_locator(AutoMinorLocator(2))
 u=readtab('early_comparison').query("key=='R06_12' and n==32 and dt==.00125")
 for corr,col,m,lab in [(False,grey,'s','Original'),(True,blue,'o','Corrected')]:
  q=u[u.raw!=corr].sort_values('t')
  d.plot(1000*q.t,100*q.intake_rel,marker=m,color=col,mfc='white',ms=6,mew=1.4,lw=1.45,label=lab)
 d.axhline(0,color=ink,lw=.8)
 d.set(xlabel=r'Observation time, $10^3\,t^*$ (−)',ylabel='Uptake difference (%)',ylim=(-2,.42),xlim=(.25,10.7))
 d.set_xticks([1.25,2.5,5,7.5,10],['1.25','2.50','5.00','7.50','10.00'])
 d.legend(loc='lower right',handlelength=1.5)
 title(d,'Integrated uptake','d');d.yaxis.set_minor_locator(AutoMinorLocator(2))
 savefig(fig,'03_Startup_flux')


def rank(phase='reserved'):
 z=readtab('margins');z=z[z.phase==phase]
 if z.empty:return
 fig=plt.figure(figsize=(7.85,6.05));gs=fig.add_gridspec(2,2,left=.114,right=.961,bottom=.14,top=.923,wspace=.35,hspace=.60)
 for j,(ax,s,desc,lab) in enumerate(zip([fig.add_subplot(x) for x in gs],['cap','peak','fill20','fill80'],['Directional conductance','Peak spread','Spread at 20% fill','Spread at 80% fill'],'abcd')):
  g=z[z.state==s];groups=['one_third','reference','triple']
  ax.axhline(0,color=ink,lw=.9,zorder=0)
  heights=[]
  for k,v in enumerate(groups):
   q=g[g.rn_level==v].sort_values('block');n=len(q)
   x=k+np.linspace(-.32,.32,n);gaps=q.gap.to_numpy()*1000;env=q.movement.to_numpy()*1000
   heights.extend(abs(gaps)+env)
   for d,col,marker in [('abstain',grey,'o'),('sign flip',grey,'o'),('ineligible',lilac,'x'),('positive',blue,'^'),('negative',orange,'v')]:
    take=(q.decision==d).to_numpy()
    if not any(take):continue
    ax.vlines(x[take],(gaps-env)[take],(gaps+env)[take],color=col,alpha=.59,lw=.72)
    ax.plot(x[take],gaps[take],marker,ms=3.4 if n>=20 else 4.6,color=col,mew=.78,mfc='white' if marker=='o' else col)
   counts=[int((q.decision==t).sum()) for t in ['positive','negative']]
   ax.text(k,.95,f'{counts[0]} / {counts[1]} / {n-sum(counts)}',transform=ax.get_xaxis_transform(),va='top',ha='center',fontsize=7.8,color=ink)
  top=max(heights)
  ax.set(xlim=(-.54,2.54),ylim=(min(0,1000*(g.gap-g.movement).min())-.10*top,max(0,1000*(g.gap+g.movement).max())+.46*top))
  if j==0:ax.set_ylabel(r'$10^3\,\Delta G^*$ (−)')
  else:ax.set_ylabel(r'$10^3\,\Delta \sigma_{c^*}$ (−)')
  ax.set_xticks(range(3),['0.02','0.06','0.18']);ax.yaxis.set_minor_locator(AutoMinorLocator(2))
  if j>1:ax.set_xlabel(r'Normal resistance, $\beta$ (−)')
  title(ax,desc,lab)
 handles=[Line2D([],[],color=c,marker=m,ls='',ms=5,mfc=c if m!='o' else 'white') for m,c in [('^',blue),('v',orange),('o',grey)]]
 fig.legend(handles,['Positive   V9430 (a) or U12 (b–d)','Negative   V9548','Unresolved'],loc='lower center',bbox_to_anchor=(.52,.004),ncol=3,handletextpad=.3,columnspacing=1.6)
 savefig(fig,'05_Resistance_and_rank')
def lengths():
 q=readtab('clock');v=readtab('exchange');families=['V9430','V9548','U12'];labs=['Axial','Radial','Equiaxed']
 colors=[blue,orange,teal];markers=['o','s','^']
 fig=plt.figure(figsize=(7.75,5.85));gs=fig.add_gridspec(2,2,left=.106,right=.96,bottom=.14,top=.926,wspace=.35,hspace=.53)
 a,b,c,d=[fig.add_subplot(i) for i in gs]
 size=sorted(q.L.unique());xx=np.arange(len(size))
 for k in range(3):
  g=q[q.design==families[k]]
  col=colors[k];m=markers[k]
  for access in ['sealed','connected']:
   u=g[g.access==access].groupby('L')
   for ax,qty in [(a,'fine'),(b,'clock')]:
    ax.errorbar(xx+(k-1)*.085,u[qty].mean(),yerr=u[qty].std(),marker=m,color=col,ls='-' if access=='sealed' else '--',ms=5,lw=1.18,mfc=col if access=='sealed' else 'white',capsize=2.2,elinewidth=1.)
  for ax,measure in [(c,'time_change_pct'),(d,'change_pct')]:
   u=v[(v.design_template==families[k])&(v.state=='fill80')]
   for bl,t in u.groupby('block'):
    ax.plot(xx+(k-1)*.16,t.sort_values('box_um')[measure],m,ms=4.1,mfc='white',mec=col,mew=1.)
   w=u.groupby('box_um')[measure].mean().values
   ax.hlines(w,xx+(k-1)*.16-.07,xx+(k-1)*.16+.07,lw=1.5,color=col)
 for ax,l,lab,desc in zip([a,b,c,d],'abcd',[r'$t^*_{80}$ (−)',r'$t^*_{80} L^2$ (µm²)','Time change (%)','Spread change (%)'],['Normalized uptake time','Length-scaled time','Opening the slot','Spread at 80% fill']):
  title(ax,desc,l);ax.set(xlim=(-.45,len(xx)-.55),ylabel=lab,xlabel=r'Box length, $L$ (µm)');ax.set_xticks(xx,[str(int(k)) for k in size]);ax.yaxis.set_minor_locator(AutoMinorLocator(2))
 d.axhline(0,color=grey,lw=.9,zorder=0)
 a.set_ylim(0,a.get_ylim()[1]*1.08);b.set_ylim(0,b.get_ylim()[1]*1.08)
 handles=[Line2D([],[],ls='',marker=m,color=c,ms=5) for c,m in zip(colors,markers)]+[Line2D([],[],color=ink,marker='o',ms=4),Line2D([],[],color=ink,marker='o',ls='--',ms=4,mfc='white')]
 fig.legend(handles,labs+['Sealed','Accessible'],ncol=5,loc='lower center',bbox_to_anchor=(.52,.003),handlelength=1.8,handletextpad=.45,columnspacing=1.4)
 savefig(fig,'06_Size_and_access')
def learning(phase='reserved'):
 z=readtab('predictions_scored')
 q=z[(z.phase==phase)&z.qualified].copy()
 if q.empty:return
 fig,(a,b)=twopanel()
 for ax,target,lab,desc,ylabel in [(a,'G','a','Conductance',r'$10^3$ MAE in $G^*$ (−)'),(b,'sd_peak','b','Peak spread',r'$10^3$ MAE in $\sigma_{c^*}$ (−)')]:
  df=q[q.target==target];g=df.set_index('block')[['err_coarse','err_ridge','err_GP']].abs().groupby(level=0).mean()*1000
  ax.plot(range(3),g.T,color='#aec0c9',lw=.69,alpha=.72,zorder=0)
  for i,col in enumerate([ink,teal,orange]):
   ax.plot(np.full(len(g),i),g.iloc[:,i],'o',mfc='white',mec=col,mew=.87,ms=3.9)
   x=g.iloc[:,i].mean();ax.hlines(x,i-.17,i+.17,color=col,lw=2.35)
   ax.text(i,.949,f'{x:.2f}',transform=ax.get_xaxis_transform(),color=col,ha='center',va='top',weight='bold')
  ax.set(xlim=(-.46,2.46),ylim=(0,1.26*g.to_numpy().max()),ylabel=ylabel)
  ax.set_xticks(range(3),['Coarse','Ridge','GP']);ax.yaxis.set_minor_locator(AutoMinorLocator(2));title(ax,desc,lab)
 savefig(fig,'07_Held_out_ML')
def model_info():
 fig,(a,b)=twopanel()
 p=readtab('profile_summary').query("dt==.00125 and n==32")
 for sig,mark,col in [(1,'o',blue),(3,'s',orange)]:
  q=p[p.noise==sig];a.plot(np.arange(len(q)),q.separation,marker=mark,color=col,mfc='white',mew=1.4,ms=5,lw=1.3,label=f'{sig}× noise')
 a.set(yscale='log',ylabel=r'Profile sensitivity, $\|\mathbf{r}\|_2$ (−)',xlim=(-.35,4.35),ylim=(1.e-4,35))
 a.set_xticks(range(5),['Mean','Depth','Jump','Flow','Prior'],rotation=30,ha='right')
 a.legend(loc='lower right',handlelength=1.5);title(a,'Separating resistance','a')
 q=readtab('joint_profile').query("dt==.00125 and n==32 and noise==1")
 for name,col,style,lab in [('depth',grey,'--','Depth'),('jump',orange,'-','+ Jump'),('current',teal,'-','+ Current')]:
  u=q[q.measurements==name];b.plot(u.dln_R,u.profile_delta_chi2,color=col,ls=style,lw=1.7,label=lab)
 b.axhline(3.841,color=ink,ls=':',lw=1)
 b.set(xlim=(-.18,.18),ylim=(-.2,4.32),xticks=[-.16,-.08,0,.08,.16],ylabel=r'Profile change, $\Delta\chi^2$ (−)',xlabel=r'Log resistance shift, $\Delta\ln R_n$ (−)')
 frame(b);b.legend(loc='center left',fontsize=7.9)
 b.text(.164,3.52,'95% reference',ha='right',fontsize=8)
 title(b,'Local profile','b')
 savefig(fig,'08_Resistance_information')

