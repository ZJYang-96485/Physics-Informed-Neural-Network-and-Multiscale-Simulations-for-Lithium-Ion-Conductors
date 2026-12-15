from figures import *
from matplotlib.ticker import MaxNLocator
def label(k):return ('Nominal' if k==-1 else f'F{k-230810+1}' if k>230000 else f'R{k-30000+1:02}')
def pairs():
 p=readtab('paired_design')
 fig,axs=plt.subplots(1,2,figsize=(8.25,5.8))
 fig.subplots_adjust(left=.11,bottom=.21,right=.975,top=.922,wspace=.31)
 ids=[-1]+list(range(230810,230814))+list(range(30000,30012))
 leg=[]
 for b,m,c,desc in [(.02,'^',lilac,'0.02'),(.06,'o',navy,'0.06'),(.18,'s',orange,'0.18')]:
  leg.append(Line2D([0],[0],marker=m,color=c,ms=5,ls='none',label=r'$\beta=$'+desc))
 leg+= [Line2D([0],[0],marker='o',mfc='white',mec=ink,ls='none',label='Abstain'),Line2D([0],[0],color=grey,lw=1,label='Numerical allowance')]
 for j,(q,t,u) in enumerate([('G','Directional drive',r'$G^*_{\rm V9430}-G^*_{\rm V9548}$'),('peak_sd','Uniform uptake',r'$10^3\,(\sigma^{\rm peak}_{\rm V9548}-\sigma^{\rm peak}_{\rm U12})$')]):
  ax=axs[j];title(ax,t,'ab'[j])
  ax.axhspan(-.6,4.52,color='#f1f5f7',ec='none')
  ax.axvline(0,c=grey,lw=.95,ls=(0,(2,2)));ax.axhline(4.54,c='#bbc8ce',lw=.75)
  y=[];scale=1 if j==0 else 1e3;ext=[0.]
  for pos,k in enumerate(ids):
   y.append(pos)
   for b,mark,color,off in [(.02,'^',lilac,-.235),(.06,'o',navy,0),(.18,'s',orange,.235)]:
    g=p[(p.quantity==q)&(p.beta==b)&(p.seed==k)]
    stage='steady' if j==0 else 'fine' if k in ids[:5] and b==.06 else 'primary'
    s=g[g.stage==stage]
    if not len(s):continue
    r=s.iloc[0];x=r.gap*scale;dx=r.movement*scale
    confident=r.decision in ('positive','negative')
    if stage=='fine' and confident:
     # A refinement that alone resolves the nominal gap is marked separately.
     old=g[g.stage=='primary'].iloc[0];confident=old.gap*r.gap>0 and (g[g.stage=='bridge'].iloc[0].decision==r.decision)
    ax.errorbar(x,pos+off,xerr=dx,marker=mark,mfc=color if confident else 'white',mec=color,mew=1.1,color=color,ms=4.6 if b==.06 else 4,lw=1.05,capthick=.68,capsize=1.6)
    ext.extend([x-dx,x+dx])
  lim=max(abs(min(ext)),abs(max(ext)))*1.12
  ax.set(xlim=(-lim,lim),ylim=(16.7,-.78),yticks=y,yticklabels=[label(i) for i in ids],xlabel=u)
  ax.xaxis.set_major_locator(MaxNLocator(5,symmetric=True));ax.xaxis.set_minor_locator(AutoMinorLocator(2));ax.tick_params(axis='y',length=0,labelsize=8,pad=5)
  ax.text(0,-.157,'← V9548',transform=ax.transAxes,fontsize=8,weight='bold',color=blue)
  ax.text(1,-.157,'V9430 →' if j==0 else 'U12 →',transform=ax.transAxes,ha='right',fontsize=8,weight='bold',color=teal)
 fig.legend(handles=leg,loc='lower center',bbox_to_anchor=(.52,.007),ncol=5,handletextpad=.4,columnspacing=1.3)
 savefig(fig,'04_Design_margins')
def info():
 j=readtab('sensitivity_summary');z=readtab('sensitivity_jacobian').query("n==32 and dt==.00125")
 M=z[['beta','bi','tau','ratio']].values.T
 fig,(a,b)=plt.subplots(1,2,figsize=(8.15,3.66),gridspec_kw={'width_ratios':[1.07,1]})
 fig.subplots_adjust(top=.87,left=.08,right=.957,wspace=.39,bottom=.24)
 title(a,'Local parameter response','a')
 im=a.imshow(M/np.r_[np.repeat(.002,14),.02],norm=mpl.colors.SymLogNorm(1,vmin=-150,vmax=150),cmap='RdBu_r',aspect='auto',interpolation='none')
 a.set_yticks(range(4),[r'$\beta$',r'$\mathrm{Bi}$',r'$\tau$',r'$r$'])
 a.set_xticks([2,8.5,13,14],['Mean','Profile',r'$\Delta c$',r'$J_n$']);a.tick_params(length=0,pad=5)
 for x0 in [4.5,12.5,13.5]:a.axvline(x0,c='w',lw=1.5)
 bar=fig.colorbar(im,ax=a,orientation='horizontal',pad=.2,aspect=33,fraction=.07);bar.set_label('Change per log parameter / assumed error',fontsize=8);bar.ax.tick_params(labelsize=7)
 title(b,'Resolving normal resistance','b')
 for (n,t),g in j.groupby(['n','dt']):
  y=g.profiled_beta_norm.to_numpy()
  b.plot(np.arange(4),y,marker='o',ms=5,mfc='white',lw=1.6,label=f'{n}³, Δt* = {t:g}',color=blue if t==.00125 and n==32 else orange if n==24 else teal)
 b.set_yscale('log');b.set_xticks(range(4),['Mean','+ Profile','+ Jump','+ Flux']);b.tick_params(axis='x',labelsize=8,pad=7)
 b.set_ylabel('Profiled sensitivity (dimensionless)',fontsize=9)
 b.set_ylim(j.profiled_beta_norm.min()*.52,j.profiled_beta_norm.max()*75)
 b.legend(loc='upper left',fontsize=7.4)
 fig.text(.717,.063,'Synthetic • nominal V9548',fontsize=8,ha='center',weight='bold')
 savefig(fig,'06_Resistance_information')
if __name__=='__main__':
 pairs()
 if (D/'sensitivity_summary.csv').exists():info()

