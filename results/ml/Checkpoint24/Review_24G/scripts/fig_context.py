from style import *
f,axes=frame(2,2,w=9.25,h=6.75)
unit=r'$\rm \mu mol\,m^{-2}\,s^{-1}$'
d=get('Forecasts').query('target=="raw_rms"').merge(get('Input'),on=['code','event'])
d=d[d.group.isin(['base','new'])]
x=get('Sensitivity').query('qualified & phase=="A"')
v=get('Contrasts.csv.gz');v=v[(v['set']=='qualified')&(v.target=='raw_rms')&(v.event=='deadline')&(v.contrast=='history-N1-Rb')]
clocks=['early','equal','deadline'];times=['100','144','900']
ax=axes[0,0];label(ax,0,'Departure from calibration')
lo,hi=read(B/'locked_plan.json')['coefficients']['range']
ax.axhspan(lo,hi,color=gold,alpha=.18,label='Training')
for j,(k,col,lab) in enumerate([('base',ink,'D17'),('new',teal,'N1')]):
 for i,ev in enumerate(clocks):
  q=d[(d.group==k)&(d.event==ev)]
  ax.scatter(i+(j-.5)*.32+np.linspace(-.085,.085,len(q)),q.normalized,ec=col,fc='white',s=12,lw=.85,alpha=.9,label=lab if not i else None)
ax.set(xlim=(-.5,2.5),xticks=range(3),xticklabels=times,ylim=(0,5.5),xlabel='Elapsed time (s)',ylabel=r'$M_{32}/(Q D_0 c_*/L)$ (scaled)')
ax.legend(loc='lower left',ncol=1)
ax=axes[0,1];label(ax,1,'Legacy ridge correction')
q=d[d.group=='base'].groupby('event')[['drift','term']].mean().loc[clocks]
for j,(y,col,lab) in enumerate([(q.drift,gold,'Loss term'),(q.term,cobalt,'Proportional'),(q.sum(axis=1),ink,'Net')]):
 ax.bar(np.arange(3)+.24*(j-1),y,.22,color=col,label=lab)
ax.axhline(0,color=ink,lw=.85);ax.set(xticks=range(3),xticklabels=times,xlabel='Elapsed time (s)',ylabel='Added flux ('+unit+')')
ax.legend(loc='upper left')
ax=axes[1,0];label(ax,2,'Two ways to align histories')
for i,k in enumerate(['history_B','history_O']):
 for j,fld in enumerate(['control','test']):
  h=x[x.quantity==k].groupby('event')[fld].mean().loc[clocks]*1000
  ax.plot(range(3),h,color=[teal,red][i],ls=['-','--'][j],marker=['o','s'][j],mfc='white',label=['B','O'][i]+[' · time',' · loss'][j])
ax.set(xlim=(-.25,2.25),xticks=range(3),xticklabels=times,xlabel='Nominal clock (s)',ylabel=r'History shift ($\rm nmol\,m^{-2}\,s^{-1}$)')
a,b=ax.get_ylim();ax.set_ylim(a,b+.33*(b-a));ax.legend(ncol=2,loc='upper center',columnspacing=1)
ax=axes[1,1];label(ax,3,'Same final loss, different rate')
for i,(pair,clr,m) in enumerate(zip(['Rb','Ro','Fb','Fo'],[ink,cobalt,teal,red],['o','s','^','D'])):
 a=v[v.pair==pair].sort_values('parent')
 ax.errorbar(np.arange(len(a))+(i-1.5)*.18,a.truth,yerr=a.radius,capsize=2.3,marker=m,color=clr,mfc='white',lw=1.25,ls='none',ms=5,label=pair[0]+' / '+pair[1].upper())
ax.axhline(0,color=gray,ls='--',lw=1)
ax.set(xticks=range(len(a)),xticklabels=a.parent,ylabel='N1 minus Rb ('+unit+')',xlabel='Parent grain network')
ax.set_ylim(-.2,3.65);ax.legend(ncol=2,loc='lower center',bbox_to_anchor=(.5,.12))
finish(f,'10_History',{'_inputs':d,'_matching':x,'_reserved':v})
