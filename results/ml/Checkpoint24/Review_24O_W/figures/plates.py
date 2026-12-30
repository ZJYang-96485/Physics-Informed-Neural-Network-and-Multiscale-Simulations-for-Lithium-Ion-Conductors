"""Read compact, immutable table coordinates. All axes show physical values."""
from plot import *
from matplotlib.patches import Rectangle
S=O/'scoring/final'
A=['FB','FO','RB','RO']
def plate1(out,fmts):
 h=O/'physics'
 d=pd.read_csv(h/'maps.csv')
 b=np.load(h/'facets.npz');f=b['facets']
 assert np.allclose(f[:,0],2.) and d.qfrac.max()-d.qfrac.min()<1e-12
 y=np.linspace(-2,2,49);z=np.sort(np.r_[y,-.125,.125])
 iy,iz=np.digitize(f[:,1],y)-1,np.digitize(f[:,2],z)-1
 assert len(set(zip(iy,iz)))==len(f)
 signed=colors.LinearSegmentedColormap.from_list('exchange',['#293f7e','#4787b6','#f9faf5','#eb9358','#9a2a22'])
 fig=plt.figure(figsize=(9.05,7.35))
 for g,(x,caption)in enumerate(zip([.121,.568],['Signed surface current','Solid-side depletion'])):
  fig.text(x,.946,'ab'[g],fontsize=14,weight='bold')
  fig.text(x+.031,.946,caption,fontsize=11.5,weight='bold')
  axs=fig.add_gridspec(4,3,left=x,right=x+.395,bottom=.226,top=.87,wspace=.026,hspace=.034)
  for i,a in enumerate(A):
   for j,t in enumerate(['load','zero','two']):
    ax=fig.add_subplot(axs[i,j]);ax.set_aspect('equal')
    v=np.full((len(z)-1,len(y)-1),np.nan);v[iz,iy]=b[a+'_'+t][:,g]*(1 if g else 1e3)
    cm=mpl.colormaps['viridis'] if g else signed
    norm=colors.Normalize(0,90) if g else colors.TwoSlopeNorm(vmin=-36,vcenter=0,vmax=36)
    im=ax.pcolormesh(y,z,v,norm=norm,cmap=cm,shading='flat',antialiased=False,rasterized=True)
    ax.axis('off')
    if i==0:
     ax.text(.5,1.159,['Late load','First zero','+2 s'][j],ha='center',transform=ax.transAxes,fontsize=9.5,weight='bold')
     ax.text(.5,1.044,['1.824 pA','0 pA','0 pA'][j],ha='center',transform=ax.transAxes,fontsize=8.1,c=gray)
    if j==0 and g==0:
     ax.text(-.145,.54,a,transform=ax.transAxes,ha='right',fontsize=11.5,weight='bold')
     ax.text(-.145,.39,'Blocked' if i%2==0 else 'Open',transform=ax.transAxes,ha='right',fontsize=8.7,color=gray)
  cb=fig.colorbar(im,cax=fig.add_axes([x+.028,.176,.337,.014]),orientation='horizontal',ticks=[0,30,60,90] if g else [-36,-18,0,18,36])
  cb.ax.minorticks_off();cb.ax.tick_params(length=3,direction='out',pad=2)
  cb.set_label(r'$C\,(\bar{x}-x_f)$ (mol m$^{-3}$)' if g else r'$F\,\mathbf{J}\cdot\mathbf{n}$ (mA m$^{-2}$)   ·   outward positive',labelpad=2)
 fig.add_artist(Line2D([.044,.044+ax.get_position().width/4],[.222,.222],transform=fig.transFigure,c=black,lw=2.3,solid_capstyle='butt'))
 fig.text(.06,.235,'1 µm',ha='center',fontsize=8.4)
 fig.text(.043,.067,'Simulated D48   /   History A',weight='bold',fontsize=9.3)
 fig.text(.32,.067,'Each arm loses 0.1425 C at layer scale. The net currents above sum over all wet faces.',fontsize=8.7)
 fig.text(.043,.03,r'F and R denote two axis assignments. The same end face at $x=2$ µm is shown throughout. The layer has one common potential.',fontsize=8.6,color=gray)
 export(fig,out,'01_Surface',fmts)
traces=[('obs','Measured',black,'-'),('B','Electrical RC',purple,(0,(2,1.2))),('sphereV','Volume sphere',gold,(0,(1,1.4))),('sphereA','Area sphere',teal,(0,(4,1.75))),('coupled','Coupled 3D',orange,'-')]
def draw(ax,x,v,kind='',fac=1):
 for key,label,c,ls in traces:
  if key=='obs'and kind=='err_':continue
  k=kind+key+'_mV' if kind else ('obs_mV'if key=='obs'else 'pred_'+key+'_mV')
  ax.plot(x,v[k]*fac,c=c,ls=ls,lw=1.75 if key=='obs'else 1.15,alpha=1 if key=='obs'else .94)
def plate2(out,fmts):
 d=pd.read_csv(S/'load.csv.gz');e=pd.read_csv(S/'errors.csv')
 fig,aa=plt.subplots(4,4,figsize=(10.05,8.75),gridspec_kw=dict(hspace=.54,wspace=.355,height_ratios=[1.23,.9,.9,.88]))
 fig.subplots_adjust(left=.094,right=.982,bottom=.121,top=.875)
 legend(fig,[key(l,c,s) for _,l,c,s in traces],.989)
 for j,n in enumerate([10,25,27,36]):
  a,b,c,r=aa[:,j]
  f=d[d.pulse==n];v=f[f.t_s>=0];assert len(f)==len(v)+1
  q=v.Q_mAh;xm=.57 if j==1 else .115
  head(a,f'Pulse {n}   /   '+('1.0'if j==1 else '0.5')+' mA')
  a.text(0,1.22,'Fit' if j==0 else 'Evaluation',transform=a.transAxes,color=blue if not j else teal,fontsize=8.8,weight='bold')
  draw(a,q,v,fac=.001)
  a.set_xlim(0,xm)
  a.yaxis.set_major_formatter(FormatStrFormatter('%.3f'))
  a.set_xlabel('Extracted charge (mAh)')
  z=f[f.t_s<=46]
  draw(b,z.t_s,z)
  b.set_xlim(-.8,30)
  b.set_xlabel('Time from onset (s)')
  b.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
  c.axhline(0,lw=.8,c=gray,alpha=.8);draw(c,v.t_s,v,'err_')
  c.set_ylim(-22,10);c.set_yticks([-20,-10,0,10])
  er=e[(e.pulse==n)&(e.model=='coupled')].iloc[0].Q
  c.text(.045,.07,r'$E_Q$ = '+f'{er:.2f} mV',transform=c.transAxes,fontsize=8.15,color=orange,weight='bold',bbox=dict(facecolor='white',edgecolor='none',pad=.4,alpha=.84))
  r.plot(v.t_s,v.excess_coupled_mV,c=orange,lw=1.6)
  r.set_ylim(0,1.5);r.set_yticks([0,.5,1,1.5])
  for ax in (a,b):ax.yaxis.set_major_locator(MaxNLocator(4))
  for ax in (c,r):
   ax.set_xlim(0,2050 if j==1 else 825);ax.set_xticks([0,1000,2000] if j==1 else [0,400,800])
   ax.set_xlabel('Time from onset (s)')
   if j:ax.tick_params(labelleft=False)
  for ax in (a,b,c,r):ax.grid(axis='y',c=pale,lw=.55,zorder=0);ax.set_axisbelow(True)
 for i,text in enumerate([r'$U$ vs Li (V)',r'$U$ vs Li (mV)','Residual (mV)','3D excess (mV)']):
  ax=aa[i,0];ax.set_ylabel(text)
  stamp(ax,'abcd'[i],-.396,1.03)
 fig.text(.059,.048,'2327   /   One electrode',weight='bold',fontsize=9.5)
 fig.text(.268,.048,'Each prediction uses the prior rest voltage and recorded current. Zero time marks sustained extraction.',fontsize=8.65)
 fig.text(.059,.018,'Voltage scales vary by pulse. Residual = prediction − measurement. The surface signal is the simulated excess over a uniform particle before fitting.',fontsize=8.45,c=gray)
 export(fig,out,'02_Loaded',fmts)
def plate3(out,fmts):
 d=pd.read_csv(S/'rest.csv.gz')
 e=pd.read_csv(S/'errors.csv');h=pd.read_csv(O/'physics/paired/history.csv')
 fig=plt.figure(figsize=(9.2,8.55))
 legend(fig,[key(l,c,s)for _,l,c,s in traces],.995)
 grid=fig.add_gridspec(1,3,left=.092,right=.975,top=.902,bottom=.712,wspace=.24)
 for j,n in enumerate([25,27,36]):
  u=fig.add_subplot(grid[j]);q=d[(d.pulse==n)&(d.t_s>=2)]
  draw(u,q.t_s,q,'Y_')
  head(u,f'Pulse {n}');stamp(u,'abc'[j],-.231,.995)
  u.set(xlim=(0,120),xticks=[2,30,60,90,120],ylim=(-.1,4.1),xlabel='Time since first zero (s)')
  u.grid(c=pale,lw=.6,axis='y');u.set_axisbelow(True)
  if not j:u.set_ylabel('Drop from +2 s (mV)')
  else:u.tick_params(labelleft=False)
 grid=fig.add_gridspec(2,1,left=.092,right=.975,top=.598,bottom=.302,hspace=.16,height_ratios=[1.2,1])
 a,b=[fig.add_subplot(grid[i]) for i in range(2)]
 stamp(a,'d',-.069,1.04);stamp(b,'e',-.069,.94)
 for ax in (a,b):
  for lo,hi,c,t in [(1,18,'#f2f5f8','Fit'),(19,24,'#f9efde','Diagnostic'),(25,36,'#e7f4f2','Evaluation')]:
   ax.axvspan(lo-.5,hi+.5,fc=c,lw=0)
   if ax==a:ax.text((lo+hi)/2,1.07,t,ha='center',transform=a.get_xaxis_transform(),weight='bold',fontsize=9)
  ax.set(xlim=(.5,36.5),xticks=[1,6,12,18,24,30,36])
  ax.xaxis.set_minor_locator(mpl.ticker.MultipleLocator(1))
 a.tick_params(labelbottom=False)
 for name,l,c,ls in traces:
  q=e[e.model==('coupled' if name=='obs'else name)]
  a.plot(q.pulse,q.D_obs if name=='obs' else q.D_hat,marker='o'if name=='obs'else None,ms=3.5,c=c,ls=ls,lw=1.18 if name!='obs'else .75)
 a.set(ylabel='120 s drop (mV)',ylim=(.5,4.8),yticks=[1,2,3,4])
 b.axhline(0,c=gray,lw=.8)
 q=e[e.model=='sphereA'].set_index('pulse');u=e[e.model=='coupled'].set_index('pulse')
 for k,c,m,s in [('D',blue,'o','Endpoint'),('Y',orange,'D','Curve')]:
  b.plot(q.index,q[k]-u[k],c=c,lw=.85,marker=m,ms=3.45,mew=.3,mec='white',label=s)
 b.set(xlabel='Pulse number',ylabel='Gain (mV)',ylim=(-.29,.205),yticks=[-.2,0,.2])
 b.legend(loc='lower left',ncol=2,columnspacing=1,handlelength=1.4,borderpad=.25)
 b.text(35.99,-.222,'Area sphere error − coupled 3D error',ha='right',c=gray,fontsize=8.2)
 grid=fig.add_gridspec(1,2,left=.155,right=.96,top=.191,bottom=.089,wspace=.35)
 for j,t in enumerate([30,120]):
  v=fig.add_subplot(grid[j])
  stamp(v,'fg'[j],-.372 if not j else -.15,.99)
  head(v,f'Simulated A − B at {t} s')
  v.axvline(0,c=gray,lw=.85,ls='--')
  for i,(m,c) in enumerate(zip(['coupled','tangent','robin'],[orange,blue,teal])):
   p=h[(h.arm=='mean')&(h.law==m)&(h.rest_s==t)].iloc[0]
   v.errorbar(p.delta_uV,i,xerr=p.allowance_uV,marker='o',ms=5.6,color=c,capsize=3,lw=1.5)
  v.set(xlim=(-182,56),xticks=[-150,-100,-50,0,50],yticks=[0,1,2],ylim=(2.47,-.47),xlabel='Difference in recovery (µV)')
  v.set_yticklabels(['Coupled','Tangent','Robin'] if not j else [])
  v.yaxis.set_minor_locator(mpl.ticker.NullLocator())
 fig.text(.043,.013,'Simulation only   /   Four D48 arms averaged. Bars sum numerical sensitivities. A and B exchange the first two steps at equal charge.',fontsize=8.65,c=gray)
 export(fig,out,'03_Recovery',fmts)
if __name__=='__main__':
 for j in sys.argv[1]:globals()['plate'+j](sys.argv[2],sys.argv[3:] or ['pdf','svg','png'])
