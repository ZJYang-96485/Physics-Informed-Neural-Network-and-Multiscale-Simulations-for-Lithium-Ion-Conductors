from style import *
def plane():
 d=get('Plane');a=d[(d['mode']=='transient')&(d.R==.4)&(d.n==d.steps)].copy()
 common=get('Physical_voxels').query('mode=="transient"')[['angle','method','n','J']];a=a.merge(common,on=['angle','method','n'],validate='one_to_one')
 f,axes=frame(2,2,w=8.35,h=6.7)
 norm=colors.LogNorm(1e-6,.04)
 datas={}
 for j,name in enumerate(['stair','cut']):
  ax=axes[0,j];p=np.load(R/f'Plane_{name}.npz')
  err=np.linalg.norm((p['state']-np.load(R/'Plane_cut.npz')['truth'])[...,1:],axis=-1)
  datas[name]=err
  sl=ax.imshow(err[:,:,8].T,origin='lower',extent=[-.5,.5,-.5,.5],norm=norm,cmap=mag,interpolation='nearest',aspect='equal')
  y=np.array([-.5,.5]);x=(y+.037*3-2/32)/2
  ax.plot(x,y,lw=1.05,ls='--',color='white')
  label(ax,j,['Staircase','Cut plane'][j]);style(ax,r'$x/L$',r'$y/L$')
 c=f.colorbar(sl,ax=axes[0,:],shrink=.85,pad=.01);c.set_label(r'$|\mathbf{J}-\mathbf{J}_{\rm ref}|$ (scaled)')
 for j,(target,title,y) in enumerate([('J','Full vector error','Relative error (%)'),('jump_rms','Physical jump error',r'RMS error in $\Delta u$ (fraction)')]):
  ax=axes[1,j];label(ax,j+2,title)
  for (m,ang),z in a.groupby(['method','angle']):
   color=teal if m=='cut' else red
   ax.plot(z.n,z[target]*(100 if j==0 else 1),color=color,marker=['o','s'][ang],ms=6,mfc='white',mew=1.5,ls=['-','--'][ang],label=('Cut' if m=='cut' else 'Stair')+[' · A',' · B'][ang])
  ax.set_yscale('log');ax.set_xticks([4,8,16]);ax.set_xlim(3,17)
  ax.set_xlabel('Cells per edge, $N$');ax.set_ylabel(y)
  if not j:ax.legend(ncol=2,loc='center',columnspacing=1)
  else:ax.set_ylim(4e-6,2e-2)
 finish(f,'01_Interface',{'':a,'_moves':get('Plane_moves')},datas)
def cv():
 w=get('Current_windows');d=get('Current_traces.csv.gz');d=d[d.model.isin(['particle','rate'])]
 f,axes=frame(2,2,w=9,h=6.6)
 ax=axes[0,0]
 x=d[(d.cell==5)&(d.model=='particle')]
 ax.plot(x.seconds,x.obs_A,color=ink,label='Kim 5',lw=2.2)
 for j,model in enumerate(['rate','particle']):
  v=d[(d.cell==5)&(d.model==model)]
  ax.plot(v.seconds,v.pred_A,color=(teal,red)[j],ls=['--','-.'][j],label=('Empirical','Particle')[j])
  axes[0,1].plot(v.seconds,v.error,color=(teal,red)[j],ls=['--','-.'][j])
 for i,a in enumerate(axes[0]):
  a.axvspan(684,900,color=gold,alpha=.15,zorder=-5)
  a.set_xlim(650,3000);a.set_xticks([700,1200,1800,2400,3000])
  style(a,'Elapsed time (s)',('Current (A)','Prediction − measurement (A)')[i])
 label(ax,0,'Common CV interval');label(axes[0,1],1,'Current residuals')
 ax.legend();axes[0,1].axhline(0,color=gray,lw=.8,zorder=-2)
 ax=axes[1,0];label(ax,2,'Dependence on time window')
 z=w[w.model.isin(['rate','particle'])];ymax=0
 for i,m in enumerate(['rate','particle']):
  for j,k in enumerate(['native','common','shared900']):
   p=z[(z.model==m)&(z.window==k)]
   xx=j+(i-.5)*.32;col=[teal,red][i]
   ax.scatter(xx+np.array([-.06,-.02,.02,.06]),p.MAE_A,ec=col,fc='white',lw=1,s=32,zorder=3)
   ax.plot([xx-.12,xx+.12],[p.MAE_A.mean()]*2,lw=2.4,color=col,zorder=4)
   ymax=max(ymax,p.MAE_A.max())
 ax.set_xticks(range(3),['Pairwise','All models','To 900 s']);ax.set_xlim(-.5,2.5);ax.set_ylim(0,ymax*1.12)
 ax.set_ylabel('Current MAE (A)')
 ax=axes[1,1];label(ax,3,'Switch and deadline errors')
 for i,m in enumerate(['rate','particle']):
  p=z[(z.model==m)&(z.window=='common')]
  ax.scatter(p.abs_s,p.abs_mAh,ec=[teal,red][i],fc='white',marker=['o','s'][i],s=58,lw=1.3)
  ax.scatter(p.abs_s.mean(),p.abs_mAh.mean(),c=[teal,red][i],marker='D',s=55)
 ax.set_xlim(0,100);ax.set_ylim(0,110)
 style(ax,'Absolute switch error (s)','Absolute charge error (mAh)')
 finish(f,'02_MJ1',{'_windows':w,'_traces':d})
def rest():
 d=get('Relaxation')
 f,axes=frame(1,2,w=8.5,h=3.3)
 for j,(y,yl,title) in enumerate([('rms',r'RMS flux ($\rm \mu mol\,m^{-2}\,s^{-1}$)','After current interruption'),('sd','SD of filling fraction','Residual lithium gradients')]):
  ax=axes[j];label(ax,j,title)
  for m,col,t in [('interrupted',cobalt,'After N1'),('equilibrium',red,'Uniform start')]:
   q=d[(d['case']==m)&(d.s>0)]
   ax.plot(q.s,q[y],color=col,label=t)
  ax.set_xlim(0,600);ax.set_ylim(bottom=-q[y].max()-max(d[y])*.045)
  ax.legend();style(ax,'Time after interruption (s)',yl)
 finish(f,'03_Interruption',d)
if __name__=='__main__':plane();cv();rest()
