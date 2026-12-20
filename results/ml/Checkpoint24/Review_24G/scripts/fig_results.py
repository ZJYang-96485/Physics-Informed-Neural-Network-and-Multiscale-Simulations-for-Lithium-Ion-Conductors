"""Compact reporting plots, no refitting. Dot or interval is defined by the accompanying captions."""
from style import *
if 'trial' in sys.argv:
 root=F/'tmp/scoring';tab=root/'data';tab.mkdir(exist_ok=True,parents=True)
 finish.__globals__.update(root=root,tab=tab,R=F/'work/trial')
 shutil.copyfile(R/'Contact_pairs.csv',F/'work/trial/Contact_pairs.csv')
evs=['early','equal','deadline'];when=['100','144','900']
unit=r'$\rm \mu mol\,m^{-2}\,s^{-1}$'
def panels():
 cv=get('Certificates').query('phase=="W"');v=get('Comparison');z=get('Zones')
 base=cv[cv.group=='base']
 f,axes=frame(2,2,w=9.15,h=6.8)
 for i,k in enumerate(['initial','qualified']):
  ax=axes[0,i]
  a=base.pivot_table(index='parent',columns='event',values=k,aggfunc='sum')[evs].astype(int)
  ax.imshow(a,aspect='auto',cmap=mag,vmin=0,vmax=18)
  for row,arr in enumerate(a.values):
   for j,n in enumerate(arr):ax.text(j,row,f'{n} / 18',ha='center',va='center',weight='bold',color=ink if n>=12 else 'white',size=10.5)
  ax.set_xticks(range(3),when);ax.set_yticks(range(6),a.index);ax.set_xlabel('Elapsed time (s)');ax.tick_params(length=0)
  label(ax,i,['Initial coverage','After refinement'][i])
 ax=axes[1,0];label(ax,2,'Component sensitivity')
 v=v[(v.phase=='W')&v.code.isin(base.code)]
 v=v.rename(columns={'J':'vector'})
 for j,(kind,clr,mk) in enumerate([('step',teal,'o'),('mesh',red,'s')]):
  q=v[v.change==kind]
  x=100*q.vector;y=100*q[['Jx_rel','Jy_rel','Jz_rel']].max(axis=1)
  ax.scatter(x,y,label=kind.capitalize(),edgecolors=clr,facecolors='none',s=21,lw=.9,marker=mk,alpha=.64)
 ax.set(xlim=(-.4,max(12,105*v.vector.max())),ylim=(-.6,max(15,107*v[['Jx_rel','Jy_rel','Jz_rel']].max().max())))
 ax.axvline(10,color=gray,ls='--',lw=1.1);ax.axhline(10,color=gray,ls='--',lw=1.1)
 ax.legend(loc='lower right');style(ax,'Vector movement (%)','Largest component movement (%)')
 ax=axes[1,1];label(ax,3,'Where the y error occurs')
 z=z.query('phase=="W" & change=="mesh" & event=="early"')
 z=z[z.code.isin(base[base.form=='o'].code)]
 order=['slot','exterior','junction','interface','bulk']
 u=z.groupby('zone')[['volume','share_y']].median().loc[order]*100
 for i,(k,c,t) in enumerate([('volume',gray,'Volume'),('share_y',cobalt,r'Squared $J_y$ error')]):
  ax.barh(np.arange(5)+(i-.5)*.36,u[k],.35,color=c,label=t)
 ax.set_yticks(range(5),['Slot','Exterior','Junction','Interface','Interior']);ax.invert_yaxis()
 ax.set_xlim(0,100);ax.legend(loc='upper right');ax.set_xlabel('Median share (%)')
 finish(f,'04_Coverage',{'_tests':v,'_codes':base,'_zones':z})
def scores():
 p=get('Performance.csv.gz');x=get('Family.csv.gz')
 q=p[(p['set']=='qualified')&(p.target=='raw_rms')]
 f,axes=frame(2,2,w=9.35,h=7.05)
 ax=axes[0,0];label(ax,0,'Absolute RMS level')
 s=x[(x['set']=='qualified')&(x.target=='raw_rms')&(x.contrast=='level')&(x.event=='deadline')].dropna(subset=['MAE'])
 for i,(model,c,txt) in enumerate([('coarse',ink,'32³'),('gain',teal,'Scaled'),('ridge',red,'Ridge'),('average',gold,'Orientation')]):
  a=s[s.model==model].sort_values('parent')
  ax.scatter(np.arange(len(a))+.16*(i-1.5),a.MAE,color=c,s=26,edgecolors='white',linewidth=.55,zorder=4)
 ax.set_yscale('log');ax.set_xticks(range(len(a)),a.parent);ax.set_ylabel('MAE ('+unit+')')
 ax.legend(handles=[Line2D([],[],marker='o',ls='none',color=c,label=l) for c,l in zip([ink,teal,red,gold],['32³','Scaled','Ridge','Orientation'])],ncol=2,loc='center',columnspacing=.8,handletextpad=.1)
 ax=axes[0,1];label(ax,1,'Earlier clocks and new history')
 for j,(k,c,txt) in enumerate([('level',teal,'D17'),('level-N1',cobalt,'N1')]):
  a=q[(q.contrast==k)&(q.model=='gain')].set_index('event').loc[evs]
  ax.errorbar(np.arange(3)+.14*(j-.5),a.gain,yerr=[a.gain-a.lower,a.upper-a.gain],color=c,marker=['o','s'][j],capsize=3,ls='none',label=txt)
 ax.set_xticks(range(3),when);ax.set_xlim(-.35,2.35);ax.axhline(0,color=gray,lw=.95);ax.legend(ncol=2)
 ax.set(ylabel='MAE reduction ('+unit+')',xlabel='Elapsed time (s)')
 for idx,keys,names,title in [(2,['wall-own','wall-Hb','wall-Ho','wall-N1'],['Own','$H_b$','$H_o$','N1'],'Open minus blocked'),(3,['texture-own','texture-Rb','texture-N1'],['Own','Common Rb','N1'],'Texture F minus R')]:
  ax=axes[1,idx-2];label(ax,idx,title)
  for j,(ev,t,col) in enumerate(zip(evs,when,[gold,cobalt,teal])):
   a=q[(q.model=='gain')&(q.event==ev)].set_index('contrast').loc[keys]
   ax.errorbar(np.arange(len(keys))+(j-1)*.2,a.gain,yerr=[a.gain-a.lower,a.upper-a.gain],color=col,marker=['^','s','o'][j],capsize=2.4,ls='none',label=t+' s',ms=5.3,lw=1.45)
  ax.set_xticks(range(len(keys)),names);ax.axhline(0,color=ink,lw=.85)
  ax.set_ylabel('MAE reduction ('+unit+')');ax.set_xlabel('Prescribed history')
  bottom,top=ax.get_ylim();ax.set_ylim(bottom,top+.26*(top-bottom));ax.legend(ncol=3,loc='upper center',handletextpad=.2,columnspacing=.7)
 finish(f,'05_Transfer',{'_equal':q,'_family':s})
def wall():
 obs=get('Locations');d=get('Contrasts.csv.gz')
 f,axes=frame(2,2,w=9.1,h=6.85)
 ax=axes[0,0];label(ax,0,'Opening the same slot')
 a=d[(d.target=='raw_rms')&(d['set']=='qualified')&(d.event=='deadline')&d.admit]
 b=a[a.contrast.isin(['wall-Hb','wall-Ho','history-B','history-O','interaction'])]
 for i,(txt,y) in enumerate([('wall-Hb',0),('wall-Ho',1),('history-B',2),('history-O',3)]):
  g=b[b.contrast==txt]
  for k,clr,m in [('R',cobalt,'o'),('F',red,'s')]:
   v=g[g.pair==k]
   ax.scatter(v.truth,np.full(len(v),y)+(.11 if k=='R' else -.11),ec=clr,fc='white',s=24,lw=1.1,marker=m,label=('Random (R)' if k=='R' else 'Radial (F)') if not i else None)
 ax.set_yticks(range(4),['Wall / $H_b$','Wall / $H_o$','History / B','History / O']);ax.set_ylim(3.6,-.6)
 ax.legend(loc='lower left');ax.set_xlabel('Change in RMS flux ('+unit+')')
 ax=axes[0,1];label(ax,1,'History and interaction')
 for i,(txt,t) in enumerate(zip(['history-B','history-O','interaction'],['B','O','O − B'])):
  g=b[b.contrast==txt]
  for k,clr,m in [('R',cobalt,'o'),('F',red,'s')]:
   v=g[g.pair==k]
   ax.scatter(i+(.11 if k=='R' else -.11)+np.linspace(-.046,.046,len(v)),v.truth*1000,ec=clr,fc='white',s=29,marker=m,lw=1.2)
 ax.axhline(0,color=gray,lw=.9);ax.set(xlim=(-.5,2.5),xticks=range(3),xticklabels=['B','O','O − B'],xlabel='Wall condition',ylabel=r'History effect ($\rm nmol\,m^{-2}\,s^{-1}$)')
 z=obs.query('grid=="W" & n==128 & eligible128')
 ax=axes[1,0];label(ax,2,'Localization by distance')
 for j,(ev,col) in enumerate(zip(evs,[gold,cobalt,teal])):
  v=z[(z.event==ev)&(z.contrast=='wall Hb')].groupby('delta').share
  ax.plot(v.median().index,v.median().values*100,marker=['^','s','o'][j],color=col,label=when[j]+' s')
  ax.fill_between(v.median().index,100*v.min(),100*v.max(),color=col,alpha=.08)
 vol=z.groupby('delta').volume.median()*100;ax.plot(vol.index,vol.values,ls='--',color=gray,label='Volume')
 ax.set_xticks([.125,.25,.375,.5]);ax.set_ylim(0,100);ax.legend(ncol=2,columnspacing=.75,loc='upper left')
 style(ax,'Distance from slot (µm)','Cumulative share (%)')
 ax=axes[1,1];label(ax,3,'Wall throughput and redistribution')
 for ev,col,m,t in zip(evs,[gold,cobalt,teal],['^','s','o'],when):
  w=z[(z.delta==.25)&(z.contrast=='wall Hb')&(z.event==ev)]
  ax.scatter(w.slot_share*100,w.share*100,facecolors='white',edgecolors=col,lw=1.3,marker=m,s=36,label=t+' s')
 style(ax,'Slot current / net current (%)','Squared change within 0.25 µm (%)')
 ax.legend(loc='best',ncol=1)
 finish(f,'06_Wall',{'_native':z,'_contrasts':b})
def conduct():
 g=get('Conductance');z=get('Contact_pairs');p=get('Performance.csv.gz')
 f,axes=frame(1,2,w=9.3,h=3.85)
 ax=axes[0];label(ax,0,'Changing the electrode contact')
 for i,(t,a,c) in enumerate([('Axial',100*g[g.axis==0].confirm,teal),('Transverse',100*g[g.axis>0].confirm,red),('Original',z.old_move*100,gold),('Patch',z.patch_move*100,cobalt)]):
  ax.scatter(i+np.linspace(-.12,.12,len(a)),a,s=18,edgecolors=c,facecolors='white',lw=1.1)
 ax.set_yscale('log');ax.set_xlim(-.5,3.5);ax.set_xticks(range(4),['Axial','Transverse','Original','Patch'])
 ax.axhline(5,color=ink,ls='--',lw=1.25);ax.set_ylabel(r'$|G_{96}/G_{128}-1|$ (%)');ax.set_xlabel('D21–26                         D19–20')
 ax=axes[1];label(ax,1,'Axial prediction on fresh grains')
 d=g[g.eligible&(g.axis==0)]
 v=d[['G96','G32','ridge','average']].values
 lo,hi=np.min(v)-.022,np.max(v)+.022
 ax.plot([lo,hi],[lo,hi],c=gray,ls='--',lw=1.4)
 for k,c,t,m in [('average',gold,'Orientation','^'),('G32',ink,'32³','o'),('ridge',teal,'Ridge','s')]:
  ax.scatter(d.G96,d[k],s=35,marker=m,edgecolors=c,facecolors='white',lw=1.2,label=t)
 ax.set(xlim=(lo,hi),ylim=(lo,hi));ax.legend(loc='best')
 style(ax,r'Reference $G_{x,96}$ (scaled)',r'Predicted $G_x$ (scaled)')
 finish(f,'07_Conductance',{'_old':z,'_new':g})
if __name__=='__main__':panels();scores();wall();conduct()
