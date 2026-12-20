from style import *
ci=r' (mol m$^{-3}$)'
ji=r' ($\rm \mu mol\,m^{-2}\,s^{-1}$)'
df=get('Interactions').query("cohort=='core' and complete")
d=df.query("event=='deadline'")
assert len(d)==144
pos=np.arange(6)
parents=['D'+str(x) for x in range(27,33)]
def axes(ax,yl,zero=True):
 style(ax,'Synthetic network',yl);ax.set_xticks(pos,parents);ax.xaxis.set_minor_locator(ticker.NullLocator());ax.set_xlim(-.53,5.53)
 if zero:ax.axhline(0,c=gray,lw=1,zorder=0)
def getrows(hist,target='ext_lag',frame=d):return frame[(frame['hist']==hist)&(frame.target==target)].sort_values('b')
def point(ax,x,y,e,c,s):
 ax.errorbar(x,y,e,fmt=s,color=c,ms=6.6,mec=c,mfc='white',mew=1.5,capsize=3,elinewidth=1.35,label=None)
def legend(ax,labels,cols,marks,loc='best',ncol=1):
 ax.legend(handles=[Line2D([],[],marker=m,ms=6,mec=c,mew=1.4,color=c,ls='none',mfc='white',label=l) for l,c,m in zip(labels,cols,marks)],loc=loc,ncol=ncol,handlelength=1,handletextpad=.42,columnspacing=1.3)
def main():
 fig,a=frame(2,2,w=9.35,h=6.55)
 for k,h in enumerate(['Rb','N2']):
  x=getrows(h);ax=a[0,k];label(ax,k,['Reference history  ·  Rb','Front-loaded history  ·  N2'][k])
  ax.vlines(pos,x.blocked,x.opened,color='#A3B3BD',lw=2)
  for y,e,c,m in [('blocked','B_allow',ink,'o'),('opened','O_allow',teal,'s')]:point(ax,pos,x[y],x[e],c,m)
  axes(ax,'Texture effect, F − R'+ci)
  ax.set_ylim(-1310,105);ax.set_yticks([-1200,-900,-600,-300,0])
  if k==0:legend(ax,['Blocked','Open'],[ink,teal],'os','lower right',2)
  ax=a[1,k];label(ax,k+2,'Exterior lag' if not k else 'Bulk concentration SD')
  for i,hs in enumerate(['Rb','N2']):
   y=getrows(hs,'SD' if k else 'ext_lag');point(ax,pos+.1*(2*i-1),y.I,y.allow,[cobalt,red][i],'oD'[i])
  axes(ax,'Interaction'+ci);ax.set_ylim(-78,401)
  if not k:legend(ax,['Rb','N2'],[cobalt,red],'oD','upper right',2)
 finish(fig,'01_Texture_and_wall',d[d.target.isin(['ext_lag','SD'])])
def definitions():
 fig,a=frame(1,2,w=9.4,h=3.75)
 for k,h in enumerate(['Rb','N2']):
  ax=a[k];label(ax,k,['Reference history  ·  Rb','Front-loaded history  ·  N2'][k])
  for j,(target,c,m) in enumerate([('ext_lag',teal,'o'),('project_lag',cobalt,'s'),('lag',red,'^')]):
   x=getrows(h,target);point(ax,pos+(j-1)*.19,x.I,x.allow,c,m)
  axes(ax,'Lag interaction'+ci);ax.set_ylim(-15,670)
  if not k:legend(ax,['Exterior','Projected','Active'],[teal,cobalt,red],'os^','upper right',3)
 finish(fig,'02_Surface_definition',d[d.target.isin(['lag','project_lag','ext_lag'])])
def error():
 x=get('MAE').query("cohort=='core' and event=='deadline' and target=='raw_rms' and method!='zero'")
 fig,a=frame(1,2,w=9.35,h=4.1);ax=a[0]
 label(ax,0,'Forecast of the lag interaction')
 ax.plot([0,350],[0,350],color=ink,lw=1.15,ls='--')
 for i,h in enumerate(['Rb','N2']):
  y=getrows(h);c=[cobalt,red][i]
  ax.errorbar(y.I,y.forecast,xerr=y.allow,fmt='oD'[i],ms=6.5,mfc='white',mec=c,mew=1.4,color=c,capsize=2,elinewidth=1)
 style(ax,'Fine reference'+ci,'Coarse prediction'+ci)
 ax.set(xlim=(0,350),ylim=(0,350));ax.set_aspect('equal');legend(ax,['Rb','N2'],[cobalt,red],'oD','upper left')
 ax=a[1];label(ax,1,'RMS flux error at 900 s')
 for j,(method,c) in enumerate([('physics32',ink),('scaled',red),('paired',teal)]):
  for i,h in enumerate(['Rb','N2']):
   v=x[(x.method==method)&(x['hist']==h)].set_index('kind').loc[['levels','wall','texture','I']]
   a0=np.arange(4)+.18*(j-1)
   ax.bar(a0,v.MAE,width=.165,color=c,alpha=1 if not i else .0,label=['Coarse','Scaled','Paired'][j] if not i else '')
   if i:ax.scatter(a0,v.MAE,c='white',marker='D',s=22,edgecolors=c,zorder=3,linewidths=1.4)
 style(ax,None,'Mean absolute error'+ji)
 ax.set_xticks(np.arange(4),['Level','Wall','Texture','Interaction']);ax.xaxis.set_minor_locator(ticker.NullLocator());ax.set_ylim(0,x.MAE.max()*1.29)
 ax.legend(loc='upper right');ax.text(.97,.58,'Bars   Rb\nDiamonds   N2',ha='right',transform=ax.transAxes,color=gray,fontsize=9.3)
 finish(fig,'03_Prediction',{'_lag':d[d.target=='ext_lag'],'_rms':x})
def band():
 b=get('Band').query('cohort=="core"')
 w=get('Waveforms').query('hist!="N1" and b==27')
 q=get('Matched_fields').query('cohort=="core" and effect in ["wall_R","wall_F"]')
 fig,axs=frame(2,2,w=9.35,h=6.3)
 for j,(name,ylabel,title) in enumerate([('rate',r'Loss rate ($10^{-4}$ s$^{-1}$)','Local extraction'),('near_rms','RMS difference'+ji,'Within 0.25 µm of the slot'),('far_rms','RMS difference'+ji,'Outside the band'),('share','Squared difference in band (%)','Localization of the wall effect')]):
  ax=axs.ravel()[j];label(ax,j,title);style(ax,'Time (s)',ylabel)
  for i,h in enumerate(['Rb','N2']):
   if j==0:v=w[w['hist']==h];y=v['rate'].values*1e4
   else:
    p=q[q['hist']==h].groupby(['b','t'])[name].mean().unstack()*(100 if j==3 else 1)
    y=p.mean().values
    for _,z in p.iterrows():ax.plot([0,1,2],z,c=[cobalt,red][i],alpha=.20,lw=.82)
   ax.plot([0,1,2],y,marker='oD'[i],ms=6.7,mec=[cobalt,red][i],mfc='white',mew=1.5,c=[cobalt,red][i],label=h)
  ax.set_xticks([0,1,2],['100','144','900']);ax.xaxis.set_minor_locator(ticker.NullLocator());ax.set_xlim(-.12,2.12)
  if j==0:ax.legend(loc='lower left',ncol=2)
 finish(fig,'07_Slot_band',{'_paired':q,'_rates':w})
def section():
 data=get('Reference').query('b==27 and hist=="Rb" and t==900')
 cached=not (F/'fields').exists()
 if cached:
  keep=dict(np.load(tab/'12_Section.npz'))
  info=pd.read_csv(tab/'12_Section.csv.gz')
 a=[];fig,ax=frame(2,3,w=9.65,h=6.05);ex=[-2,2,-2,2]
 export={}
 for i,tex in enumerate('RF'):
  g=data[data.texture==tex]
  first=g.iloc[0];n=first.n
  if cached:section=keep[tex+'_labels'];ori=keep[tex+'_axis']
  else:
   z=np.load(F/'input/inputs'/(first.geometry+'.npz'));lab=z['labels'];mask=lab>=0;sl=n//2-1;section=lab[sl].T
   ori=np.where(section>=0,z['axis'][section],np.nan)
  export[tex+'_labels']=section
  export[tex+'_axis']=ori
  cm=colors.ListedColormap([cobalt,teal,'#E9AE57'])
  ax[i,0].imshow(ori,origin='lower',extent=ex,cmap=cm,vmin=-.5,vmax=2.5,interpolation='nearest')
  for k in range(9):
   m=(section==k)
   if m.any() and (~m).any():
    coords=(np.arange(n)+.5)*4/n-2;ax[i,0].contour(coords,coords,m.astype(float),levels=[.5],colors=ink,linewidths=.53)
  for j,u in enumerate('bo',1):
   row=g[g.form==u].iloc[0];file=F/'fields'/(row.tag+'_deadline.npy')
   if cached:v=keep[tex+'_'+u]
   else:
    ar=np.load(file);assert hashlib.sha256(ar.tobytes()).hexdigest()==row.digest
    s=np.full(lab.shape,np.nan);s[mask]=ar[:,0]*63.104
    v=s[sl].T
   export[tex+'_'+u]=v
   img=ax[i,j].imshow(v,origin='lower',extent=ex,cmap=mag,vmin=24,vmax=40,interpolation='nearest')
   a.append(dict(tag=row.tag,slice_x_um=-2/n,fraction_outside=np.mean((v[np.isfinite(v)]<24)|(v[np.isfinite(v)]>40)),minimum=np.nanmin(v),maximum=np.nanmax(v)))
  for j,title in enumerate(['Slow axis','Blocked','Open']):
   p=ax[i,j];label(p,3*i+j,title+'  ·  '+tex)
   p.set_xticks([-2,0,2]);p.set_yticks([-2,0,2])
   if i==1:p.set_xlabel(r'$y$ (µm)')
   if not j:p.set_ylabel(r'$z$ (µm)')
 ax[1,0].legend(handles=[Patch(color=c,label=k) for k,c in zip('xyz',[cobalt,teal,'#E9AE57'])],loc='lower center',bbox_to_anchor=(.5,-.45),ncol=3)
 fig.colorbar(img,ax=ax[:,1:],orientation='horizontal',aspect=35,shrink=.86,pad=.036,extend='both',label=r'Lithium concentration (kmol m$^{-3}$)')
 finish(fig,'12_Section',pd.DataFrame(a),export)
if __name__=='__main__':main();definitions();error();band();section()
