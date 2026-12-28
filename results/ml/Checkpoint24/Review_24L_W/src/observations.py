from charts import *
from matplotlib.colors import TwoSlopeNorm
from matplotlib.ticker import PercentFormatter
def reference():
 f,(a,b,c)=canvas(1,3,11.8,4.5,'Spatial averaging hides error in the local flux field','Prospective simulations   /   six networks, two textures each   /   900 s for a and b   /   96 admission checks per mesh pair and clock for c',bottom=.2,top=.73,space=.36)
 q=df('benchmark');q=q[(q.method=='direct64')&(q.selected)]
 u=df('fresh_native');u=u[(u.method=='direct64')&(u.region=='all')&(u['var']=='H')].sort_values('p')
 z=q[q.region=='all'].sort_values('p')
 # Native and registered on the same 96/128 interaction support.
 y=df('benchmark').query("method=='direct64' & upper==128 & region=='all'").sort_values('p')
 assert list(y.p)==list(u.p)
 for k,r in zip(y.relative,u.relative):a.plot([0,1],[100*k,100*r],color=light,lw=1)
 for idx,h,col in [(0,y.relative,blue),(1,u.relative,warm)]:
  a.scatter(np.full(len(h),idx),100*h,facecolors='white',edgecolors=col,s=34,zorder=3,lw=1.1)
  a.plot([idx-.14,idx+.14],np.repeat(100*np.median(h),2),color=col,lw=2)
 a.set(xticks=[0,1],xticklabels=['32³ bins','128³ cells'],xlim=(-.3,1.3),ylim=(0,20),xlabel='Support of comparison',ylabel='Raw vector error (%)');panel(a,'a   Same physical overlap')
 for region,col,mark in [('all',blue,'o'),('near',warm,'D')]:
  z=q[q.region==region]
  b.scatter(z.a/z.R*100,z.e/z.R*100,marker=mark,s=38,ec=col,fc='white',lw=1.2,label='Full'if region=='all'else 'Near slot',zorder=2)
 xx=np.linspace(0,10/1.1);b.fill_between(xx,0,10-1.1*xx,color='#DFF2EB');b.plot(xx,10-1.1*xx,lw=1.2,color=teal)
 b.text(.95,2.3,'Pass',color=teal,weight='bold');b.legend(loc='upper right',handletextpad=.18)
 panel(b,'b   Error allowance');b.set(ylim=(0,11.5),xlim=(0,12),xlabel='Allowance, $a/R$ (%)',ylabel='Forecast error, $e/R$ (%)')
 z=df('fresh_checks');t=np.arange(5)
 for i,(n,col) in enumerate([(128,blue),(160,teal)]):
  p=z[z.upper==n].groupby('event').passed.mean().values
  c.plot(t,p*100,marker=['o','s'][i],color=col,ls=['-','--'][i],markerfacecolor='white',ms=[7,4][i],lw=1.3,label=f'{n-32} / {n}')
 c.set(xticks=t,xticklabels=['100','144','800','850','900'],ylim=(74,104),xlabel='Event time (s)',ylabel='Checks passed (%)')
 c.legend(loc='lower right',title='Cells per axis',title_fontsize=9)
 panel(c,'c   Reference admission')
 for x in (a,b,c):x.yaxis.set_minor_locator(AutoMinorLocator(2))
 save(f,'05_resolution','**A regional decision and native error answer different questions.** a, Unadjusted relative H error of direct 64³ at fixed 96/128 support. Paired points use the same solid volume, with lines for each texture and bars for the median. b, On the selected mesh, every admissible point must lie strictly below the sloped line in green. One case clears the whole-particle test. No case clears both tests. c, Individual mesh and time checks by clock. The early 28 failures are in the y component. All 900 s reference checks pass. Counts include repeated responses within six simulated networks. Sources are results/benchmark.csv, fresh_native.csv and fresh_checks.csv.')
def hotspots():
 f,(a,b,c)=canvas(1,3,11.7,4.35,'Flux hotspots are harder to predict along grain boundaries','Prospective simulations   /   absolute flux under M with open walls at 900 s   /   means over 12 texture cases from six networks',bottom=.225,top=.72,space=.35)
 d=df('fresh_hotspot');x=np.arange(3)
 for method,style,col,name in [('direct32','s-',grey,'Direct 32'),('direct64','o-',blue,'Direct 64'),('gradient','^-',teal,'Centered'),('grain','D-',warm,'Same grain')]:
  for ax,zone,var in [(a,'all','overlap'),(b,'gb','overlap'),(c,'gb','amplitude_at_true')]:
   v=d[(d.subset==zone)&(d.method==method)].groupby('f')[var].mean()
   ax.plot(x,v*100,style,color=col,mfc='white',lw=1.55,ms=6,mew=1.3,label=name)
 for ax,title in zip((a,b,c),['a   All common voxels','b   Grain-adjacent voxels','c   At true contact hotspots']):
  panel(ax,title);ax.set(xticks=x,xticklabels=['5','10','20'],xlabel='Top fraction by magnitude (%)',ylim=(30,101),ylabel='Hotspot overlap (%)'if ax!=c else'Amplitude recovered (%)')
  ax.yaxis.set_minor_locator(AutoMinorLocator(2))
 f.legend(*a.get_legend_handles_labels(),loc='lower center',ncol=4,bbox_to_anchor=(.5,-.007))
 save(f,'06_hotspots','**Magnitude and position of intense transport.** a and b, Equal-voxel overlap between predicted and true top fractions of absolute flux magnitude on common 128³ support and on its grain-adjacent subset. c, Mean amplitude recovered on the true grain-adjacent hot set. A tie at the threshold receives fractional membership. These curves are descriptive. Parent-level paired intervals appear in results/paired_bootstrap.csv. The separate conditional solver sees fewer interfaces. Source is results/fresh_hotspot.csv.')
def contrast():
 f,(a,b,c)=canvas(1,3,12.1,4.6,'Image alignment can reverse a simulated concentration contrast','Prospective simulations   /   12 textures on six networks   /   100 nm FWHM   /   the Rb image remains fixed',bottom=.225,top=.732,space=.39)
 d=df('fresh_offsets');z=d[(d.t==900)&(d.regime=='independent')].pivot(index='p',columns='limit',values='margin')
 for key,x in z.iterrows():
  bright=key=='D116R';a.plot(np.arange(4),x.values,color=warm if bright else blue,lw=2 if bright else 1.05,alpha=1 if bright else .6,marker='o',ms=3.5)
 a.axhline(0,ls='--',color=ink,lw=1)
 a.text(2.67,-20,'D116R',ha='right',va='center',weight='bold',size=9,color=warm)
 a.set(xlim=(-.13,3.2),ylim=(-37,175),xticks=range(4),xticklabels=['0','5','10','25'],xlabel='Largest offset tested (nm)',ylabel='Minimum margin ('+conc+')')
 panel(a,'a   Independent shifts at 900 s')
 z=df('fresh_spatial');z=z[(z.parent=='D116')&(z.texture=='R')&(z.clock_s==900)]
 x=z.pivot(index='offset_B_nm',columns='offset_O_nm',values='signed_margin')
 im=b.imshow(x,origin='lower',cmap='RdBu',norm=TwoSlopeNorm(vmin=-45,vcenter=0,vmax=210))
 b.set(xticks=range(7),xticklabels=x.columns,yticks=range(7),yticklabels=x.index,xlabel='Open offset (nm)',ylabel='Blocked offset (nm)')
 b.tick_params(labelsize=8,length=0,pad=3)
 b.plot([0,6],[0,6],color=ink,ls=':',lw=1)
 b.plot(0,6,marker='s',ms=10,mfc='none',mec=ink,mew=1.5)
 panel(b,'b   D116R at 900 s')
 bx=b.get_position();bar=f.colorbar(im,cax=f.add_axes([bx.x0,.122,bx.width,.018]),orientation='horizontal',extend='both')
 bar.set_ticks([-40,-20,0,50,100,150,200]);bar.set_label('Signed margin ('+conc+')',size=9,labelpad=1);bar.ax.tick_params(labelsize=8)
 for tag,col,mark,label in [('fraction_J',warm,'s','3D flux'),('fraction_c',blue,'o','3D concentration'),('fraction_of_800',teal,'^','Projected concentration')]:
  q=df('fresh_signals')if tag=='fraction_of_800'else df('native_transient').query("stage=='fine' & region=='all' & field=='H'")
  v=q.groupby('t')[tag];lo,med,hi=v.min(),v.median(),v.max()
  c.fill_between(med.index,lo*100,hi*100,alpha=.10,color=col)
  c.plot(med.index,med*100,marker=mark,color=col,mfc='white',mew=1.4,ms=7,lw=1.6,label=label)
 c.set(xlim=(791,909),ylim=(0,110),xticks=[800,850,900],xlabel='Time (s)',ylabel='RMS remaining from 800 s (%)')
 c.legend(loc='lower left',handlelength=1.4,labelspacing=.25,borderpad=.1)
 panel(c,'c   Persistence after the join')
 save(f,'07_alignment','**Contrast remaining after numerical allowances.** a, Each trajectory gives the minimum sign-preserving margin within the indicated discrete independent offset set. The end point for D116R falls below zero. b, All 49 offset pairs for D116R at 900 s. The outlined point marks the minimum. The dotted diagonal is common motion. Axis positions are discrete samples. c, RMS interaction remaining relative to each case at 800 s. Lines show medians and shading gives the range of the 12 texture cases. Native 160³ flux and concentration use the full solid. Projected concentration uses the fixed valid path mask. The spread describes cases, without a sampling confidence interpretation. Sources are results/fresh_spatial.csv, fresh_offsets.csv, native_transient.csv and fresh_signals.csv.')
if __name__=='__main__':reference();hotspots();contrast()
