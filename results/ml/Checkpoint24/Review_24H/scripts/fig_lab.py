from style import *
from fig_main import ji,ci,legend
def diagnostics():
 x=get('D21');z=get('Residuals')
 fig,axes=frame(2,2,w=9.3,h=6.65)
 ax=axes[0,0];label(ax,0,'Historical failures')
 a=x[x.failed];s=a.query("stage=='D' and low_n==128").sort_values('Jy')
 ax.axhline(10,ls='--',color=ink,lw=1.15)
 for k,(st,n,name,c) in enumerate([('D',128,'128–160',red),('D',160,'160–192',cobalt),('A',128,'Projected law',teal)]):
  y=a[(a.low_n==n)&(a.stage==st)].set_index(['code','event']).loc[s.set_index(['code','event']).index]
  ax.scatter(np.arange(1,26),100*y.Jy,facecolor='white',edgecolor=c,s=26,marker='o^s'[k],label=name,linewidth=1.2)
 ax.set_ylim(5.65,12.15);ax.legend(loc='lower left',ncol=3,fontsize=9,columnspacing=.6,handletextpad=.15)
 style(ax,'Event ordered by original error',r'$J_y$ movement (%)')
 ax.set_xticks([1,5,10,15,20,25])
 ax=axes[0,1];label(ax,1,'The reference matters')
 y=x.query("stage=='D' and low_n==128 and event=='early' and code.str.endswith('_1_Rb')",engine='python')
 ax.plot([3.1,5.8],[.31,.58],ls='--',color=gray,lw=1.1)
 for i,p in enumerate(['D21F','D21R','D26F']):
  for u,m in zip('bo','os'):
   q=y[y.code==p+'_'+u+'_1_Rb'].iloc[0];c=[red,teal,cobalt][i]
   ax.scatter(q.ref,q.num,s=48,marker=m,color=c)
   ax.annotate(p+' '+u.upper(),(q.ref,q.num),xytext=(7,4) if q.ref<5.5 and q.code!='D21F_b_1_Rb' else (-7,5),ha='left' if q.ref<5.5 and q.code!='D21F_b_1_Rb' else 'right',textcoords='offset points',size=9)
 style(ax,'Reference RMS'+ji,'RMS difference'+ji);ax.set(xlim=(3,7),ylim=(.29,.6))
 ax.text(3.32,.53,'Dashed line at 10%',fontsize=9,color=gray)
 z=z.query("failed and stage=='D' and low_n==128")
 for j,ms in enumerate(['one cell','0.125um']):
  ax=axes[1,j];label(ax,2+j,['One-cell partition','0.125 µm neighborhood'][j])
  y=z[z['mask']==ms].groupby('zone')[['volume','sq_y']].median().loc[['exterior','slot','junction','interface','bulk']]
  q=np.arange(5)
  for k,c,lb in [('volume',gray,'Volume'),('sq_y',teal,'Squared error')]:
   ax.bar(q+(-.175 if k=='volume' else .175),y[k]*100,.34,color=c,label=lb)
  style(ax,None,'Median share (%)');ax.set_xticks(q,['Outer','Slot','Triple','Grain','Interior']);ax.xaxis.set_minor_locator(ticker.NullLocator())
  ax.set_ylim(0,101)
  if not j:ax.legend(loc='upper left')
 finish(fig,'04_Residuals',{'_cases':x,'_zones':z})
def contacts():
 x=get('Patch');q=get('Patch_160');assert len(q)==48
 fig,a=frame(1,2,w=9.3,h=3.62)
 for k in range(2):
  ax=a[k];label(ax,k,['Physical transverse contacts','The same patch after refinement'][k])
  ax.axhline(5,c=gray,lw=1.1,ls='--')
  for j,axis in enumerate([1,2]):
   y=q[q.axis==axis].copy()
   y['rank']=y.G_first.rank(method='first')
   for i,s in enumerate([['G_first','G_last'],['G_last','last']][k]):
    x0=y['rank']+j*26
    ax.scatter(x0,100*y[s],s=26,marker='os'[i],edgecolor=[red,teal][i],lw=1.35,facecolor='white')
  style(ax,'Cases ordered by initial movement','Conductance movement (%)')
  ax.set_ylim(-.45,10.9 if not k else 6.6)
  ax.set_xticks([12,38],['$y$ contacts','$z$ contacts']);ax.xaxis.set_minor_locator(ticker.NullLocator())
  ax.axvline(25,c=lt,lw=1.3,zorder=0)
  legend(ax,[['64 → 96','96 → 128'],['96 → 128','128 → 160']][k],[red,teal],'os','upper center',2)
 finish(fig,'05_Patch',{'_all':x,'_transverse':q})
def junction():
 x=get('Junction_refined');y=get('Extrusion');z=get('Extrusion1024')
 fig,a=frame(w=9.35,h=3.73)
 ax=a[0];label(ax,0,'Rotated three-grain junction')
 ax.axhline(1e-6,c=gray,ls='--',lw=1.1)
 for i,n in enumerate([4,8,16]):
  for j,tilt in enumerate([0,1]):
   p=x[(x.n==n)&(x.tilted==tilt)].sort_values('step')
   ax.loglog(p.step,p.trace_test,marker='o^s'[i],color=[ink,red,teal][i],ls='-' if j else ':',ms=5.9,mfc='white',label=str(n)+'³' if j else '')
 ax.legend(loc='upper left',ncol=3,columnspacing=.8,handlelength=1.2)
 ax.set(ylim=(3.4e-7,6.6e-6),xlabel='Time step (dimensionless)',ylabel='Peak interface error (dimensionless)')
 ax.set_xticks([.000625,.00125,.0025,.005],['0.000625','0.00125','0.00250','0.00500']);ax.xaxis.set_minor_locator(ticker.NullLocator())
 ax=a[1];label(ax,1,'Aligned conducting sheet')
 p=pd.concat([y,z[z.n==1024]]).query('n>4')
 for i,(t,c) in enumerate([(0.,cobalt),(.03,teal)]):
  r=p[p.step==t];ax.semilogx(r.n,r.Jy*100,c=c,label=['Steady','One step'][i],base=2)
  for resolved in [True,False]:
   q=r[r.resolved_y==resolved]
   ax.scatter(q.n,q.Jy*100,c=c if resolved else 'white',edgecolor=c,linewidth=1.2,zorder=3)
 ax.axhline(10,c=gray,lw=1,ls='--');ax.set_xticks([8,16,32,64,128,256,512,1024],['8','16','32','64','128','256','512','1024'])
 ax.set(xlabel='Finer grid size per axis',ylabel=r'$J_y$ movement (%)',ylim=(0,62))
 ax.text(.04,.04,'Hollow markers below resolution floor',transform=ax.transAxes,fontsize=9.2)
 ax.legend(loc='upper right')
 finish(fig,'06_Junction',{'_time':x,'_mesh':p})
def experimental():
 x=get('Partial_traces.csv.gz');q=x.query("assumed_offset_Ah==0")
 y=get('Voltage_summary')
 fig,axes=frame(3,2,w=9.4,h=8.65);p=axes.ravel()
 labels=['Recorded current','Charge from current','Measured terminal voltage','Voltage versus charge','Conditional voltage change','Prediction minus observation']
 for j,ax in enumerate(p):
  label(ax,j,labels[j])
  style(ax,'Charge (Ah)' if j==3 else 'Step clock (s)',['Current (A)','Charge (Ah)','Voltage (V)','Voltage (V)','Change from 10 s (mV)','Error (mV)'][j])
  if j==5:ax.axhline(0,lw=1,color=gray,ls='--')
  if j!=3:ax.set_xticks([10,100,200,300])
  for i,pg in enumerate(['sequence','dynamic']):
   tmp=q[q.program==pg];v=tmp[tmp.model=='particle']
   xx=v.groupby('t').mean(numeric_only=True);a=xx.index if j!=3 else xx.integral_Ah
   if j<5:
    col=['observed_A','integral_Ah','V_measured_V','V_measured_V','observed_delta_mV'][j]
    pr=v.groupby('t')[col]
    ax.fill_between(a,pr.min(),pr.max(),color=[cobalt,red][i],alpha=.12,lw=0)
    ax.plot(a,xx[col],c=[cobalt,red][i],ls='-' if not i else '--',label=['Sequence, 72 files','Dynamic, 8 files'][i])
   if j==5:
    for m in ['particle','rate']:
     val=tmp[tmp.model==m].groupby('t').error_mV.mean()
     ax.plot(val.index,val.values,ls='-' if m=='particle' else '--',color=[cobalt,red][i])
   if j==4 and not i:
    for m,c,l in [('particle',teal,'Particle'),('rate',ink,'Empirical')]:
     val=q[q.model==m].groupby('t').delta_mV.mean()
     ax.plot(val.index,val.values,c=c,ls=':' if m=='particle' else '-.',label=l)
  if j==2:ax.legend(loc='upper left',fontsize=9)
  if j==4:ax.legend(loc='lower right',fontsize=8.6,ncol=2,columnspacing=.9)
  if j==5:ax.legend(handles=key(['Particle','Empirical'],[ink,ink],['-','--']),fontsize=9,loc='lower left',ncol=2)
  if j==0:ax.ticklabel_format(useOffset=False,style='plain',axis='y');ax.set_yticks(np.arange(6.9994,7.0011,.0004));ax.yaxis.set_major_formatter(ticker.FormatStrFormatter('%.4f'))
 finish(fig,'10_Forced_replay',{'_data':q,'_scores':y})
def limits():
 s=get('Voltage_summary').query('stop==300')
 c=get('Current_summary').query("model in ['rate','particle']")
 z=get('Optical_scores').query("model=='NMR'")
 fig,a=frame(1,3,w=10.5,h=3.35)
 ax=a[0];label(ax,0,'Starting inventory')
 for i,p in enumerate(['sequence','dynamic']):
  for j,m in enumerate(['particle','rate']):
   r=s[(s.model==m)&(s.program==p)]
   ax.plot(r.offset_Ah,r.MAE,c=[cobalt,red][i],ls=['-','--'][j],marker='os'[j],mfc='white',ms=6)
 ax.set_xticks([0,.7,1.4]);style(ax,'Assumed offset (Ah)','Voltage change MAE (mV)')
 ax.legend(handles=key(['Sequence','Dynamic'],[cobalt,red]),fontsize=9,loc='upper left')
 ax=a[1];label(ax,1,'Current during taper')
 for j,m in enumerate(['particle','rate']):
  r=c[c.model==m].set_index('window').loc[['shared900','common']]
  ax.bar(np.arange(2)+.17*(2*j-1),r.mean_A,width=.32,color=[teal,ink][j],label=['Particle','Empirical'][j])
 style(ax,None,'Current MAE (A)');ax.set_xticks([0,1],['To 900 s','Common CV']);ax.xaxis.set_minor_locator(ticker.NullLocator());ax.set_ylim(0,1.09);ax.legend(fontsize=8.9)
 ax=a[2];label(ax,2,'Optical contrast')
 ax.axhline(0,c=gray,lw=1,ls='--')
 for k,v in enumerate(['observed','calculated']):
  ax.plot(z.minute,z[v],marker='os'[k],ms=6,mfc='white',c=[ink,red][k],label=['Observed','Projected'][k])
 style(ax,'Time (min)','Edge − center (source units)');ax.set_xticks([5,15,25,35]);ax.set_ylim(-.046,.084);ax.legend(loc='lower left',fontsize=9)
 finish(fig,'11_Validation_limits',{'_sensitivity':s,'_current':c,'_optics':z})
if __name__=='__main__':
 for fn in sys.argv[1:] or ['diagnostics','junction','experimental','limits','contacts']:globals()[fn]()
