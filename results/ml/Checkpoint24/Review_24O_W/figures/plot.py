"""24O scientific figures from the compact evidence. Only deterministic rendering."""
from pathlib import Path
import os,sys,hashlib,json
import numpy as np
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator,MaxNLocator,FormatStrFormatter
from matplotlib.lines import Line2D
from matplotlib import transforms,colors
HERE=Path(__file__).resolve().parent
O=HERE.parent
black='#162637';blue='#3263a2';teal='#007e79';orange='#c45420';gray='#536779';pale='#e6edf3';purple='#794188';gold='#a96b00'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9.2,'xtick.labelsize':8.4,'ytick.labelsize':8.4,'axes.labelsize':9.4,
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.8,'axes.edgecolor':black,'axes.labelcolor':black,
 'xtick.color':black,'ytick.color':black,'text.color':black,'xtick.direction':'in','ytick.direction':'in',
 'xtick.major.size':3.5,'ytick.major.size':3.5,'xtick.minor.size':1.8,'ytick.minor.size':1.8,'xtick.major.pad':4,'ytick.major.pad':4,
 'xtick.minor.visible':True,'ytick.minor.visible':True,'mathtext.fontset':'dejavusans','legend.frameon':False,
 'legend.fontsize':8.7,'pdf.fonttype':42,'pdf.compression':9,'svg.fonttype':'none','svg.hashsalt':'O24','lines.solid_capstyle':'round'})
def stamp(ax,k,x=-.145,y=1.04):
 ax.text(x,y,k,transform=ax.transAxes,fontweight='bold',fontsize=12.5,ha='left',va='bottom')
def head(ax,s):
 ax.set_title(s,loc='left',pad=7,fontsize=9.6,fontweight='bold',color=black)
def legend(fig,handles,y=.99,n=None):
 fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.52,y),ncol=n or len(handles),handlelength=2.6,columnspacing=1.7,borderaxespad=0,handletextpad=.6)
def key(name,col,ls='-',m=None):
 return Line2D([],[],c=col,lw=1.55,ls=ls,marker=m,label=name,ms=4.6)
def export(fig,folder,name,formats):
 folder=Path(folder);folder.mkdir(exist_ok=True,parents=True)
 for fmt in formats:
  md={'CreationDate':None,'ModDate':None} if fmt=='pdf'else {'Date':None} if fmt=='svg'else {}
  fig.savefig(folder/(name+'.'+fmt),dpi=350 if fmt=='png'else 300,facecolor='white',metadata=md)
 plt.close(fig)
def cell(folder,formats):
 s=O/'cell/scores'
 a=pd.read_csv(s/'plot.csv');z=pd.read_csv(s/'per_case.csv')
 methods=[('observed','measured','Measured',black,'-','o'),('all','rate','Same-rate mean',teal,(0,(4,2)),'s'),('all','be37','37 modes · all rates',blue,'-','D'),('lower','be37','37 modes · lower rates',orange,(0,(2,1.4)),'^')]
 fig=plt.figure(figsize=(8.35,7.76))
 gs=fig.add_gridspec(3,2,left=.102,right=.972,bottom=.145,top=.89,width_ratios=[1.54,1],wspace=.345,hspace=.40)
 ax=[fig.add_subplot(gs[i,0])for i in range(3)]
 bx=[fig.add_subplot(gs[i,1])for i in range(3)]
 legend(fig,[key(n,c,l,m)for _,_,n,c,l,m in methods],.989)
 for k,(u,v)in enumerate(zip(ax,bx)):
  stamp(u,'abc'[k],-.178,.997);stamp(v,'def'[k],-.257,.997)
  u.set(xlim=(0,900),xticks=[0,240,450,600,750,900])
  u.xaxis.set_minor_locator(mpl.ticker.NullLocator())
  u.axvspan(0,240,color=pale,alpha=.85,lw=0);u.axvline(240,color=gray,ls=(0,(3,2)),lw=.85)
  v.set(xlim=(4.54,8.46),xticks=range(5,9))
  v.xaxis.set_minor_locator(mpl.ticker.NullLocator())
  v.grid(axis='y',color=pale,zorder=-5,linewidth=.7)
  if k<2:u.tick_params(labelbottom=False);v.tick_params(labelbottom=False)
 head(ax[0],'MJ1 cell 5  ·  3C charging');head(bx[0],'Four evaluation cells')
 ax[0].text(.023,.89,'Prefix',transform=ax[0].transAxes,fontsize=8.4,c=gray)
 ax[0].text(.32,.84,'Free forecast',transform=ax[0].transAxes,fontsize=8.4,c=gray)
 for j,(reg,m,label,c,ls,mk) in enumerate(methods):
  p=a[(a.cell==5)&(a.regime==reg)&(a.model==m)].sort_values('t_s')
  assert p.t_s.iloc[-1]==900
  for i,col in enumerate(['V_V','I_A','dQ_mAh']):
   u=ax[i]
   u.plot(p.t_s,p[col]/(1000 if i==2 else 1),ls=ls,c=c,lw=2 if j==0 else 1.25,zorder=2+j)
   if i==1:
    r=p[p.t_s==p.onset_s.iloc[0]].iloc[0]
    u.plot(r.t_s,r.I_A,marker=mk,mfc='white',mec=c,ms=5,mew=1.05,zorder=9+j)
  if j==0:
   pp=z[(z.step==36)&(z.model=='area')&(z.regime=='all')&(z.variant=='main')].sort_values('cell')
   assert len(pp)==4
   onset=pp.observed_proxy_s
  else:
   pp=z[(z.step==36)&(z.model==m)&(z.regime==reg)&(z.variant=='main')].sort_values('cell')
   assert len(pp)==4
   onset=pp.predicted_proxy_s
  for i,values in enumerate([onset,pp.taper_MAE_A,pp.Q_error_mAh]):
   if i>0 and j==0:continue
   bx[i].scatter(pp.cell+(j-(1.5 if i==0 else 2))*.132,values,c=c,s=31,marker=mk,ec='white',linewidth=.58,zorder=4+j)
 ax[0].set(ylabel='Cell voltage (V)',ylim=(3.43,4.28),yticks=[3.5,3.7,3.9,4.1,4.2])
 ax[1].set(ylabel='Charge current (A)',ylim=(4.9,11.05),yticks=[5,7,9,11])
 ax[1].text(.34,.26,'Markers show taper onset',fontsize=8,transform=ax[1].transAxes,c=gray)
 ax[2].axhline(0,lw=.6,zorder=0,c=gray,alpha=.6)
 ax[2].set(ylabel=r'$Q(t)-Q(240\,\mathrm{s})$ (Ah)',ylim=(-.83,1.96),yticks=[-.5,0,.5,1,1.5],xlabel='Time since charge start (s)')
 bx[0].set(ylabel='Taper onset (s)',ylim=(578,618),yticks=[580,590,600,610])
 bx[1].set(ylabel='Taper current MAE (A)',ylim=(-.05,1.13),yticks=[0,.25,.5,.75,1])
 bx[2].axhline(0,lw=.8,zorder=1,c=gray)
 bx[2].set(ylabel='Charge error (mAh)',xlabel='MJ1 cell ID',yticks=[-20,0,20,40,60,80],ylim=(-29,98))
 fig.add_artist(Line2D([.05,.974],[.066,.066],transform=fig.transFigure,lw=.75,c='#abbcc9'))
 fig.text(.05,.027,'Separate 5.1532 Ah design',fontsize=9.5,fontweight='bold')
 fig.text(.35,.027,'10 A × 900 s = 2.500 Ah     /     3.607 Ah required     /     1.107 Ah shortfall',fontsize=9.2)
 export(fig,folder,'04_MJ1',formats)
if __name__=='__main__':
 code,folder,*fmts=sys.argv[1:]
 if code=='4':cell(folder,fmts or ['png','pdf','svg'])
