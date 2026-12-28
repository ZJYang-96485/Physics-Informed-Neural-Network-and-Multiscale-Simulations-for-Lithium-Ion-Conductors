from charts import *
def replication():
 f,(a,b)=canvas(1,2,11.4,4.6,'A shared voxel geometry changes the flux verdict','Prospective simulations   /   six networks, two textures each   /   900 s   /   both spatial regions must clear 10%',bottom=.2,top=.735,space=.23)
 q=df('nested').query('selected==True')
 series=[('legacy','direct64','Primary',blue),('fix','matched64','Same fixed geometry',teal)]
 for i,(ref,method,txt,col)in enumerate(series):
  m=q[(q.reference==ref)&(q.method==method)].groupby('p').conservative.max().sort_index()*100
  if not i:prev=m
  else:a.vlines(np.arange(12),m,prev,color=light,lw=1.5)
  a.scatter(np.arange(12),m,s=35,marker=['o','D'][i],color=col,edgecolor='white',label=txt,zorder=3)
 a.axhline(10,lw=1,color=ink,ls='--');a.set(ylim=(4.7,21.4),xticks=np.arange(.5,12,2),xticklabels=['D'+str(n)for n in range(113,119)],xlabel='Network (F left, R right)',ylabel='Worse regional bound (%)')
 a.legend(loc='upper center',ncol=2,handletextpad=.12);panel(a,'a   Paired predictions')
 for j in range(2,12,2):a.axvline(j-.5,color='#DFE6EC',lw=.7,zorder=0)
 vals=q.pivot_table(index='reference',columns='method',values='conservative',aggfunc='median').loc[['legacy','fix'],['direct64','matched64']].values*100
 b.imshow(vals,cmap='cividis_r',vmin=4,vmax=26,aspect='auto',interpolation='none')
 for i in [0,1]:
  for j in [0,1]:
   u=vals[i,j];b.text(j,i,format(u,'.2f')+'%',va='center',ha='center',weight='bold',color='white'if u>14 else'#0D2234',size=17)
 b.set(xticks=[0,1],yticks=[0,1],xticklabels=['Original','Fixed'],yticklabels=['Original','Fixed'],xlabel='64³ predictor geometry',ylabel='Reference geometry');b.tick_params(length=0,pad=5)
 panel(b,'b   Median across 24 regional bounds')
 save(f,'08_replication','**Agreement is conditional on geometry.** a, Maximum of the two conservative error bounds for each prospective texture. Blue uses the historical raster at each resolution. Teal fixes the 32³ geometry for forecast and reference. The acceptance threshold is unchanged. b, Median over all 24 full and near-slot decisions per combination, with strict admission and each reference’s selected mesh. The fixed-geometry result applies to the discrete particle. Crossed comparisons miss the target. Source is results/nested.csv.')
def reversal():
 f,(a,b)=canvas(1,2,10.7,4.3,'The D48 ordering depends on the particle outline','Exposed simulations   /   one network, two textures   /   exterior concentration lag at 900 s   /   mesh and time allowances',bottom=.21,top=.71,space=.32)
 f.subplots_adjust(left=.153)
 d=df('D48_hybrid');d=d[(d.contrast=='cross')&(d.t==900)]
 labels=['Original','Fixed grains','Fixed outline','Both fixed']
 for ax,h in [(a,'M'),(b,'Rb')]:
  ax.axvline(0,ls='--',lw=1,color=grey)
  for i,(n,col)in enumerate([(128,blue),(160,warm)]):
   q=d[(d.h==h)&(d.n==n)].set_index('tag').loc[['legacy','grain32','mask32','fix']]
   ax.errorbar(q.value,np.arange(4)[::-1]+.10-i*.20,xerr=q.hi-q.value,color=col,marker='o'if i==0 else's',markerfacecolor='white',mew=1.35,ls='none',capsize=3,lw=1.45,label=f'{n-32} / {n}')
  ax.set(xlim=(-56,59),ylim=(-.47,3.6),yticks=range(4),yticklabels=labels[::-1],xlabel='F blocked − R open ('+conc+')')
  ax.tick_params(axis='y',length=0);ax.xaxis.set_minor_locator(AutoMinorLocator(2))
 panel(a,'a   Modified history M');panel(b,'b   Reference history Rb')
 f.legend(*a.get_legend_handles_labels(),loc='lower center',ncol=2,bbox_to_anchor=(.55,-.004))
 save(f,'09_outline','**Changing surface discretization can change the sign.** F with a blocked wall and R with an open wall differ in two factors. The metric is mean solid concentration minus mean exterior trace concentration. Whiskers span the sum of the absolute mesh and time changes for both arms. When a whisker crosses zero the ordering is unresolved. Repeating only the solid and slot mask produces a much larger change than repeating only the grain assignment. Both fixed-grid comparisons are shown. Only 96/128 was selected at 900 s. This diagnostic is post hoc and specific to D48. Source is results/D48_hybrid.csv.')
def timing():
 d=df('costs').set_index('stage')
 f,(a,b)=canvas(1,2,11.6,4.5,'Fine reference solves dominate the cost of verification','Windows GPU   /   980 simulated trajectories including controls and replays   /   independent grain diagnostics excluded',bottom=.2,top=.72,space=.36)
 f.subplots_adjust(left=.167,right=.97)
 cat=['Development','Imaging replay','New forecasts','New references','D48 controls']
 parts=[['coupled','fix','matched'],['retro','quarter'],['low','paired64'],['fine','pairedref'],['grain32','mask32']]
 wall=np.array([d.loc[x].wall.sum()for x in parts])/3600;cuda=np.array([d.loc[x].cuda.sum()for x in parts])/3600
 y=np.arange(len(parts))[::-1]
 a.barh(y,wall,color=light,height=.59,label='Arm wall');a.barh(y,cuda,color=blue,height=.59,label='CUDA events')
 for i,x in zip(y,wall):a.text(x+.06,i,f'{x:.2f}',va='center',size=9)
 a.set(yticks=y,yticklabels=cat,xlim=(0,5.25),xlabel='Summed time (h)');a.tick_params(axis='y',length=0)
 a.legend(loc='upper right',labelspacing=.3);panel(a,'a   Event time within arm time')
 z=df('trials');x=z[z.stage.isin(['low','fine'])]
 for h,col,mark,r in [(5,blue,'o',-.7),(2.5,warm,'D',.7)]:
  q=x[x.dt==h].groupby('n').elapsed;v=q.median()
  b.errorbar(v.index+r,v,yerr=[v-q.min(),q.max()-v],color=col,marker=mark,mfc='white',mew=1.4,lw=1.45,capsize=3,label=f'{h:g} s')
 b.set(xlim=(22,168),ylim=(0,75),xticks=[32,64,96,128,160],xlabel='Cells per axis',ylabel='Time per trajectory (s)');b.legend(loc='upper left',title='Nominal step');panel(b,'b   Original geometry, 48 arms')
 save(f,'10_cost','**Compute cost of the two challenges.** a, Wall times inside individual arms include solver setup and registration. CUDA events measure the timed step regions and are contained within those times. Overhead outside the arms, integrity checks and packaging are excluded. b, Median and range across 48 trajectories at each grid and time combination for the original prospective geometry. Both histories and both textures repeat within network. No matched-accuracy speedup is claimed. Sources are results/costs.csv and trials.csv.')
if __name__=='__main__':replication();reversal();timing()
