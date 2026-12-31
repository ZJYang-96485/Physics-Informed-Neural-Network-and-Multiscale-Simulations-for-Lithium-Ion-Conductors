"""Render Fig. 5 from the matched 1 s records and held-cell means. Pass a PDF destination."""
from pathlib import Path
import csv,gzip,sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
root=Path(__file__).resolve().parent
navy='#152F48';teal='#00796F';slate='#526579';orange='#B9531F';line='#D0DBE4'
mpl.rcParams.update({'text.color':navy,'font.size':9,'font.family':'DejaVu Sans','axes.labelcolor':navy,'axes.edgecolor':slate,
    'xtick.color':navy,'ytick.color':navy,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none','axes.linewidth':.8})
with gzip.open(root.parent/'mj1/tables/matched.csv.gz','rt',encoding='utf8')as f:
    data=list(csv.DictReader(f))
with (root/'tables/summary.csv').open(encoding='utf8')as f:
    scores={r['setting']:r for r in csv.DictReader(f)}
fig=plt.figure(figsize=(11,5.15))
def note(x,y,txt,bold=False,size=9,color=navy):
    fig.text(x,y,txt,va='center',weight='bold' if bold else 'normal',fontsize=size,color=color)
for lab,x,s in [('a',.024,'Recorded voltage'),('b',.402,'Charge gain'),('c',.720,'Taper gain')]:
    note(x,.945,lab,True,13,teal);note(x+.024,.945,s,True,11)
for c,start,bot in [(2,265,.575),(3,316,.203)]:
    rows={int(r['processed_s']):float(r['V_V']) for r in data if int(r['cell'])==c and r['processed_s'] and int(r['charge_step'])==32}
    t=np.arange(start,start+33)
    v=np.array([rows[k] for k in t])
    assert np.max(abs(np.diff(v)*1000-.4))<1.e-9
    a=fig.add_axes([.076,bot,.195,.244])
    a.plot(t,v,color=slate,lw=.85,marker='.',ms=3.1)
    yes=t%5==0
    a.scatter(t[yes],v[yes],s=26,facecolor='white',edgecolor=orange,lw=1.35,zorder=4)
    a.set_xlim(start-1,start+33);a.set_xticks(t[::8]);a.set_ylim(3.919,3.935)
    a.set_yticks([3.920,3.924,3.928,3.932])
    a.yaxis.set_major_formatter(mpl.ticker.FormatStrFormatter('%.3f'))
    a.set_ylabel('Voltage (V)')
    a.tick_params(labelsize=8.2)
    note(.076,bot+.275,f'Cell {c}    /    2.5C',True,color=slate)
    if c==3:a.set_xlabel('Step time (s)')
note(.076,.064,'Open circles mark voltage-fit rows.',size=8.7,color=slate)
order=['all','ramp','thermal','voltage','joint23','joint14','joint12','joint13','joint24','joint34']
labels=['None','13 voltages','Heat, 2 + 3','Voltage, 2 + 3','Both, 2 + 3','Both, 1 + 4','Both, 1 + 2','Both, 1 + 3','Both, 2 + 4','Both, 3 + 4']
note(.30,.85,'Omitted',True,color=slate)
for j,(key,k,x,w,lim,xlab)in enumerate([('Q_abs_mAh',1,.410,.255,7,'MAE difference (mAh)'),('taper_MAE_A',1000,.722,.255,46,'MAE difference (mA)')]):
    a=fig.add_axes([x,.202,w,.617])
    a.set_ylim(9.5,-.5);a.set_xlim(-lim,lim)
    a.axvline(0,lw=1,color=navy)
    a.set_xticks([-6,-3,0,3,6] if j==0 else [-40,-20,0,20,40])
    a.grid(axis='x',lw=.5,color=line)
    a.spines['left'].set_visible(False)
    a.tick_params(axis='y',left=False,pad=8)
    for n in [1.5,4.5]:
        a.axhline(n,lw=.6,color=line)
    a.set_yticks(range(10),labels if j==0 else ['']*10)
    for y,s in enumerate(order):
        xs=[float(scores[s][m+'_minus_BE37_'+key])*k for m in ('sphere','electrical')]
        a.plot(xs,[y-.126,y+.126],color=slate,lw=1,zorder=2)
        for i,xv in enumerate(xs):
            a.plot(xv,y+[-.126,.126][i],marker=['o','D'][i],c=[teal,orange][i],mec='white',mew=.55,ms=6.4 if i==0 else 5.9,zorder=4)
    a.set_xlabel(xlab)
handles=[Line2D([],[],ls='',marker=m,c=col,ms=6,label=lbl)for m,col,lbl in [('o',teal,'Sphere minus BE37'),('D',orange,'Electrical minus BE37')]]
fig.legend(handles=handles,loc='center',bbox_to_anchor=(.694,.867),ncol=2,frameon=False,handletextpad=.35)
note(.376,.064,'3C evaluation, cells 5–8. Positive gains favor the 37-mode model (BE37).',size=9,color=slate)
fig.savefig(Path(sys.argv[1]),metadata={'Title':'Which training voltages change the ranking?','Author':'Cathode transport project'})
plt.close(fig)
