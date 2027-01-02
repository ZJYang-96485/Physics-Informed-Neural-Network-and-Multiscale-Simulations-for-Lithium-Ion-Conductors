"""Technical review figure. Output in a fresh directory supplied on the command line."""
from pathlib import Path
import csv
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import numpy as np

data = Path(__file__).resolve().parent/'data'
dest = Path(sys.argv[1])
dest.mkdir(exist_ok=False)
def read(name):
    return list(csv.DictReader((data/name).read_text(encoding='utf8').splitlines()))

blue, orange, black, grey = '#245B89','#BC4E18','#162737','#D8E0E5'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':black,
                     'axes.labelcolor':black,'axes.edgecolor':black,'axes.linewidth':.8,
                     'xtick.color':black,'ytick.color':black,'svg.fonttype':'none',
                     'svg.hashsalt':'r24-review-1','axes.spines.right':False,'axes.spines.top':False})
fig = plt.figure(figsize=(10.6,3.62),facecolor='white')
a = fig.add_axes([.062,.19,.317,.63])
b = fig.add_axes([.493,.19,.195,.63])
c = fig.add_axes([.783,.19,.195,.63])
rows = read('two_traces.csv')
for m,color,ls,label in [('BF',blue,'-','Blocked'),('SF',orange,'--','Area swap')]:
    t,y = np.array([(float(r['time_s']),float(r['lag_mol_m3'])) for r in rows if '_'+m+'_' in r['case']]).T
    a.plot(t,y,c=color,linestyle=ls,lw=1.9,label=label)
a.axvspan(240,360,color='#F0F4F6',zorder=-2)
for k in [90,180,240]:
    a.axvline(k,c='#a5b1bb',lw=.7,ls=':',zorder=-1)
a.set(xlim=(0,360),ylim=(0,84),xticks=[0,90,180,240,300,360],yticks=[0,20,40,60,80],
      xlabel='Time (s)',ylabel='Surface Li lag (mol m$^{-3}$)')
a.text(300,54,'Rest',ha='center',color='#536673')
a.legend(frameon=False,loc='upper right',handlelength=2.5,borderaxespad=.3)
a.yaxis.set_minor_locator(AutoMinorLocator(2))
parents = read('parents.csv')
for ax,key,ticks,xlim,unit in [(b,'B-S voltage (uV)',[0,.5,1,1.5],(-.2,1.58),'Voltage MAE reduction (µV)'),
                              (c,'peak change (pp)',[-2,-1,0],(-2.22,.68),'Peak MAE reduction (pp)')]:
    for j,marker in enumerate(['o','D']):
        r = [v for v in parents if v['metric']==key and int(v['placement'])==j]
        values = [float(v['gain_vs_offset']) for v in r]
        ax.scatter(values,np.arange(8)+(-.115 if j==0 else .115),edgecolors=blue if j==0 else orange,
                   marker=marker,s=19,linewidth=1.15,facecolors=blue if j==0 else 'white',label=f'Grid {j}',zorder=4)
    ax.set(xlim=xlim,ylim=(7.6,-.6),xticks=ticks,xlabel=unit,yticks=range(8))
    ax.set_yticklabels(['D'+v['parent'] for v in r],fontsize=8)
    ax.tick_params(axis='y',length=0)
    ax.spines['left'].set_visible(False)
    ax.grid(axis='y',color=grey,alpha=.7,lw=.6)
    ax.axvline(0,c=black,lw=.9)
    ax.xaxis.set_minor_locator(AutoMinorLocator(2))
    ax.legend(loc='lower left',bbox_to_anchor=(-.05,.987),frameon=False,ncol=2,handletextpad=.15,columnspacing=.8,fontsize=8,borderaxespad=.2)
for ax,label,title in [(a,'a','Matched surface access'),(b,'b','Voltage contrast'),(c,'c','Peak-current contrast')]:
    fig.text(ax.get_position().x0-.042,.937,label,weight='bold',fontsize=12,color=black)
    fig.text(ax.get_position().x0,.937,title,weight='bold',fontsize=10.5,color=black)
fig.savefig(dest/'review.svg',metadata={'Date':None})
fig.savefig(dest/'preview.png',dpi=130)
plt.close(fig)
