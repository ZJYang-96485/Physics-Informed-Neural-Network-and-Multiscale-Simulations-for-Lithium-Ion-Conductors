"""Rebuild all seven figures from signed sections, node diagnostics and review tables."""
from pathlib import Path
import numpy as np,csv
P=Path(__file__).resolve().parent
R=P/'results'
V=P/'data'
def rows(path):
 with path.open(encoding="utf-8-sig",newline="")as f:return list(csv.DictReader(f))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import AutoMinorLocator,MaxNLocator
import pandas as pd
from PIL import Image,ImageDraw,ImageFont
ink='#102e49';blue='#355d97';teal='#007970';red='#b64119';ice='#c8d9e4';grey='#536b7d';tan='#d8822f';white='#fff';dark='#101b25'
mpl.rcParams.update({'font.family':'Arial','mathtext.fontset':'dejavusans','svg.fonttype':'none','axes.labelcolor':ink,'axes.titlecolor':ink,'axes.titleweight':'bold','axes.edgecolor':dark,'axes.linewidth':1.12,'font.size':11,'axes.labelsize':11,'axes.titlesize':12.5,'text.color':ink,'xtick.direction':'in','ytick.direction':'in','xtick.top':True,'ytick.right':True,'xtick.color':dark,'ytick.color':dark,'xtick.major.size':4.6,'ytick.major.size':4.6,'xtick.major.width':1.1,'ytick.major.width':1.1,'xtick.minor.size':2.4,'ytick.minor.size':2.4,'legend.frameon':False,'legend.fontsize':10,'axes.axisbelow':True,'lines.linewidth':1.75})
from matplotlib import font_manager
if 'Arial' not in {f.name for f in font_manager.fontManager.ttflist}:
 mpl.rcParams['font.family']='DejaVu Sans'
directory=P/'redrawn'
directory.mkdir(exist_ok=True)
unit=r'$\mathrm{\mu mol\,m^{-2}\,s^{-1}}$'
def axes(a,text,minor='y'):
 a.set_title(text,pad=10,loc='left')
 if 'y'in minor:a.yaxis.set_minor_locator(AutoMinorLocator(2))
 if 'x'in minor:a.xaxis.set_minor_locator(AutoMinorLocator(2))
def save(f,name):
 for ext in ('svg','png'):f.savefig(directory/(name+'.'+ext),dpi=360 if ext=='png'else 180,facecolor='white')
 plt.close(f)
def cbar(f,a,c,b,limit,label):
 ax=f.add_axes([a,c,b,.015])
 cb=f.colorbar(mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(-limit,limit),cmap=cm),cax=ax,ticks=[-limit,0,limit],orientation='horizontal',extend='both')
 cb.ax.tick_params(labelsize=9,length=3,pad=3);cb.set_label(label,fontsize=10,labelpad=1)
cm=LinearSegmentedColormap.from_list('flux',['#123d80','#5295be','#f9f9f5','#e58c5f','#a83219'],257)
cm.set_bad('#d7e0e5')
def fields():
 v=np.load(V/'slice.npz');m0=v['mask']
 f,gg=plt.subplots(2,3,figsize=(10.2,7.8));f.subplots_adjust(left=.071,right=.983,bottom=.14,top=.936,hspace=.47,wspace=.14)
 def raster(data):
  arr=np.full(m0.shape,np.nan);arr[m0]=data;return arr.T
 for i,(k,cap,errcap,label)in enumerate([('H',.19,.055,'H_z'),('J',15,3.5,'J_z')]):
  high=v[k+'high'];low=v[k+'low']
  for j,(z,title)in enumerate([(high,'128³ reference'),(low,'64³ prediction'),(low-high,'Signed error')]):
   ax=gg[i,j];lim=cap if j<2 else errcap
   ax.imshow(raster(z),origin='lower',extent=[-2,2,-2,2],interpolation='none',cmap=cm,vmin=-lim,vmax=lim)
   ax.set_xticks(range(-2,3));ax.set_yticks(range(-2,3))
   ax.tick_params(labelleft=j==0,labelbottom=i==1)
   if not j:ax.set_ylabel(r'$z$ (µm)')
   if i:ax.set_xlabel(r'$y$ (µm)',labelpad=1)
   axes(ax,chr(97+3*i+j)+'   '+title,'xy')
   if j==0:ax.text(1.1,0,'Slot',ha='center',va='center',fontsize=9,color=ink,weight='bold')
   if j==1:
    a0=gg[i,0].get_position();b0=ax.get_position();cbar(f,a0.x0+.05,a0.y0-(.032 if i==0 else .078),b0.x1-a0.x0-.1,cap,('$'+label+'$'if not i else r'$J_z(M,O)$')+' ('+unit+')')
   if j==2:
    a0=ax.get_position();cbar(f,a0.x0+.03,a0.y0-(.032 if i==0 else .078),a0.width-.06,errcap,r'$\Delta '+label+'$ ('+unit+')')
 save(f,'01_Flux')
def balanceplot():
 v=np.load(V/'conservation.npz');q=v['inventory'];j=v['outward'];bulk=int(v['bulk'])
 f,gg=plt.subplots(1,3,figsize=(11.8,4.0));f.subplots_adjust(left=.072,right=.985,bottom=.192,top=.844,wspace=.32)
 a=gg[0];ix=np.arange(bulk);lim=max(abs(q).max(),abs(j).max())*1.05e21
 a.plot([-lim,lim],[-lim,lim],c=red,lw=1.7,label='1:1 balance')
 a.scatter(-q[:bulk:499]*1e21,j[:bulk:499]*1e21,s=12,facecolor='white',edgecolor=ink,lw=.75,zorder=3,label='Bulk sample')
 a.set(xlim=(-lim,lim),ylim=(-lim,lim),xlabel='Inventory loss (zmol s$^{-1}$)',ylabel='Net outflow (zmol s$^{-1}$)')
 a.set_xticks([-4,-2,0,2,4]);a.set_box_aspect(1);a.legend(loc='upper left');axes(a,'a   D48F, open wall','xy')
 a=gg[1];z=abs(v['residual'])/float(next(x['peak']for x in rows(R/'D48_SI.csv')if x.get('arm')=='D48FOM'))
 for label,col,ids in [('Bulk',blue,ix),('Sheet',red,np.arange(bulk,len(q))),('Seam',teal,v['seam'])]:
  r=np.sort(z[ids]);r=r[r>0];a.semilogx(r,np.arange(1,len(r)+1)/len(ids),c=col,label=label)
 a.set(xlim=(1e-17,1e-5),ylim=(-.015,1.025),xlabel='Normalized imbalance (1)',ylabel='Cumulative fraction (1)')
 a.axvline(1e-6,c=ink,ls='--');a.legend(loc='lower right',bbox_to_anchor=(.89,.04));axes(a,'b   Local balance','y')
 a=gg[2];d=pd.read_csv(R/'D48_SI.csv').iloc[0]
 a.set_yscale('log')
 a.bar(range(4),[d.cycle_mass,d.cycle_law,d.missing,d.bad_sign],color=[teal,red,red,red],width=.61)
 a.axhline(1e-6,c=ink,ls='--');a.text(-.37,2.8e-6,'Limit',fontsize=9)
 a.set(ylim=(1e-14,30),xticks=range(4),xticklabels=['Loop\nmass','Loop\nlaw','Lost\nlink','Sign\nflip'],ylabel='Peak residual / peak rate (1)')
 axes(a,'c   Injected faults, 8³','');save(f,'02_Conservation')
def masks():
 v=np.load(V/'slice.npz');z=v['grains'];a=z>=0;c=v['children'];keep=v['keep']
 fig,ax=plt.subplots(1,3,figsize=(11.1,4.32));fig.subplots_adjust(left=.065,right=.99,top=.857,bottom=.237,wspace=.17)
 fields=[np.where(a,z+1,0),np.select([a&(c<8),~a&(c>0),a],[2,3,1]),np.select([keep,a],[1,2])]
 for i,(x,cap,colors)in enumerate(zip(fields,['Grain identity','Shifted solid support','Child solve coverage'],[['#ebeff1','#7198b4','#123a51','#65a1a8','#90c0cc','#44828c','#bed5dd','#37668f','#4a8f99','#1e546e'],['#ebeff1','#c1d0d9',red,blue],['#ebeff1',teal,'#e6b58e']])):
  g=ax[i];g.imshow(x.T,origin='lower',extent=[-2,2,-2,2],interpolation='none',cmap=ListedColormap(colors),vmin=0,vmax=len(colors)-1)
  g.set(xlabel=r'$y$ (µm)',xticks=range(-2,3),yticks=range(-2,3));g.tick_params(labelleft=i==0)
  if i==0:g.set_ylabel(r'$z$ (µm)')
  axes(g,chr(97+i)+'   '+cap,'xy')
 fig.legend(handles=[Patch(color=c,label=t)for c,t in [(red,'Coarse solid, <8 children'),(blue,'Coarse void, ≥1 child'),(teal,'Compatible block'),('#e6b58e','Excluded block')]],loc='lower center',ncol=4,bbox_to_anchor=(.5,.007))
 save(fig,'03_Support')
ps=['D48F','D48R','D111F','D111R','D112F','D112R']
names=['48 F','48 R','111 F','111 R','112 F','112 R']
def data(k):return pd.read_csv(R/f'{k}.csv')
def ordered(v):return v.set_index('p').loc[ps]
def scatter(a,x,y,c,m,label):
 a.plot(x,y,ls='none',ms=7,marker=m,mew=1.4,mfc=white if m=='o'else c,mec=c,label=label,clip_on=False)
def axis(a):
 a.set_xticks(range(6),names);a.set_xlim(-.55,5.55);a.axvline(1.5,ls=':',lw=1.25,c=grey);a.set_xlabel('Network and texture')
def budget():
 z=data('Decisions')
 fig,ax=plt.subplots(2,2,figsize=(10.1,7.45));fig.subplots_adjust(top=.925,left=.086,right=.982,bottom=.165,hspace=.49,wspace=.24)
 x=np.arange(6)
 for j,(zone,tag)in enumerate([('all','Whole particle'),('near','Near the slot')]):
  rows=z[z.region==zone];b=ordered(rows[rows.method=='direct64']);base=ordered(rows[rows.method=='coarse'])
  a=ax[0,j];a.axhline(0,color=dark,lw=.75);a.vlines(x,b.e,base.e,colors=ice,lw=2.2)
  scatter(a,x,base.e,blue,'o','32³ error');scatter(a,x,b.e,teal,'s','64³ error')
  a.scatter(x,b.room,marker='_',linewidths=2.8,c=red,s=320,label='Maximum allowable error',zorder=4)
  axis(a);a.set_ylabel('Vector RMS ('+unit+')')
  axes(a,'ab'[j]+'   '+tag);a.set_xlabel('');a.set_ylim(-.0065,max(.032,z.e.max()*1.1))
  a=ax[1,j];h=np.zeros(len(b))
  for k,color,label in [('mesh',blue,'Mesh'),('step',tan,'Time step'),('floor','#91bebe','Numerical floor')]:
   a.bar(x,b[k],width=.62,bottom=h,color=color,label=label);h+=b[k].values
  axis(a);axes(a,'cd'[j]+'   '+tag+' uncertainty');a.set_ylabel('Allowance, $a$ ('+unit+')')
  a.set_ylim(0,1.12*z.a.max())
 handles,labels=ax[0,0].get_legend_handles_labels();h1,l1=ax[1,0].get_legend_handles_labels()
 fig.legend(handles+h1,labels+l1,ncol=6,loc='lower center',bbox_to_anchor=(.52,.009),columnspacing=1.25,handlelength=1.5)
 save(fig,'04_Error_budget')
def performance():
 d=data('Decisions').query('region=="all"')
 native=data('Native');hot=data('Matched_hotspots').query('f==0.10')
 fig,gg=plt.subplots(1,3,figsize=(12,4.15));fig.subplots_adjust(left=.061,right=.989,bottom=.268,top=.848,wspace=.255)
 x=np.arange(6)
 for a,k in zip(gg,range(3)):
  for name,c,m,label,off in [('direct32',blue,'o','Direct 32³',-.18),('direct64',teal,'s','Direct 64³',0),('gradient',red,'^','Centered gradient',.18)]:
   if k==0:
    if name=='gradient':continue
    y=ordered(d[d.method==('coarse'if name=='direct32'else name)]).conservative
   if k==1:y=ordered(native[(native.method==name)&(native['var']=='H')&(native.region=='all')]).relative
   if k==2:y=ordered(hot[hot.method==name]).overlap
   scatter(a,x+off,100*y,c,m,label)
  axis(a);a.tick_params(axis='x',labelsize=9)
  a.set_ylabel(['Conservative error (%)','Relative vector RMS (%)','Decile overlap (%)'][k])
  if k<2:
   if k==0:a.axhline(10,ls='--',c=ink,lw=1.2,label='10% criterion')
   a.set_ylim(0,max(a.get_ylim()[1]+1,24))
  else:a.set_ylim(35,90)
  axes(a,['a   Registered H','b   Native H at 128³','c   Grain-boundary hotspots'][k])
 h,l=gg[1].get_legend_handles_labels();h0,l0=gg[0].get_legend_handles_labels()
 fig.legend(h+[h0[-1]],l+[l0[-1]],ncol=4,loc='lower center',bbox_to_anchor=(.5,.003))
 save(fig,'05_Native')
def transfer():
 z=data('Paired');d=data('Child_checks');x=np.arange(6)
 f,ax=plt.subplots(2,2,figsize=(10,7.4));f.subplots_adjust(left=.09,right=.982,bottom=.165,top=.93,wspace=.26,hspace=.46)
 for j,(v,suff,title)in enumerate([('H','','a   History interaction, H'),('J','','b   Absolute open-wall flux'),('J','_overlap','c   Grain-boundary hotspots')]):
  a=ax.flat[j];b=ordered(z[z.target==v])
  for k,col,m,text,offset in [('flat',grey,'D','Flat',-.17),('linear',blue,'o','Linear',0),('transfer',teal,'^','Frozen B0',.17)]:
   scatter(a,x+offset,100*b[k+suff],col,m,text)
  a.set_ylabel('Decile overlap (%)'if j==2 else 'Relative vector RMS (%)');axis(a)
  axes(a,title);a.margins(y=.22)
  if j<2:a.set_xlabel('')
 a=ax[1,1];q=d[d.method=='transfer'].groupby('p').max().loc[ps]
 a.set_yscale('log');a.axhline(1e-6,ls='--',lw=1.25,c=ink,label='Tolerance')
 for k,c,m,s,off in [('balance',teal,'o','Inventory',-.15),('through_gap',blue,'s','Through-face',0),('sheet_gap',red,'^','Sheet',.15)]:
  scatter(a,x+off,q[k],c,m,s)
 axis(a);a.set_ylim(1e-15,.1);axes(a,'d   Peak defects after transfer','');a.set_ylabel('Dimensionless residual (1)')
 for i,y in [(0,ax[0,0]),(1,a)]:
  h,l=y.get_legend_handles_labels()
  f.legend(h,l,ncol=len(h),loc='lower center',bbox_to_anchor=(.285 if i==0 else .765,.015),columnspacing=1.,handletextpad=.35,handlelength=1.4,fontsize=9)
 save(f,'06_Transfer')
def order():
 q=data('Contrasts').query('parent=="D48"');t=data('Trajectory').query('region=="all"')
 f,gg=plt.subplots(2,2,figsize=(10.2,7.6));f.subplots_adjust(left=.099,right=.977,bottom=.103,top=.93,wspace=.295,hspace=.512)
 a=gg[0,0]
 for hist,col,m,off in [('M',teal,'o',-.065),('Rb',blue,'s',.065)]:
  v=q.query('history==@hist and contrast=="cross"').sort_values('upper')
  a.errorbar(np.arange(4)+off,[v.n32.iloc[0],v.n64.iloc[0],*v.reference],yerr=[0,0,*v['allow']],fmt=m+'-',mfc='white',mew=1.5,c=col,capsize=4,label=hist)
 a.axhline(0,c=grey,ls='--',lw=1.1);a.set(xticks=range(4),xticklabels=['32³','64³','128³','160³'],xlabel='Grid',ylabel=r'Gap difference (mol m$^{-3}$)')
 a.legend(ncol=2,loc='lower left');a.set_ylim(-53,57);axes(a,'a   D48F blocked minus D48R open')
 a=gg[0,1];v=q.query('history=="M" and upper==128').set_index('contrast').loc[['T_B','T_O','A_F','A_R','interaction']]
 a.errorbar(np.arange(5),v.reference,yerr=v['allow'],fmt='o',color=blue,capsize=4,label='128³ reference')
 scatter(a,np.arange(5)+.13,v.n64,teal,'s','64³')
 a.axhline(0,color=grey,ls='--',lw=1);a.set(xticks=range(5),xticklabels=['F−R\nblocked','F−R\nopen','O−B\nF','O−B\nR','Double\ndifference'],ylabel=r'Contrast (mol m$^{-3}$)')
 a.set_xlim(-.55,4.55);a.margins(y=.28);a.legend(loc='lower left',ncol=2,fontsize=9);axes(a,'b   Separate texture and wall effects')
 a=gg[1,0]
 for parent,col,mark in [('D48',grey,'o'),('D111',teal,'s'),('D112',blue,'^')]:
  v=t[t.parent==parent].groupby('t').R.mean()
  a.plot(v.index,v.values,marker=mark,c=col,ms=6,mec=col,mfc='white',label=parent)
 a.set(xticks=[800,850,900],xlabel='Time (s)',ylabel='RMS of H ('+unit+')');a.set_xlim(794,906);a.legend();axes(a,'c   Memory after equal inventory','xy')
 a=gg[1,1];z=data('Solves');v=z.query('step==5').groupby('n')[['wall','setup','snapshots','cuda']].median()
 a.plot(v.index,v.wall,'o-',mfc='white',c=blue,label='Solve, total');a.plot(v.index,v.cuda,'s--',c=teal,label='CUDA events');a.plot(v.index,v.setup,'^-',c=red,label='Setup')
 a.set(xticks=v.index,xlabel='Cells per axis',ylabel='Median time per trajectory (s)',yscale='log');a.legend(loc='upper left');axes(a,'d   Cost at the same 5 s step','')
 save(f,'07_Mechanism')

if __name__=='__main__':
 fields();balanceplot();masks();budget();performance();transfer();order()
