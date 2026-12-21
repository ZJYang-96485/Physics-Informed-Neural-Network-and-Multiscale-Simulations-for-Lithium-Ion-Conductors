from fig_science import *
def tapers():
 q=get('Cell_overlay').query('threshold==.99 and program!="D3Fast"')
 fig,axs=panels(6.5);fig.subplots_adjust(bottom=.16,hspace=.54)
 for i,(pr,offset) in enumerate([('D1Slow',870),('D2Fast',720)]):
  for j,w in enumerate(['fixed','aligned']):
   d=q.query('program==@pr and window==@w');ax=axs[i,j];a=d.query("model=='mean'").pivot(index='sec',columns='id',values='obs')
   t=a.index.values+(offset if not j else 0)
   ax.plot(t,a.values,lw=.7,alpha=.39,color=gray)
   ax.plot(t,a.median(axis=1),lw=2.55,color=ink)
   for mode,c,ls in [('mean',teal,'--'),('sphere',red,'-.')]:
    ax.plot(t,d[d.model==mode].groupby('sec').pred.mean(),ls=ls,color=c,lw=1.85)
   label(ax,i*2+j,('D1 slow start' if not i else 'D2 fast start')+('   /   clock' if not j else '   /   aligned'))
   ax.set_xticks(t[::6]);ax.set_ylim(2.4,9.35);ax.set_xlim(t[0]-8,t[-1]+8)
   style(ax,'Charge time (s)' if not j else 'Time since own 99% crossing (s)','Charge current (A)' if not j else None)
 fig.legend(handles=key(['File','Measured median','Development mean','Sphere'],[gray,ink,teal,red],['-','-','--','-.']),loc='lower center',ncol=4)
 finish(fig,'12_Measured_tapers',q)
def cells():
 q=get('Cell_scores').query('stop==900');u=get('Cell_overlay').query('threshold==.99 and program=="D3Fast"')
 fig,axs=plt.subplots(2,2,figsize=(9.5,6.7))
 fig.subplots_adjust(left=.087,right=.982,bottom=.165,top=.938,wspace=.245,hspace=.54)
 for i,(k,ylab,title) in enumerate([('V_MAE','Voltage MAE (mV)','Voltage at matched times'),('VQ_MAE','Voltage MAE (mV)','Voltage at matched charge'),('abs900_mAh','Absolute error (mAh)','Delivered charge at 900 s')]):
  ax=axs.flat[i];label(ax,i,title)
  for j,pr in enumerate(['D1Slow','D2Fast','D3Fast']):
   arr=q.query('program==@pr').pivot(index='id',columns='model',values=k)
   for step,mode,c,m in [(-.15,'mean',teal,'o'),(.15,'sphere',red,'s')]:
    x=j+step;ax.scatter(x+np.linspace(-.078,.078,len(arr)),arr[mode],s=19,facecolor='none',edgecolor=c,marker=m,lw=1)
    ax.plot([x-.12,x+.12],[arr[mode].mean()]*2,color=c,lw=2.5)
  ax.set_xticks(range(3),['D1 slow','D2 fast','D3 fast'])
  ax.set_ylabel(ylab);ax.set_xlim(-.5,2.5);ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(2));ax.tick_params(axis='x',direction='out',top=False)
 ax=axs.flat[3];a=u.query("model=='mean'").pivot(index='sec',columns='id',values='obs')
 t=a.index.values+870
 ax.plot(t,a.values,lw=.85,color=gray,alpha=.55);ax.plot(t,a.median(axis=1),color=ink,lw=2.4)
 for mode,c,ls in [('mean',teal,'--'),('sphere',red,'-.')]:ax.plot(t,u[u.model==mode].groupby('sec').pred.mean(),ls=ls,color=c,lw=1.9)
 label(ax,3,'D3 fast start   /   clock');style(ax,'Charge time (s)','Charge current (A)');ax.set_xticks(t[::6])
 fig.legend(handles=key(['File in panel d','Measured median','Development mean','Sphere'],[gray,ink,teal,red],['-','-','--','-.']),ncol=4,loc='lower center')
 finish(fig,'13_Conditional_scores',{'_metrics':q,'_taper':u})
def reference():
 q=get('Reference').query('form!="i"')
 fig,axs=plt.subplots(2,2,figsize=(9.6,6.8));fig.subplots_adjust(left=.091,right=.989,top=.936,bottom=.135,hspace=.42,wspace=.265)
 for i,(k,title,yl) in enumerate([('CC_end_s','Start of voltage hold','CC duration (s)'),('t80','Time to 80% SOC','Time (s)'),('t_neg','Negative surface potential','Duration below 0 V (s)'),('max_temp','Peak temperature','Volume average (°C)')]):
  ax=axs.flat[i];a=q.pivot(index='network',columns='form',values=k);x=np.arange(len(a))
  ax.plot(np.stack([x-.115,x+.115]),a[['b','o']].values.T,lw=1.5,color=gray)
  for delta,mode,c,m in [(-.115,'b',ink,'o'),(.115,'o',red,'D')]:
   ax.plot(x+delta,a[mode],m,ms=6.2,mfc='white' if mode=='b' else c,mec=c,mew=1.6)
  ax.set_xticks(x,a.index,fontsize=8.5);ax.set_ylabel(yl);label(ax,i,title)
  ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(2));ax.tick_params(axis='x',top=False,direction='out');ax.margins(x=.06,y=.12)
 showlegend(fig,['Blocked','Open'],[ink,red],['o','D'])
 finish(fig,'14_Reference_warning',q)
def regional():
 q=collect('Fields').query('hist=="M" and t==900 and effect=="O-B" and model!="zero"')
 fig,axs=plt.subplots(2,2,sharey='row',figsize=(9.5,6.4));fig.subplots_adjust(left=.086,right=.986,top=.933,hspace=.4,wspace=.13,bottom=.14)
 for i,(k,yl) in enumerate([('relative','Relative vector error (%)'),('angle_mean','Mean direction error (°)')]):
  for j,(g,desc) in enumerate(groups):
   ax=axs[i,j];d=q[q.cohort==g];ax.set_ylim((0,7) if i else (6,20))
   if not i:ax.axhline(10,lw=1.2,ls=':',c=gray)
   for jj,r in enumerate(['near','far']):
    for dx,m,c,h in [(-.145,'coarse',teal,'o'),(.145,'reduced',purple,'s')]:
     y=d.query('region==@r and model==@m')[k].values*(1 if i else 100)
     x=jj+dx;ax.scatter(x+np.linspace(-.08,.08,len(y)),y,marker=h,edgecolor=c,facecolor='none',lw=1.15,s=23)
     ax.plot([x-.105,x+.105],[np.median(y)]*2,color=c,lw=2.2)
   ax.set_xticks([0,1],['Near slot','Farther solid']);ax.set_xlim(-.5,1.5);ax.tick_params(axis='x',top=False,direction='out')
   label(ax,i*2+j,desc+'   /   '+('angle' if i else 'vector'))
   if not j:ax.set_ylabel(yl)
 showlegend(fig,['Direct 32³','Reduced, 16 vectors'],[teal,purple],['o','s'])
 finish(fig,'15_Local_direction',q)
if __name__=='__main__':tapers();cells();reference();regional()
