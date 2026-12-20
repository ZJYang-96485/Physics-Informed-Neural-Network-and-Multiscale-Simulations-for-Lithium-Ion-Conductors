from style import *
def jeong():
 x=get('NCA_measured');d=get('NCA_forecasts');s=get('NCA_scores').query('stop==900');n=x.id.nunique()
 pred=d[d.id==x.id.min()]
 group=x.groupby('t')
 f,axs=frame(2,2,w=9.6,h=6.8)
 for ax,field,caption,ylabel,i in [(axs[0,0],'V','Terminal voltage','Voltage (V)',0),(axs[0,1],'I','Current under voltage control','Charge current (A)',1)]:
  v=group[field].quantile([.1,.5,.9]).unstack();v=v[v.index>0]
  if field=='I':
   v=v[v.index>=750];ax.set_xlim(753,1208);ax.set_xticks([800,900,1000,1100,1200]);ax.set_ylim(2.6,9.54)
  else:ax.set_xlim(-8,1222);ax.set_ylim(3.32,4.31)
  ax.fill_between(v.index,v[.1],v[.9],color=gray,alpha=.27,lw=0)
  for m,c,ls,name in [('sphere',teal,'-','Diffusion model'),('mean',red,'--','Development mean')]:
   p=pred[(pred.model==m)&(pred.t>=v.index.min())]
   ax.plot(p.t,p[field],color=c,ls=ls,lw=1.85,label=name)
  sel=slice(None,None,3 if field=='I' else 5)
  ax.plot(v.index[sel],v[.5].values[sel],'o',mfc='white',mec=ink,mew=1.1,ms=4.6,label=f'Measured median, {n} files')
  label(ax,i,caption);style(ax,'Time since charge onset (s)',ylabel)
  if field=='V':ax.legend(loc='lower right',fontsize=9.2)
  else:ax.text(.045,.07,'Shading spans the 10th to 90th percentiles',transform=ax.transAxes,fontsize=9.2)
 ax=axs[1,0]
 for j,(m,c,name) in enumerate([('sphere',teal,'Diffusion model'),('mean',red,'Development mean')]):
  q=s[s.model==m]
  for w in [0,1]:
   v=np.sort(q[['V_MAE','VQ_MAE'][w]])
   ax.scatter(w+(j-.5)*.32+np.linspace(-.09,.09,len(v)),v,s=19,fc='white',ec=c,lw=.97)
   ax.plot([w+(j-.5)*.32-.11,w+(j-.5)*.32+.11],[np.mean(v)]*2,color=c,lw=2.6)
 ax.set_xlim(-.5,1.5);ax.set_ylim(bottom=0);ax.set_xticks([0,1],['Matched time','Matched charge'])
 label(ax,2,'Voltage error through 900 s');ax.set_ylabel('Mean absolute error (mV)');ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(2))
 ax=axs[1,1];q=s[s.model=='sphere'];taper=q.taper_s.value_counts().sort_index()
 ax.bar(taper.index,taper.values,width=6.5,fc=gray,alpha=.75)
 for m,c,ls in [('sphere',teal,'-'),('mean',red,'--')]:
  t=s[s.model==m].proxy_s.iloc[0]
  ax.axvline(t,color=c,lw=2.3,ls=ls);ax.text(t+1.6,24,str(int(t))+' s',color=c,fontsize=10,weight='bold')
 ax.set_xticks([830,840,850,860,870,880]);ax.set_xlim(822,885);ax.set_ylim(0,27)
 label(ax,3,'First sampled taper');style(ax,'Time since charge onset (s)','Measured files (count)')
 ax.text(.047,.88,'10 s sampling',transform=ax.transAxes,fontsize=10)
 finish(f,'07_Fast_charge',{'_measured':x,'_prediction':pred,'_unit_scores':s})
def matched():
 a=get('Charge_effects.csv.gz');d=get('Matched_charge');s=get('Cell_qualification')
 f,axs=frame(2,2,w=9.4,h=6.55)
 filt=a[a.contrast=='O-B'];order=sorted(filt.network.unique())
 for i,(key,ct,tit,yl) in enumerate([('V_mV','O-B','Wall activation','Voltage difference (mV)'),('V_mV','B-intact','Blocked slot versus intact','Voltage difference (mV)'),('T_C','O-B','Temperature response','Temperature difference (K)')]):
  ax=axs.flat[i];ax.axhline(0,color=gray,lw=.85,ls=':');ax.axvline(2.5,color=gray,lw=1.,ls='--')
  for p,b in a[a.contrast==ct].groupby('network'):
   color=cobalt if p[-1]=='R' else teal
   ax.plot(b.Q_Ah,b[key],color=color,lw=1.45,alpha=.78)
  label(ax,i,tit);style(ax,'Delivered charge (Ah)',yl);ax.set_xlim(-.06,4.68)
  if not i:ax.legend(handles=keylines(),loc='lower left',fontsize=9.3)
  if i==1:ax.text(.05,.08,'B minus intact',transform=ax.transAxes)
  if i==2:ax.text(.045,.86,'O minus B',transform=ax.transAxes)
 ax=axs[1,1]
 ax.axvline(1298.606,color=gray,lw=1.2,ls='--')
 for i,p in enumerate(order):
  q=s[s.network==p].set_index('form')
  ax.plot([q.loc['o','t80_s'],q.loc['b','t80_s']],[i,i],color=gray,lw=1.2)
  for k,c,marker in [('o',red,'o'),('b',ink,'s')]:
   ax.plot(q.loc[k,'t80_s'],i,marker,mfc=c,mec='white',ms=7.4,label=('Open' if k=='o' else 'Blocked') if not i else None)
 ax.set_xlim(1295,1373);ax.set_xticks([1300,1320,1340,1360]);ax.set_yticks(range(len(order)),order)
 ax.set_ylim(-.6,len(order)+1.05);ax.legend(loc='upper right',ncol=2)
 ax.set_xlabel('First passage to 80% SOC (s)');label(ax,3,'Simulated time to target')
 finish(f,'08_Reference_cell',{'_contrast':a,'_states':s,'_summary':d})
def keylines():return key(['O − B, R','O − B, F'],[cobalt,teal])
def diagnostic():
 m=get('MJ1_pairs');v=get('Prior_Optical_scores').query("model=='NMR'");j=get('Junction4096')
 f,axs=frame(1,3,w=11.4,h=3.55)
 ax=axs[0];label(ax,0,'Initial charge assumption')
 for i,(k,a) in enumerate(m.groupby('offset_Ah')):
  y=np.sort((a.rate-a.particle).values);u=np.linspace(-.18,.18,len(y))
  ax.scatter(u+i,y,s=9,ec='none',color=teal if not i else cobalt,alpha=.65)
  ax.plot([i-.22,i+.22],[np.mean(y)]*2,color=ink,lw=2.)
  ax.text(i,.92,str(int(a.win.sum()))+'/80',ha='center',transform=ax.get_xaxis_transform(),weight='bold')
 ax.set_xlim(-.55,2.55);ax.set_xticks([0,1,2],['0.0','0.7','1.4'])
 ax.set_ylim(top=max(m.rate-m.particle)*1.42)
 ax.set_ylabel('Voltage MAE gain (mV)');ax.set_xlabel('Assumed offset (Ah)');ax.axhline(0,color=gray,ls='--',lw=1)
 ax=axs[1];label(ax,1,'Optical sign failure');ax.axhline(0,color=gray,ls='--',lw=1)
 for y,c,n,z in [('observed',ink,'Optical trace','o'),('calculated',red,'Projected model','s')]:
  ax.plot(v.minute,v[y],z+'-',c=c,ms=6,mfc='white',mew=1.65,label=n)
 ax.set_xlim(2,38);ax.set_xticks([5,15,25,35]);ax.set_ylim(-.054,.128);ax.legend(loc='upper right',fontsize=9.2)
 style(ax,'Time (min)','Edge − center contrast (scaled)')
 ax=axs[2];label(ax,2,'Transverse resolution')
 for a,c,k in [(0.,teal,'Steady'),(.03,cobalt,'Transient')]:
  b=j[j.step==a].dropna(subset=['Jy_ref'])
  ax.semilogx(b.n,b.Jy_ref*1000,'o-',color=c,mfc='white',ms=5.5,mew=1.5,label=k,base=2)
 ax.axhline(1,color=red,lw=1.3,ls='--',label='Resolution floor')
 ax.set_xticks([64,256,1024,4096],[64,256,1024,4096]);ax.set_ylim(0,1.55)
 ax.set_ylabel('Restricted RMS of $J_y$ ($10^{-3}$ scaled units)');ax.set_xlabel('Fine cells per edge');ax.legend(loc='center right',fontsize=9.1)
 finish(f,'09_Limits',{'_MJ1':m,'_Xu':v,'_junction':j})
if __name__=='__main__':jeong();matched();diagnostic()
