"""Publication plots. Summaries are calculated from simulation tables."""
from base import *
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import matplotlib.lines as lines
import pandas as pd
blue='#31568C';ink='#102C41';warm='#BB4E24';teal='#00796E';grey='#5D7181';light='#CAD7E1';gold='#BD7B10'
D=P/'redrawn';flux=r'$\mathrm{\mu mol\,m^{-2}\,s^{-1}}$';conc=r'$\mathrm{mol\,m^{-3}}$'
mpl.rcParams.update({'font.family':'Arial','font.size':10,'axes.edgecolor':ink,'axes.labelcolor':ink,'text.color':ink,'xtick.color':ink,'ytick.color':ink,'axes.linewidth':1.05,'axes.spines.right':True,'axes.spines.top':True,'xtick.direction':'in','ytick.direction':'in','xtick.top':True,'ytick.right':True,'legend.frameon':False,'legend.fontsize':9,'pdf.fonttype':42,'svg.fonttype':'none','mathtext.fontset':'stixsans','axes.titleweight':'bold','axes.titlesize':11.5})
def df(n):return pd.read_csv(R/(n+'.csv'))
def canvas(n,m,width,height,title,note,bottom=.16,top=.74,space=.35):
 fig,ax=plt.subplots(n,m,figsize=(width,height),squeeze=False)
 fig.subplots_adjust(left=.088,right=.968,bottom=bottom,top=top,wspace=space,hspace=.42)
 fig.text(.036,.957,title,ha='left',va='top',weight='bold',size=16)
 fig.text(.037,.957-.305/height,note,ha='left',va='top',size=10,color=grey)
 return fig,ax.ravel()
def panel(ax,name):
 ax.set_title(name,loc='left',pad=9)
def save(fig,name,caption):
 for ext in ['png','pdf','svg']:
  fig.savefig(D/(name+'.'+ext),dpi=360 if ext=='png'else 220,facecolor='white')
 fig.savefig(T/(name+'.png'),dpi=105);plt.close(fig)
 (D/(name+'.md')).write_text(caption+'\n','utf8')
def control():
 f,(a,b,c)=canvas(1,3,11.4,4.2,'A balanced current can still violate the contact law','Synthetic 3D controls   /   108 matched tests, four injected faults and five refinements   /   positive current points outward',bottom=.205,top=.72,space=.39)
 from junction import graph
 z=np.load(V/'junction.npz');g=graph(partial=True);q=z['q']
 # Both bulk-to-sheet normals are positive toward that sheet. Plot net normal input against lateral output.
 x=g.kind==1;y=g.kind==2
 net=np.bincount(g.j[x],weights=q[x],minlength=g.M)[g.N:]
 out=(np.bincount(g.i[y],weights=q[y],minlength=g.M)-np.bincount(g.j[y],weights=q[y],minlength=g.M))[g.N:]
 net*=1009.664;out*=1009.664
 lo,hi=np.percentile(net,[0,100]);v=max(abs(lo),abs(hi))*1.12
 a.plot([-v,v],[-v,v],color=warm,lw=1.5,label='Balance')
 a.scatter(net,out,s=20,facecolor='white',edgecolor=ink,linewidth=1.05,label=f'{len(net)} sheets')
 a.set(xlim=(-v,v),ylim=(-v,v),xlabel='Net normal input (amol s$^{-1}$)',ylabel='Lateral outflow (amol s$^{-1}$)');a.legend(loc='upper left')
 panel(a,'a   Sheet balance')
 h=df('faults');r=np.arange(4)
 b.axhline(1e-6,ls='--',lw=1,color=grey)
 b.scatter(r-.08,h.incidence,s=38,fc='white',ec=blue,marker='o',label='Mass residual')
 b.scatter(r+.08,h[['outer','law','opposite']].max(axis=1),s=31,color=warm,marker='D',label='Law residual')
 b.set(yscale='log',ylim=(1e-12,1e6),xlim=(-.45,3.45),ylabel='Residual / peak current (1)',xticks=r,xticklabels=['Loop','Stale','Flip','Area'])
 b.text(3.25,2.2e-6,'Limit',ha='right',size=9,color=grey)
 b.legend(loc='upper center',handletextpad=.2,borderpad=.15)
 panel(b,'b   Rejection controls')
 z=df('mixed');q=z.iloc[1:]
 c.plot(q.n,100*q.donor,'o-',lw=1.6,mfc='white',mec=warm,color=warm,ms=7,mew=1.4,label='Largest face error')
 c.plot(q.n,100*q.relative,'s-',lw=1.6,mfc='white',mec=blue,color=blue,ms=6,mew=1.4,label='Vector error vs 24³')
 c.set(ylim=(-5,107),xticks=q.n,xlabel='Cells per axis (count)',ylabel='Relative error (%)')
 c.legend(loc='upper right',handletextpad=.4);panel(c,'c   Fixed coarse currents')
 for o in [a,c]:o.yaxis.set_minor_locator(AutoMinorLocator(2))
 save(f,'01_laws','**Interface conservation and falsification.** a, Net normal input and lateral outflow on one slotted three-dimensional partial-cell junction. A single marker represents a sheet. b, Maximum relative residual under circulation, stale neighbor, normal reversal and missing boundary area. The loop and area faults escape incidence alone. c, Coarse-face rate discrepancy divided by the original peak and block-mean vector error relative to the finite 24³ control. Selective refinement at 10, 12 and 14 cells per axis gives way to uniform splitting at 16 and 24. The last blue point is self-comparison. The old totals remain incompatible. Synthetic simulation only. Sources are witness/junction.npz and results/faults.csv and mixed.csv.')
if __name__=='__main__':control()
