from style import *
from matplotlib.cm import ScalarMappable
def data(k):
 dest=R if (R/'Levels.csv').exists() else F/'tmp/both'
 return pd.read_csv(dest/(k+'.csv'))
def row(f,ax,q,labels):
 for j,d in enumerate(ax):
  for i in range(0,len(q),2):d.axvspan(i-.5,i+.5,color='#F0F4F6',lw=0,zorder=-3)
  d.set_xticks(np.arange(len(q)),q,rotation=40 if len(q)>8 else 0,fontsize=9.8)
  d.set_xlim(-.52,len(q)-.48)
  if len(q)>6:d.axvline(5.5,color=gray,lw=1.,ls=':')
  d.yaxis.set_minor_locator(ticker.AutoMinorLocator(2))
  d.set_ylabel(labels[j])
def weak():
 d=data('Quarter').query("t==900 and quantity=='ext_lag'");k=data('Quarter_texture').query("t==900 and quantity=='ext_lag'")
 fig,ax=frame(2,2,w=9.5,h=6.9)
 names=sorted(d.parent.unique());x=np.arange(len(names))
 row(fig,ax.flat,names,['Wall response fraction, $f$','Curvature, $C$ (mol m$^{-3}$)','Absolute error (mol m$^{-3}$)','F − R contrast (mol m$^{-3}$)'])
 for i,t in enumerate('RF'):
  for j,h in enumerate(['Rb','M']):
   a=d[(d.texture==t)&(d['hist']==h)].set_index('parent').loc[names]
   u=x-.29+.39*i+.17*j;col=[cobalt,teal][i]
   marker=dict(fmt=['o','s'][j],ms=5.3,color=col,mfc=['white',col][j],mew=1.15,elinewidth=1.1,capsize=2)
   ax[0,0].errorbar(u,a.f,yerr=np.stack([a.f-a.f_min,a.f_max-a.f]),**marker)
   ax[0,1].errorbar(u,a.C,yerr=a.C_a,**marker,label=f'{t} / {h}')
 ax[0,0].axhline(.25,c=red,lw=1.4,ls='--');ax[0,0].set_ylim(.228,.415)
 ax[0,0].text(.025,.04,'Linear response',color=red,transform=ax[0,0].transAxes,fontsize=9.2)
 ax[0,1].axhline(0,c=gray,lw=1.)
 ax[0,1].set_ylim(-175,10);ax[0,1].legend(loc='lower center',ncol=4,fontsize=8.7,columnspacing=.7,handlelength=.9)
 g=d.groupby('parent').mean(numeric_only=True).loc[names]
 for bc,h in [(red,'linear'),(teal,'coarse')]:
  ax[1,0].plot(x,g['error_'+h],'o' if h=='coarse' else 's',c=bc,label='Coarse P solve' if h=='coarse' else 'Coarse B/O line',ms=6.6,zorder=3)
 for l,v in enumerate(g.itertuples()):ax[1,0].plot([l,l],[v.error_linear,v.error_coarse],color=gray,lw=1.)
 ax[1,0].set_ylim(0,max(g.error_linear)*1.17);ax[1,0].legend(loc='lower center',ncol=2,fontsize=9)
 ax[1,1].axhline(0,color=gray,lw=1)
 for j,h in enumerate(['Rb','M']):
  a=k[k['hist']==h].set_index('parent').loc[names]
  ax[1,1].errorbar(x-.11+.22*j,a.high,yerr=a.radius,color=ink,fmt=['o','s'][j],mfc=['white',ink][j],mew=1.2,ms=5.3,lw=1.2,capsize=2,label=h)
 ax[1,1].legend(loc='upper right',ncol=2);ax[1,1].set_ylim(-1200,430)
 for i,t in enumerate(['Fraction of full exchange effect','Departure from interpolation','Prospective error by network','Orientation effect at quarter strength']):label(ax.flat[i],i,t)
 finish(fig,'06_Quarter_exchange',{'_response':d,'_assignment':k})
def proj():
 d=get('Projection');s=get('Registration')
 with np.load(R/'Projection.npz') as z:arr=dict(z)
 fig=plt.figure(figsize=(9.7,6.9));axs=[fig.add_axes(rec) for rec in [[.052,.55,.38,.385],[.49,.55,.38,.385],[.091,.087,.354,.34],[.58,.087,.367,.34]]]
 for i,k in enumerate('BO'):
  a=axs[i];image=a.imshow(arr[k].T,interpolation='nearest',origin='lower',extent=(-2,2,-2,2),cmap=div,norm=colors.Normalize(-240,240))
  c=(np.arange(160)+.5)*.025-2
  for p,ls in [('near','solid'),('far','dashed')]:a.contour(c,c,arr[p].T.astype(float),levels=[.5],linewidths=.8,colors=[ink],linestyles=ls)
  label(a,i,('Blocked' if i==0 else 'Open')+'   /   projection')
  a.set_xlabel('$y$ (µm)',labelpad=1);a.set_ylabel('$z$ (µm)');a.tick_params(direction='out',top=False,right=False,length=3)
  a.set_xticks(range(-2,3));a.set_yticks(range(-2,3))
 cb=fig.colorbar(image,cax=fig.add_axes([.865,.579,.013,.32]),extend='both',ticks=np.arange(-240,241,120))
 cb.set_label('Projected Δ$c$ (mol m$^{-3}$)')
 for i,a in enumerate(axs[2:]):
  a.axhline(0,color=gray,ls='--',lw=1.)
  for k,co,m,t in zip('BO',[ink,red],['s','o'],['Blocked','Open']):
   b=d[(d.wall==k)&(d.shift_z_nm==0)] if not i else pd.concat([d[(d.wall==k)&(d.shift_z_nm!=0)&(d.fwhm_um==.1)],s[s.wall==k]]).sort_values('shift_z_nm')
   a.plot(1000*b.fwhm_um if not i else b.shift_z_nm,b.contrast,marker=m,ms=6,lw=1.6,c=co,label=t)
  label(a,i+2,['Blur sensitivity','Registration sensitivity'][i])
  style(a,['Blur FWHM (nm)','Shift of M along $z$ (nm)'][i],'Near − far (mol m$^{-3}$)')
  a.set_ylim(-95,52)
  if not i:a.legend(loc='lower left',ncol=2,fontsize=9.4)
 finish(fig,'12_Imaging_test',{'_native':d,'_subpixel':s},arr)
def prediction():
 a=data('Parent_error');e=data('Gain_by_parent')
 names=sorted(a.parent.unique());x=np.arange(len(names))
 f,ax=frame(2,2,w=10.2,h=7.05)
 for j,kind in enumerate(['level','interaction']):
  a0=a[(a.kind==kind)&(a['hist']=='M')]
  row(f,[ax[0,j],ax[1,j]],names,[r'MAE (mol m$^{-3}$)',r'MAE gain (mol m$^{-3}$)'])
  for i,(model,c,m,name) in enumerate([('physics',ink,'s','Coarse'),('slope',teal,'o','Slope'),('ridge',gold,'^','Ridge')]):
   p=a0[a0.model==model].set_index('parent').reindex(names)
   ax[0,j].plot(x-.2+.2*i,p.mae,m,c=c,label=name,ms=6.2,mec='white',mew=.5)
  ax[0,j].set_ylim(0,1.22*a0.loc[a0.model!='zero','mae'].max())
  if j==0:ax[0,j].legend(ncol=3,loc='upper center',columnspacing=.72,fontsize=9.5,handlelength=1)
  sub=e[(e.kind==kind)&(e.baseline=='physics')&(e.challenger=='slope')]
  b=ax[1,j];b.axhline(0,color=ink,lw=1)
  for offset,h,col,mark in [(-.115,'Rb',cobalt,'s'),(.115,'M',teal,'o')]:
   g=sub[sub['hist']==h].set_index('parent').reindex(names)
   b.vlines(x+offset,g.floor,g.gain,color=col,lw=1.4)
   b.plot(x+offset,g.floor,'_',ms=7,mew=1.55,color=col)
   b.plot(x+offset,g.gain,mark,c=col,label=h,ms=5.5)
  lo=min(sub.floor.min(),0);hi=max(sub.gain.max(),0);b.set_ylim(lo-(hi-lo)*.16,hi+(hi-lo)*.13)
  label(ax[0,j],j,['Absolute gap under M','Wall × orientation under M'][j])
  label(b,2+j,['Slope gain on absolute gaps','Slope gain on interactions'][j])
  if j==0:b.legend(loc='lower left',ncol=2,fontsize=9.5)
 finish(f,'02_Prediction',{'_errors':a,'_gain':e})
def interactions():
 d=data('Wall').query("t==900 and quantity=='ext_lag'");names=sorted(d.parent.unique());x=np.arange(len(names))
 f,ax=frame(2,2,w=10.3,h=7.1)
 for i,(title,k) in enumerate([('Blocked and open under M','T'),('Signed interaction','I'),('Reduction in contrast magnitude','attenuation'),('Change in bulk spread under M','SD')]):
  a=ax.flat[i]
  row(f,[a],names,[['F − R (mol m$^{-3}$)','$I$ (mol m$^{-3}$)','$|T_B|−|T_O|$ (mol m$^{-3}$)','SD change, F − R (mol m$^{-3}$)'][i]])
  a.axhline(0,color=gray,lw=1.)
  for j in range(2):
   if i in [0,3]:
    q=d if not i else data('Wall').query("t==900 and quantity=='SD'")
    g=q[q['hist']=='M'].set_index('parent').reindex(names);v=['TB','TO'][j];r=v+'_a'
    legend=['Blocked','Open'][j];c=[ink,red][j]
   else:
    legend=['Rb','M'][j];g=d[d['hist']==legend].set_index('parent').reindex(names);v=k;r='I_a';c=[cobalt,teal][j]
   y=g[v];err=g[r]
   a.errorbar(x-.12+.24*j,y,err,fmt=['s','o'][j],color=c,mfc=c,capsize=2,ms=4.7,elinewidth=1.13,label=legend)
  label(a,i,title)
  a.margins(y=.2)
  lo,hi=a.get_ylim();a.set_ylim(lo,hi+.045*(hi-lo))
  if i<2:a.legend(ncol=2,loc='upper right',fontsize=9.3,handlelength=.85)
 finish(f,'03_Interaction',data('Wall').query("t==900"))
def decay():
 v=data('Signed_fields');a=v[(v.effect.isin(['history_B','history_O']))&v.valid]
 f,ax=frame(2,2,w=9.6,h=6.9)
 for j,k in enumerate(['history_B','history_O']):
  c=[ink,red][j];lbl=['Blocked','Open'][j]
  w=a[(a.effect==k)&(a.region=='all')]
  for _,q in w.groupby(['parent','texture']):
   if len(q)!=3:continue
   q=q.sort_values('t')
   for i,col in enumerate(['rms','delta_c']):
    ax.flat[i].plot(q.t,q[col],lw=.94,alpha=.32,color=c)
  for i,col in enumerate(['rms','delta_c']):
   m=w.groupby('t')[col].median()
   ax.flat[i].plot(m.index,m.values,'o-',color=c,lw=2.5,ms=6,label=lbl)
 for i,a0 in enumerate(ax.flat[:2]):
  label(a0,i,['Residual signed flux','Concentration redistribution'][i])
  style(a0,'Time (s)',[r'RMS $\|\Delta\mathbf{J}\|$ ($\rm\mu mol\,m^{-2}\,s^{-1}$)','RMS Δ$c$ (mol m$^{-3}$)'][i]);a0.set_xticks([800,850,900]);a0.set_xlim(792,908)
  a0.set_ylim(bottom=0);a0.legend(loc='lower left',ncol=2,fontsize=9.4)
 z=a[(a.region=='all')&(a.t==900)];w=a[(a.region=='near')&(a.t==900)]
 for i,(q,k) in enumerate([(z,'ratio'),(w,'squared_share')]):
  names=sorted(q.parent.unique());x=np.arange(len(names));a0=ax.flat[2+i]
  row(f,[a0],names,[['Signal / allowance','Near-slot share (%)'][i]])
  for j,ef in enumerate(['history_B','history_O']):
   g=q[q.effect==ef]
   for t in 'RF':
    y=g[g.texture==t].set_index('parent').reindex(names)[k]
    a0.plot(x+(-.19+.38*j)+(-.069 if t=='R' else .069),y*(100 if i else 1),'o' if t=='R' else 's',color=[ink,red][j],ms=4.85,mfc='white' if t=='R' else [ink,red][j],mew=1.22)
  ref=w.volume_fraction.mean()*100 if i else 1
  a0.axhline(ref,c=gray,ls='--',lw=1.1)
  a0.set_ylim(0,a0.get_ylim()[1]*1.08)
  label(a0,2+i,['Resolution at 900 s','Squared flux difference at 900 s'][i])
 finish(f,'05_Memory',a)
if __name__=='__main__':
 weak();proj()
 if 'limited' not in sys.argv:prediction();interactions();decay()
