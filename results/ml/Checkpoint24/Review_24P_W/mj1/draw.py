"""Vector figure from plot and anchor tables only. Optional inspection PNG outside the package."""
from common import *
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

def render(anchors,preview=None):
    navy,teal,orange,slate='#132C46','#007773','#C65116','#61768A'
    grid='#DBE3E9'
    mpl.rcParams.update({'font.size':9,'text.color':navy,'axes.labelcolor':navy,'xtick.color':navy,'ytick.color':navy,
        'font.family':'DejaVu Sans','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,
        'axes.edgecolor':grid,'xtick.major.size':0,'ytick.major.size':0,'axes.axisbelow':True})
    rows0=rows(HERE/'scores/plot.csv.gz')
    lines=[('native','measured',navy,'Recorded','-'),('linear','be37',orange,'Linear R  ·  37 modes','--'),
           ('quadratic','be37',teal,'Quadratic R  ·  37 modes','-'),('linear','rate',slate,'Same-rate mean',':')]
    def series(form,model):
        selected=[r for r in rows0 if r['cell']=='5' and r['regime'] in ('observed','all')
                 and r['form']==form and r['model']==model and int(r['t_s'])>=240 and int(r['t_s'])%10==0]
        require(len(selected)==67,'Figure times missing')
        return np.array([[float(r[k]) for r in selected] for k in ['t_s','I_A','V_V','added_mAh']])
    time,amps,volts,charge=series('native','measured')
    f,axes=plt.subplots(2,2,figsize=(9.4,6.7))
    f.subplots_adjust(left=.082,right=.974,top=.765,bottom=.166,wspace=.23,hspace=.58)
    a,b,c,d=axes.ravel()
    f.text(.069,.944,'A voltage clamp can hide a large current error',fontsize=16,weight='bold')
    f.text(.069,.899,'MJ1   /   3C   /   All-rate fit   /   240 s observed     ·     Cell 5 in A–C     ·     Cells 5–8 in D',size=10,color=slate)
    for ax,title in zip([a,b,c,d],['A    Voltage error  (mV)','B    Terminal current  (A)',
                'C    Added charge error  (mAh)','D    Mean voltage error  (mV)']):
        ax.set_title(title,loc='left',weight='bold',color=navy,pad=7,size=10.3)
        ax.grid(axis='y',color=grid,linewidth=.6)
        if ax is not d:
            ax.set_xlim(240,900)
            ax.set_xticks([240,400,587,750,900])
            ax.axvline(587,color=slate,lw=1,ls=(0,(3,3)))
            ax.set_xlabel('Step time  (s)')
        if ax is not b:
            ax.axhline(0,color=navy,linewidth=.8)
    for form,m,col,label,ls in lines:
        tt,i,v,q=series(form,m)
        opt=dict(c=col,ls=ls,lw=2.2 if m=='measured' else 1.7,label=label)
        b.plot(tt,i,**opt)
        if m!='measured':
            a.plot(tt,(v-volts)*1000,**opt)
            c.plot(tt,q-charge,**opt)
    f.legend(*b.get_legend_handles_labels(),frameon=False,ncol=4,loc='upper left',bbox_to_anchor=(.057,.879),
             handlelength=3,columnspacing=1.9)
    d.set_xlim(-.45,2.45)
    for j,form in enumerate(['linear','quadratic']):
        col=[orange,teal][j]
        for r in anchors:
            if r['regime']!='all' or r['form']!=form:
                continue
            xx=[300,580,900].index(int(r['t_s']))+(j-.5)*.27
            y,z=[float(r[k]) for k in ('free_bias_mV','observed_state_bias_mV')]
            d.plot([xx,xx],[y,z],lw=1.5,c=col,zorder=2)
            d.plot(xx,y,marker='o',ms=6,mew=1.5,c=col,mfc='white',zorder=3)
            d.plot(xx,z,marker='x',ms=6,mew=1.6,c=col,zorder=4)
    d.set_xticks([0,1,2],['300 s','580 s','900 s'])
    keys=[Line2D([],[],ls='',marker=m,color=navy,mfc='white',mew=1.5,ms=5.5,label=l)
          for m,l in [('o','Free forecast'),('x','Recorded states')]]
    d.legend(handles=keys,loc='lower left',fontsize=8,frameon=False,handletextpad=.3)
    f.text(.07,.073,'Errors use forecast minus record. Dashed vertical lines mark the first sample at or above 4.1995 V.',size=9)
    f.text(.07,.041,'Lines use 10 s samples. Panel D substitutes recorded states after scoring. The same four cells were studied in 24O.',size=8.5,color=slate)
    packed=io.BytesIO()
    f.savefig(packed,format='pdf',metadata={'CreationDate':None,'Creator':'24P MJ1','Title':'MJ1 CC–CV forecast diagnostics'})
    if preview:
        with budget():
            f.savefig(preview,dpi=135)
    plt.close(f)
    return packed.getvalue()

if __name__=='__main__':
    Path(sys.argv[1]).write_bytes(render(rows(HERE/'diagnostics/anchors.csv.gz')))
