"""Render summary plots from the review tables without the original simulation workspace."""
from pathlib import Path
import numpy as np
import pandas as pd
B=Path(__file__).resolve().parent
R=B/'results'
F=B/'redrawn'
F.mkdir(exist_ok=True)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap as CM
from matplotlib.collections import LineCollection
from matplotlib.ticker import AutoMinorLocator
ink='#142a40';blue='#24589a';teal='#007f7a';red='#b74129';gold='#bd7212';grey='#516776';light='#d4dfe6'
div=CM.from_list('signed',['#142e65','#245e9c','#70afcf','#f7f7f3','#f4b681','#c34c35','#761f3a'])
heat=CM.from_list('heat',['#f6f5ea','#edc86f','#d56737','#992954','#320f52'])
seq=CM.from_list('lithium',['#302056','#285998','#258e92','#77bf8d','#ffea79'])
mpl.rcParams.update({'font.family':'Arial','font.size':10.2,'text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.linewidth':1.15,'xtick.major.width':1.1,'ytick.major.width':1.1,'xtick.direction':'in','ytick.direction':'in','xtick.top':True,'ytick.right':True,'legend.frameon':False,'pdf.fonttype':42,'svg.fonttype':'none','mathtext.fontset':'dejavusans','axes.labelweight':'bold','lines.linewidth':1.8,'savefig.facecolor':'white','axes.titleweight':'bold'})
units=r'$\mathrm{\mu mol\,m^{-2}\,s^{-1}}$'
def label(a,s,x=-.14,y=1.08):
 a.text(x,y,s,transform=a.transAxes,ha='left',va='center',fontweight='bold',fontsize=14,color=ink)
def axes(a):
 a.tick_params(length=5,pad=5);a.xaxis.set_minor_locator(AutoMinorLocator(2));a.yaxis.set_minor_locator(AutoMinorLocator(2));a.tick_params(which='minor',length=2.5)

def save(fig,key):
 fig.savefig(F/(key+'.png'),dpi=350)
 fig.savefig(F/(key+'.svg'),dpi=220)
 plt.close(fig)
def floor():
 f,ax=plt.subplots(1,2,figsize=(10.1,4.15));f.subplots_adjust(left=.084,bottom=.185,right=.975,top=.864,wspace=.34)
 a,b=ax;z=pd.read_csv(R/'streaming.csv')
 for case,eff,clr,sym,lab in [('D33R','H',teal,'o','D33R  •  wall interaction'),('D45R','B',blue,'s','D45R  •  blocked wall')]:
  q=z[(z.case==case)&(z.effect==eff)&(z.n==160)&(z.grid<=96)&(z.grid>=32)]
  a.plot(q.grid,q.oracle_relative*100,label=lab,color=clr,marker=sym,ms=6,mfc='white',mew=1.6)
 a.axhline(10,ls='--',c=red,lw=1.3);a.text(34,9.05,'10% reference',color=red,fontsize=9)
 a.set(xlim=(28,100),ylim=(6,22),xticks=[32,48,64,80,96],yticks=[6,10,14,18,22],xlabel='Reconstruction cells per edge',ylabel='Best possible native error (%)')
 a.legend(loc='upper right',fontsize=9,handlelength=1.5)
 a.set_title('Perfect cell means on a 160³ field',pad=10,fontsize=11)
 q=pd.read_csv(R/'three_cases.csv');q=q[q.n!=192].sort_values(['case','n'])
 xx=np.array([0,.7,2,2.7,4,4.7])
 low=100*q['allow']/(q.ref_rms-q['allow']);high=100*q.r_plus
 b.vlines(xx,low,high,color='#9faeba',lw=2.1);b.scatter(xx,high,c=ink,zorder=4,label='32³ prediction',s=36)
 b.scatter(xx,low,facecolor='white',edgecolor=teal,s=48,lw=1.8,zorder=4,label='Zero prediction error')
 b.axhline(10,ls='--',c=red,lw=1.3);b.set_xticks(xx,['128','160']*3)
 b.set(xlim=(-.45,5.15),ylim=(0,36),yticks=[0,10,20,30],ylabel='Near-slot conservative error (%)')
 for j,key in enumerate(['D48F','D51F','D56R']):b.text(j*2+.35,2.0,key,ha='center',fontweight='bold',fontsize=10)
 b.set_xlabel('Reference cells per edge')
 b.legend(loc='upper center',ncol=2,fontsize=8.7,columnspacing=1.2,handletextpad=.3)
 b.set_title('Numerical limits near the slot',pad=10,fontsize=11)
 for i,q in enumerate(ax):axes(q);label(q,'ab'[i],-.16)
 b.xaxis.set_minor_locator(mpl.ticker.NullLocator())
 save(f,'F2_resolution_limits')

def compare():
 a=pd.read_csv(R/'cut_parent.csv')
 z=a.query("n==160 and effect=='H' and region=='all'").pivot(index='parent',columns='model',values='relative')
 v=a.query("n==160 and effect=='H' and model=='residual'").pivot(index='parent',columns='region',values='relative')
 f,(p,q)=plt.subplots(1,2,figsize=(10.35,4.33));f.subplots_adjust(left=.088,right=.97,top=.84,bottom=.21,wspace=.29)
 keys=['constant','gradient','grain','slopes','residual'];x=np.arange(5)
 for i,k in enumerate(z.index):
  y=z.loc[k,keys].to_numpy()*100;cl=teal if i<6 else blue
  p.plot(x,y,alpha=.44,color=cl,lw=.92)
  p.scatter(x,y,marker='o'if i<6 else 's',s=14,facecolor='white',edgecolors=cl,linewidths=.8)
 p.plot(x,z[keys].to_numpy().mean(0)*100,lw=2.3,color=ink,marker='D',ms=5,label='Parent mean')
 p.set(ylim=(14,32),xlim=(-.3,4.3),yticks=[15,20,25,30],ylabel='Relative vector error (%)')
 p.set_xticks(x,['Cell\nmean¹','Local\nslope','Grain\nslope','Fitted\nslopes','Residual\nmodel'])
 p.set_xticklabels(['Constant','Local\nslope','Grain\nslope','Fitted\nslopes','Residual\nmodel'],fontsize=9.4)
 p.set_title('Matched cut surfaces',pad=12,fontsize=11.5)
 p.legend(loc='lower left',fontsize=9)
 for i,k in enumerate(v.index):
  xx=100*v.loc[k,'non_gb'];yy=100*v.loc[k,'gb']
  q.scatter(xx,yy,s=49,marker='o' if i<6 else 's',edgecolors=teal if i<6 else blue,facecolor='white',lw=1.7,label='Natural' if i==0 else ('Count-preserving' if i==6 else None),zorder=5)
 q.plot([0,54],[0,54],c=red,lw=1.35,label='Equal error')
 q.set(xlim=(0,54),ylim=(0,54),xticks=[0,10,20,30,40,50],yticks=[0,10,20,30,40,50],xlabel='Away from grain boundaries (%)',ylabel='At grain boundaries (%)')
 q.set_title('Residual error by location',pad=12,fontsize=11.5)
 q.legend(loc='lower right',fontsize=8.8,handlelength=1.5)
 for i,x0 in enumerate([p,q]):axes(x0);label(x0,'ab'[i],-.14,1.09)
 p.xaxis.set_minor_locator(mpl.ticker.NullLocator())
 save(f,'F4_parent_transfer')
def seams():
 f,ax=plt.subplots(1,2,figsize=(10.6,4.45));f.subplots_adjust(left=.083,right=.98,top=.865,bottom=.22,wspace=.32)
 a,b=ax
 z=pd.read_csv(R/'patch_parent.csv').query("family=='tile' and region=='all' and n==160").pivot(index='parent',columns='method',values='relative')*100
 names=['constant','independent','joint','source']
 for t,(name,color)in enumerate(zip(names,[grey,blue,red,teal])):
  v=z[name].values;xx=np.linspace(-.19,.19,len(v))+t
  a.scatter(xx,v,s=21,edgecolors=color,facecolor='white',lw=1.25)
  a.plot([t-.25,t+.25],[v.mean()]*2,color=ink,lw=2.3)
 a.set(ylim=(5,31),ylabel='Relative vector error (%)',yticks=[5,10,15,20,25,30],xlim=(-.48,3.48))
 a.set_xticks(np.arange(4),['Constant','Separate\nblocks','Fixed cell\nmeans','Fixed net\ncurrent'],fontsize=9.5)
 a.set_title('Interior plane across 12 parents',pad=10,fontsize=11.5)
 p=pd.read_csv(R/'ablation.csv').query("n==160 and variant!='shift'")
 x=np.array([0,1.1,2.2]);width=.28
 for j,(reg,lab,cl,m) in enumerate([('all','All interior samples',teal,'o'),('grain_crossing','Grain-crossing faces',red,'s')]):
  table=p[p.region==reg].set_index('variant')
  vals=np.array([table.loc['flat','reference'],table.loc['linear','reference'],table.loc['linear','learned']])*100
  b.plot(x,vals,c=cl,marker=m,mfc='white',mew=1.6,ms=6,label=lab)
  for ix,v in zip(x,vals):b.text(ix,v+1.25,f'{v:.1f}',ha='center',va='bottom',fontweight='bold',color=cl,fontsize=9.5)
 b.set(xlim=(-.32,2.52),ylim=(5,37),ylabel='Relative vector error (%)',yticks=[5,10,15,20,25,30,35])
 b.set_xticks(x,['Uniform','Linear','Learned'],fontsize=9.5)
 b.set_xlabel('Face current profile',fontsize=10)
 b.legend(loc='upper right',fontsize=8.8,ncol=2,handletextpad=.5,columnspacing=.85)
 b.set_title('Sensitivity to the face current profile',pad=10,fontsize=11.5)
 for i,c in enumerate(ax):
  axes(c);label(c,'ab'[i],-.135);c.xaxis.set_minor_locator(mpl.ticker.NullLocator())
 save(f,'F5_interface_balance')

def make():
 p=pd.read_csv(R/'hotspot_parent.csv').query("region=='gb' and pct==10").pivot(index='parent',columns='method',values='relative')
 z=pd.read_csv(R/'hotspot_summary.csv').query("region=='gb'")
 f,(a,b)=plt.subplots(1,2,figsize=(10.5,4.47));f.subplots_adjust(left=.09,right=.972,top=.83,bottom=.21,wspace=.32)
 keys=['constant','gradient','fit','weighted']
 x=np.arange(4);colors=[grey,teal,blue,red]
 y=p[keys].to_numpy()*100
 for v in y:a.plot(x,v,lw=.87,color='#b6c6d5',alpha=.82)
 for j,v in enumerate(y.T):
  a.scatter(np.full(len(v),j),v,edgecolors=colors[j],s=20,facecolors='white',zorder=3)
  a.plot([j-.14,j+.14],[v.mean()]*2,c=ink,lw=2.6,zorder=4)
 a.set(xlim=(-.32,3.32),ylim=(36,54),ylabel='Relative vector error (%)',yticks=[36,40,44,48,52])
 a.set_xticks(x,['Constant','Local\nslope','Flux\nmodel','Weighted\nmodel'],fontsize=9.5)
 a.set_title('Absolute flux at grain boundaries',fontsize=11.4,pad=12)
 b.axhline(0,color=teal,lw=1.8)
 b.text(12.5,1.45,'Local slope',color=teal,ha='center',fontsize=9,fontweight='bold')
 for method,name,c,dx,m in [('constant','Constant',grey,-.6,'^'),('fit','Flux model',blue,0,'o'),('weighted','Weighted model',red,.6,'s')]:
  v=z[z.method==method].sort_values('pct')
  b.errorbar(v.pct+dx,100*v.vs_slope,yerr=100*np.stack([v.vs_slope-v.low,v.high-v.vs_slope]),color=c,linestyle='none',marker=m,mfc='white',mew=1.6,ms=5.2,capsize=3,elinewidth=1.25,label=name)
 b.set(xlim=(2,23),ylim=(-26,5),yticks=[-25,-20,-15,-10,-5,0],xticks=[5,10,15,20],xlabel='Highest flux magnitudes retained (%)',ylabel='Overlap change (percentage points)')
 b.set_title('Hotspot overlap relative to local slope',fontsize=11.4,pad=12)
 b.legend(loc='lower right',fontsize=8.8,handletextpad=.1,labelspacing=.3)
 for j,ax in enumerate([a,b]):axes(ax);label(ax,'ab'[j],-.16,1.09)
 a.xaxis.set_minor_locator(mpl.ticker.NullLocator())
 save(f,'F6_hotspots')

if __name__=='__main__':
 floor();compare();seams();make()
