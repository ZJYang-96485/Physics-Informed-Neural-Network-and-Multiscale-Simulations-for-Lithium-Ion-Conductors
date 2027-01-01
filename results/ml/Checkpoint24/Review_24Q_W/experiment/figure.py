"""Render 24Q experimental diagnostics directly from the packaged tables."""
import csv, io, os, sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parent
def records(name):
    with (ROOT/name).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def render():
    plt.rcParams.update({'font.size':8.2,'font.family':'DejaVu Sans','pdf.fonttype':42,
        'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#73808d',
        'axes.linewidth':.65,'xtick.color':'#2f4352','ytick.color':'#2f4352',
        'text.color':'#132b3c','axes.labelcolor':'#2f4352','axes.axisbelow':True,
        'xtick.major.size':2,'ytick.major.size':2,'legend.frameon':False,
        'axes.titleweight':'bold','axes.titlesize':9,'legend.fontsize':8})
    fig,axes = plt.subplots(2,2,figsize=(8.0,5.45))
    fig.subplots_adjust(left=.132,bottom=.097,right=.981,top=.872,hspace=.79,wspace=.356)
    ink,brown,blue,green = '#1d4361','#b24c10','#1669a0','#007969'
    (a,b),(c,d) = axes
    for ax,lbl,title in zip(axes.flat,'abcd',['2327   Loaded voltage error','2327   Influence of each pulse',
                                           'MJ1   Added charge','MJ1   Taper current']):
        ax.text(-.014,1.24,lbl,transform=ax.transAxes,weight='bold',size=11,ha='right')
        ax.text(.032,1.24,title,transform=ax.transAxes,weight='bold',size=10)
    pulses = records('pulses.csv')
    p = np.arange(25,37)
    vals = lambda col: np.array([float(r[col]) for r in pulses])
    a.axvspan(24.4,26.5,color='#f7f1e5')
    a.vlines(p,vals('fixed_MAE_mV'),vals('secant_MAE_mV'),lw=1.35,color='#a9b3bd')
    a.plot(p,vals('fixed_MAE_mV'),'o',color=ink,ms=4.5,mfc='white',mew=1.2,label='Fixed slope')
    a.plot(p,vals('secant_MAE_mV'),'D',color=green,ms=4,label='Prior secant')
    a.set(xlabel='Pulse in acquisition order',ylabel='Charge-weighted MAE (mV)',
          xlim=(24.4,36.6),ylim=(-.15,14),xticks=p,yticks=np.arange(0,13,3))
    a.text(26.48,12.82,'12.82',va='center',color=green)
    a.text(25.44,9.6,'9.58',va='center',color=ink)
    omitted = records('pulse_omissions.csv')
    b.axvspan(23.35,24.59,color='#ecf1f5')
    b.axhline(0,lw=.8,color='#728394')
    for wt,col,symbol,lbl in [('equal',blue,'o','Equal pulse'),('charge',brown,'s','Pooled charge')]:
        z = [float(r['change_mV']) for r in omitted if r['weights']==wt and '-' not in r['omit']]
        b.plot(np.arange(24,37),z,marker=symbol,ms=4,ls='none',color=col,label=lbl)
    b.set(xlim=(23.35,36.6),ylim=(-3.6,3.5),xticks=np.arange(24,37),xticklabels=['All',*map(str,p)],
          xlabel='Pulse omitted from the mean',ylabel='Secant − fixed MAE (mV)',yticks=np.arange(-3,4))
    for ax in (a,b):
        ax.grid(axis='y',lw=.48,color='#d7dfe3')
        ax.legend(loc='lower left',bbox_to_anchor=(-.017,1.017),ncol=2,columnspacing=1.45,
                  borderaxespad=0,handletextpad=.28,handlelength=1)
    cells = records('cells.csv')
    styles = [('omit25','2.5',blue,.125,'2.5C excluded'),('omit3','3',brown,-.125,'3C excluded')]
    for ax,col,mult,xlim,ticks,xlabel in [(c,'Q_abs_mAh',1,(-2.4,13.5),[-2,0,3,6,9,12],'Control − BE37 error (mAh)'),
                                         (d,'taper_MAE_A',1000,(-60,125),[-50,-25,0,25,50,75,100],'Control − BE37 MAE (mA)')]:
        ax.grid(axis='x',lw=.48,color='#d7dfe3')
        ax.axvline(0,lw=.8,color='#728394')
        for reg,rate,color,dy,lbl in styles:
            def losses(model):
                z = [r for r in cells if (r['regime'],r['rate_C'],r['model'])==(reg,rate,model)]
                assert [int(r['cell']) for r in z]==list(range(5,9))
                return mult*np.array([float(r[col]) for r in z])
            for j,m in enumerate(['kernel','sphere','electrical','area']):
                dif = losses(m)-losses('be37')
                ax.hlines(j+dy,min(dif),max(dif),lw=1,color=color,alpha=.65)
                ax.plot(dif,np.full(4,j+dy),'o',ms=3.7,mfc='white',mec=color,mew=.8)
                ax.plot(np.mean(dif),j+dy,'D',ms=4.5,color=color)
        ax.set(yticks=range(4),yticklabels=['7 modes','Sphere','Electrical','No memory'],
               xlabel=xlabel,ylim=(-.47,3.49),xlim=xlim,xticks=ticks)
    c.legend(handles=[Line2D([],[],marker='D',ls='',ms=4.3,color=k,label=l) for _,_,k,_,l in styles],
             loc='lower left',bbox_to_anchor=(-.02,1.018),ncol=2,columnspacing=1.25,
             borderaxespad=0,handletextpad=.25,handlelength=1)
    d.text(0,1.086,'Open circles show cells 5–8. Diamonds show means.',transform=d.transAxes,fontsize=8)
    for ext in ('png','pdf'):
        f = io.BytesIO()
        fig.savefig(f,format=ext,dpi=215,metadata={'CreationDate':None} if ext=='pdf' else None)
        data = f.getvalue()
        name = 'experiments.'+ext
        if len(sys.argv)==2 and sys.argv[1]=='--record':
            sys.path.insert(0,os.environ['Q24_ROOT'])
            import manage
            assert ROOT==manage.W/'experiment'
            manage.put(ROOT/name,data)
        else:
            assert len(sys.argv)==1 and data==(ROOT/name).read_bytes(),name
        print(name,len(data))
    plt.close(fig)
if __name__=='__main__':
    render()
