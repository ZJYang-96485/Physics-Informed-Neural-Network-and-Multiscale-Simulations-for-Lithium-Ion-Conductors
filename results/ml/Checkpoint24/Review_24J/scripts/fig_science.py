from style import *
groups=[('natural','Natural'),('mechanism','Sign challenge')]
unit=r' (mol m$^{-3}$)'
def collect(k):return get('primary/'+k)
def group_axis(ax,d):
 ax.set_xticks(range(len(d)),d.parent)
 ax.set_xlim(-.52,len(d)-.48)
 ax.tick_params(axis='x',top=False,direction='out',pad=5)
 ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(2))
def showlegend(fig,names,cs,marks):
 handles=[Line2D([],[],ls='none',color=c,marker=m,ms=6.5,mfc='white' if m!='D' else c,label=n)for n,c,m in zip(names,cs,marks)]
 fig.legend(handles=handles,loc='lower center',ncol=len(names),bbox_to_anchor=(.5,.0))
def panels(h=6.05):
 fig,axs=plt.subplots(2,2,figsize=(9.5,h),sharey=True)
 fig.subplots_adjust(left=.086,right=.986,bottom=.132,top=.933,wspace=.13,hspace=.40)
 return fig,axs
def levels():
 q=collect('Scores').query('t==900 and target=="ext_lag" and task=="level" and hist!="W"')
 fig,axs=panels()
 for i,hs in enumerate(['Rb','M']):
  for j,(g,title) in enumerate(groups):
   ax=axs[i,j];d=q.query('cohort==@g and hist==@hs').sort_values('parent')
   x=np.arange(6);ax.vlines(x,d.mae,d.baseline_mae,lw=2,color='#AFC0CA')
   for k,c,m in [('baseline_mae',ink,'o'),('mae',teal,'D')]:
    ax.plot(x,d[k],m,mec=c,mew=1.6,ms=6.9,mfc='white' if m=='o' else c)
   label(ax,i*2+j,title+'   /   '+hs);group_axis(ax,d);ax.set_ylim(0,168);ax.set_yticks([0,40,80,120,160])
   if not j:ax.set_ylabel('Gap MAE'+unit)
 showlegend(fig,['Direct 32³','Fixed slope × 32³'],[ink,teal],['o','D'])
 finish(fig,'05_Exterior_gap',q)
def paired():
 q=collect('Mechanism').query('hist!="W"')
 fig,axs=panels(6.65)
 for i,hs in enumerate(['Rb','M']):
  for j,(g,title) in enumerate(groups):
   ax=axs[i,j];d=q.query('cohort==@g and hist==@hs').sort_values('parent')
   ax.axhline(0,color=gray,ls='--',lw=1)
   x=np.arange(6)
   ax.errorbar(x-.20,d.reference,yerr=d.a,fmt='D',mfc=ink,mec=ink,color=ink,capsize=3.5,lw=1.35,ms=5.4)
   for dx,k,c,m in [(0,'coarse',cobalt,'s'),(.2,'candidate',red,'o')]:
    ax.plot(x+dx,d[k],m,mec=c,mew=1.6,ms=6.1,mfc='white')
   label(ax,i*2+j,title+'   /   '+hs);group_axis(ax,d)
   if not j:ax.set_ylabel(r'Interaction $I$'+unit)
   ax.set_ylim(-360,505);ax.set_yticks([-300,-150,0,150,300,450])
 showlegend(fig,['Reference ± allowance','Direct 32³','Two features'],[ink,cobalt,red],['D','s','o'])
 finish(fig,'06_Paired_predictions',q)
def mechanism():
 q=collect('Mechanism').query('cohort=="mechanism"')
 fig,axs=frame(1,2,w=9.55,h=4.18)
 for i,(ax,hs) in enumerate(zip(axs,['Rb','M'])):
  d=q.query('hist==@hs').sort_values('parent');y=np.arange(6)
  ax.axvline(0,color=gray,ls='--',lw=1)
  for j,r in enumerate(d.itertuples()):
   col=teal if r.resolved else gray
   ax.errorbar(r.reference,j,xerr=r.a,fmt='o',mfc=col if r.resolved else 'white',mec=col,mew=1.6,ms=6.5,capsize=3,color=col,lw=1.6)
  ax.set_yticks(y,[])
  for xx,col,title in [(-.268,'parent','ID'),(-.16,'ext','Ext.'),(-.057,'slot','Slot')]:
   ax.text(xx,1.045,title,transform=ax.transAxes,ha='center',va='bottom',weight='bold',size=9.3)
   for pos,a in enumerate(d[col]):
    ax.text(xx,pos,str(a) if col=='parent' else ('+' if a>0 else '−'),transform=ax.get_yaxis_transform(),color=ink if col=='parent' else teal if col=='ext' else red,weight='normal' if col=='parent' else 'bold',ha='center',va='center',size=10.3 if col=='parent' else 13)
  ax.set_ylim(5.6,-.6);ax.set_xlim(-335,110)
  label(ax,i,'Reference sign   /   '+hs);ax.set_xlabel('Reference interaction'+unit)
  ax.tick_params(axis='y',pad=7,length=0);ax.xaxis.set_minor_locator(ticker.AutoMinorLocator(2))
 finish(fig,'07_Opposing_signs',q)
def field():
 q=collect('Fields').query('hist=="M" and t==900 and region=="all" and model!="zero"')
 fig,axs=plt.subplots(1,2,figsize=(9.45,3.85),sharey=True)
 fig.subplots_adjust(left=.08,right=.99,bottom=.23,top=.90,wspace=.08)
 for j,(g,title) in enumerate(groups):
  ax=axs[j];d=q.query('cohort==@g')
  ax.axhline(10,lw=1.3,color=red,ls='--')
  for i,eff in enumerate(['B','O','O-B']):
   for dx,k,c,m in [(-.235,'relative',teal,'o'),(0,'conservative_upper',ink,'s'),(.235,'native_relative',cobalt,'^')]:
    vals=d.query('effect==@eff and model=="coarse"')[k].values*100
    x=i+dx
    ax.scatter(x+np.linspace(-.068,.068,len(vals)),vals,facecolor='white',edgecolor=c,s=21,marker=m,linewidth=1.05)
    ax.plot([x-.085,x+.085],[np.median(vals)]*2,lw=2.2,color=c)
  label(ax,j,title);ax.set_yticks([0,5,10,15,20,25,30]);ax.set_ylim(5,32)
  ax.set_xticks([0,1,2],['Blocked','Open','Open − blocked']);ax.tick_params(axis='x',top=False,direction='out')
  ax.yaxis.set_minor_locator(ticker.AutoMinorLocator(2))
  if not j:ax.set_ylabel('Relative vector error (%)')
 showlegend(fig,['Cell averages','Conservative upper','Native variation'],[teal,ink,cobalt],['o','s','^'])
 finish(fig,'08_Vector_accuracy',q)
def memory():
 q=collect('Native').query('region=="all" and effect!="O-B"')
 fig,axs=plt.subplots(1,3,figsize=(9.45,3.95),sharey=True)
 fig.subplots_adjust(left=.083,right=.99,top=.883,bottom=.285,wspace=.15)
 for j,(g,h,name) in enumerate([('natural','M','Natural, M'),('mechanism','M','Sign challenge, M'),('natural','W','Natural, W')]):
  ax=axs[j];d=q.query('cohort==@g and hist==@h')
  for eff,c,m in [('B',ink,'o'),('O',teal,'s')]:
   a=d[d.effect==eff].pivot(index=['parent','texture'],columns='t',values='rms')
   ax.plot(a.columns,a.values.T,alpha=.29,lw=.87,color=c)
   ax.plot(a.columns,a.median(),color=c,marker=m,ms=6,mfc='white',mew=1.65)
  ax.set_xticks([800,850,900]);ax.set_xlim(791,909);ax.set_xlabel('Time (s)');label(ax,j,name)
  if not j:ax.set_ylabel(r'RMS history effect ($\rm \mu mol\,m^{-2}\,s^{-1}$)')
  ax.set_ylim(bottom=0)
 showlegend(fig,['Blocked','Open'],[ink,teal],['o','s'])
 finish(fig,'09_Decay',q)
def projection():
 q=get('natural/Projections').query('texture=="R"')
 fig,axs=frame(1,2,w=9.5,h=4.)
 for i,w in enumerate('BO'):
  ax=axs[i];d=q[q.wall==w]
  ax.axhline(0,c=gray,lw=1,ls='--')
  for k,(name,y) in enumerate(d.groupby('parent')):
   x=y.shift_z_nm;v=y.contrast;a=y.a
   ax.fill_between(x,v-a,v+a,color=cols[k],alpha=.13)
   ax.plot(x,v,label=name,marker='os^vDP'[k],ms=4.4,ls='-' if k<3 else '--',color=cols[k],mfc='white',lw=1.6)
  ax.set_xticks([-25,-10,0,10,25]);style(ax,'Relative displacement along $z$ (nm)','Near − far contrast'+unit if not i else None)
  label(ax,i,['Blocked, R','Open, R'][i])
  if not i:ax.legend(ncol=3,loc='lower right',fontsize=9);ax.set_ylim(-230,9)
 finish(fig,'10_Registration',q)
def projections():
 data={}
 fig,axs=plt.subplots(2,3,figsize=(9.6,6.3));fig.subplots_adjust(left=.074,bottom=.195,right=.98,top=.93,wspace=.13,hspace=.25)
 for j,p in enumerate(['D46R','D48R','D49R']):
  with np.load(R/f'natural/{p}_project.npz')as z:
   data.update({p+'_'+k:z[k]for k in z.files})
   for i,w in enumerate('BO'):
    ax=axs[i,j];im=ax.imshow(z[w].T,extent=(-2,2,-2,2),origin='lower',vmin=-220,vmax=220,cmap=div,interpolation='nearest')
    ax.contour(z['near'].T,[.5],origin='lower',extent=(-2,2,-2,2),colors=[ink],linewidths=.9)
    ax.contour(z['far'].T,[.5],origin='lower',extent=(-2,2,-2,2),colors=[ink],linestyles='--',linewidths=.7)
    ax.set_xticks(range(-2,3));ax.set_yticks(range(-2,3));ax.tick_params(top=False,right=False,direction='out')
    label(ax,j+3*i,p+'   /   '+('Open' if i else 'Blocked'))
    if not j:ax.set_ylabel('$z$ (µm)')
    else:ax.tick_params(labelleft=False)
    if i:ax.set_xlabel('$y$ (µm)',labelpad=1)
 cb=fig.colorbar(im,cax=fig.add_axes([.26,.066,.48,.025]),orientation='horizontal',extend='both')
 cb.set_label('Projected concentration change, M − Rb'+unit)
 finish(fig,'11_Projection_maps',get('natural/Precision'),data)
if __name__=='__main__':
 levels();paired();mechanism();field();memory();projection();projections()
