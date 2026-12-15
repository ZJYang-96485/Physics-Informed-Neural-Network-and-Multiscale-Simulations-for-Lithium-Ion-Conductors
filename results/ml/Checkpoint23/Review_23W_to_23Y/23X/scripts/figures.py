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
 ax.set_title(s,loc='left',x=.074)
 ax.annotate(l,(0,1),xycoords='axes fraction',xytext=(0,8),textcoords='offset points',fontsize=12,fontweight='bold',color=teal)
def minor(a,n=2):
 a.xaxis.set_minor_locator(AutoMinorLocator(n));a.yaxis.set_minor_locator(AutoMinorLocator(n))
def savefig(fig,s):
 for ext in ['pdf','svg','png']:
  fig.savefig(F/(s+'.'+ext),dpi=420,facecolor='white')
 fig.savefig(preview/(s+'.png'),dpi=120,facecolor='white')
 plt.close(fig)
def transfer(src='raw'):
 p=readtab('observed_predictions');train=pd.read_csv(B/'locked/cell1.csv') if src=='raw' else pd.read_csv(B/'locked/markers.csv').query("keep & method=='GITT'")
 tr=train.query("branch=='charge' & 3.8<=V<=4.3")
 q=pd.read_csv(B/'locked'/('raw_frozen.csv' if src=='raw' else 'frozen_charge_predictions.csv'))
 fig,axs=plt.subplots(1,2,figsize=(8.2,4.35),sharey=True)
 fig.subplots_adjust(left=.098,right=.98,bottom=.265,top=.905,wspace=.115)
 for ax,branch,l in zip(axs,['charge','discharge'],'ab'):
  g=p[(p.source==src)&(p.branch==branch)]
  for start,stop in [(3.78,tr.V.min()),(tr.V.max(),4.3)]:ax.axvspan(start,stop,color=sand,ec='none')
  s=1.644853627*q.GP_sd_dex
  ax.fill_between(q.V,q.GP-s,q.GP+s,color='#cee3ee',alpha=.87,lw=0)
  for m,color,ls,leg in [('median',grey,(0,(1,2)),'Median'),('ridge',lilac,(0,(5,2)),'Ridge'),('linear_interp',orange,'-','Interpolation'),('GP',blue,'-','GP')]:
   ax.plot(q.V,q[m],ls=ls,color=color,lw=1.85 if m=='GP' else 1.25,label=leg)
  for a,marker,color,leg in [(g.in_charge_span,'o',ink,'Cell 2 GITT'),(~g.in_charge_span,'D',orange,'Outside training span')]:
   ax.scatter(g.loc[a,'V'],g.loc[a,'log10_D_m2_s'],s=26 if marker=='o' else 34,ec=color,fc='white',lw=1.2,marker=marker,zorder=6,label=leg)
  title(ax,'Charge' if l=='a' else 'Discharge',l)
  ax.set(xlim=(3.788,4.30),ylim=(-16.04,-14.60),xlabel=r'Open-circuit potential (V vs Li/Li$^+$)')
  ax.set_xticks(np.arange(3.8,4.31,.1));ax.set_yticks(np.arange(-16,-14.59,.2));minor(ax,4)
  ax.text(.05,.94,fr'$n={len(g)}$',ha='left',va='top',transform=ax.transAxes)
  ax.text(.95,.047,fr'GP MAE = {abs(g.err_GP).mean():.3f} dex',transform=ax.transAxes,ha='right',weight='bold',fontsize=8.5)
 axs[0].set_ylabel(r'$\log_{10}[D_{\rm app}/(\mathrm{m}^{2}\,\mathrm{s}^{-1})]$')
 h,l=axs[0].get_legend_handles_labels()
 leg=[h[4],h[5],h[3],Patch(fc='#cee3ee',label='90% GP band'),h[2],h[1],h[0],Patch(fc=sand,label='Extrapolation')]
 fig.legend(handles=leg,ncol=4,loc='lower center',bbox_to_anchor=(.54,.006),columnspacing=2,handlelength=2.65)
 savefig(fig,'01_Cell_transfer' if src=='raw' else 'S1_Raster_transfer')
def failure():
 fig=plt.figure(figsize=(8.2,3.55));fig.subplots_adjust(left=.09,right=.928,bottom=.20,top=.88)
 gs=fig.add_gridspec(1,2,width_ratios=[1.35,1],wspace=.28);ax=fig.add_subplot(gs[0]);a=fig.add_subplot(gs[1])
 for k,label,color,mark in [('9430','V9430',orange,'o'),('9548','V9548',blue,'s'),('12','U12',lilac,'^')]:
  for kind in ['old','bath']:
   z=pd.read_csv(R/f'R00_{k}_{kind}_32_12500/history.csv').iloc[:6]
   low=z[['trace_min','wall_min','cell_min']].min(axis=1)
   excess=np.maximum(0,-low)
   if kind=='old':ax.plot(z.time*1000,excess*1e3,marker=mark,color=color,ms=5,markerfacecolor='white',label=label+' · original',lw=1.4)
   else:assert max(excess)<1.e-7
 ax.plot(z.time*1000,excess*1e3,'+',ms=9,mew=1.6,color=teal,label='All three · corrected',zorder=6)
 ax.axhline(0,lw=.8,color=teal,zorder=1)
 ax.set(xlabel=r'Normalized time, $10^3t^*$',ylabel=r'Undershoot, $10^3\,\max(0,-c^*_{\min})$',xlim=(1.,7.75),ylim=(-.65,11.6))
 ax.set_xticks([1.25,2.50,3.75,5,6.25,7.5]);ax.xaxis.set_major_formatter(FormatStrFormatter('%.2f'));minor(ax);ax.legend(loc='upper right',borderaxespad=.9,handlelength=2)
 title(ax,'First six uptake steps','a')
 k='9430';b=pd.read_csv(R/f'R00_{k}_fail.csv').query("entity=='trace' & order=='worst'").iloc[0]
 with np.load(R/f'R00_{k}_first_bad.npz') as p:
  ix=p['ix'];v=np.full((32,)*3,np.nan);v[tuple(ix.T)]=np.maximum(0,-p['wall'].min(1))*1e3
 plane=int(float(b.z)*32);a.set_facecolor('#cdd6da')
 im=a.imshow(v[:,:,plane].T,origin='lower',extent=[0,4,0,4],cmap=LinearSegmentedColormap.from_list('def',['#f9f7ec','#fcc265','#dc5529','#8c1231']),vmin=0,vmax=11,interpolation='none')
 a.plot(b.x*4,b.y*4,'o',mfc='none',mec=ink,ms=12,mew=1.2);a.annotate('Minimum',(b.x*4+.12,b.y*4-.1),xytext=(2.2,2.9),arrowprops=dict(arrowstyle='-',lw=1,color=ink),fontsize=8)
 a.set(xlabel=r'$x$ ($\mu$m)',ylabel=r'$y$ ($\mu$m)',xticks=range(5),yticks=range(5));minor(a)
 title(a,'V9430 at step 1','b')
 c=fig.colorbar(im,ax=a,pad=.04,fraction=.052,shrink=.93);c.set_label(r'Wall undershoot ($10^{-3}$)',size=8.5)
 savefig(fig,'02_Bound_repair')
def optical():
 p=readtab('Xu_contrast').query("cell=='F'");v=readtab('Xu_protocol')
 with np.load(D/'Xu_maps.npz') as z:m=z['maps'];d=z['depth'];mins=z['minutes'];off=float(z['off'])/60
 fig=plt.figure(figsize=(8.3,4.62));gs=fig.add_gridspec(2,4,left=.09,right=.914,bottom=.145,top=.925,height_ratios=[1,1.24],hspace=.4,wspace=.55)
 cmap=mpl.colormaps['magma']
 for j in range(4):
  a=fig.add_subplot(gs[0,j]);im=a.imshow(np.ma.masked_where(d==0,100*m[j]),vmin=-1,vmax=15,cmap=cmap,interpolation='none')
  a.contour(d,levels=[.25,.6],linewidths=.65,colors='white');a.set_axis_off()
  a.plot([16,16+1/.0347],[125,125],lw=2.2,color=ink);a.text(49,125,'1 μm',va='center',fontsize=8)
  a.set_title(f'{mins[j]:g} min',loc='center',fontsize=9,pad=3)
 c=fig.colorbar(im,cax=fig.add_axes([.927,.607,.012,.285]));c.set_label(r'$\Delta I/I_0$ (%)',fontsize=9);c.set_ticks([0,5,10,15])
 a=fig.add_subplot(gs[1,:2]);ax=fig.add_subplot(gs[1,2:])
 for q in (a,ax):
  q.axvspan(off,49,color='#ecf3f5',ec='none');q.set(xlim=(0,49),xlabel='Time from charge onset (min)');minor(q)
 a.plot(v.seconds/60,v.mA,color=blue);a.set(ylim=(-.015,.14),ylabel='Current (mA)')
 a.text(.23,.33,'C/3',ha='center',transform=a.transAxes);a.text(.70,.72,'Rest',ha='center',transform=a.transAxes)
 for w,c in zip([.15,.35,.25],[lilac,orange,teal]):
  r=p[p.rim==w];ax.plot(r.minute,100*r.delta,'o-',color=c,lw=2 if w==.25 else 1,ms=5 if w==.25 else 3,mfc='white',label=f'{int(w*100)}% rim')
 ax.set(ylim=(-7.5,.6),ylabel='Core − rim (pp)');ax.axhline(0,c=grey,lw=.7);ax.legend(loc='upper left',bbox_to_anchor=(0,.91),fontsize=7.5,handlelength=1.6)
 title(a,'Observed current','b');title(ax,'Optical contrast','c');fig.text(.09,.944,'a',fontsize=12,color=teal,weight='bold')
 savefig(fig,'05_Optical_relaxation')
if __name__=='__main__':
 transfer();transfer('pilot');failure();optical()

