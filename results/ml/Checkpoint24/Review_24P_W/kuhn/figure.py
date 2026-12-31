"""Figure from retained 2327 tables. --render NEW_DIRECTORY emits SVG and PDF."""
from pathlib import Path
import argparse,io,os,sys
from overview import rows
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

INK='#152F45';FIX='#526579';SEC='#00796F';LOST='#DA8C26';REM='#A9C7E0';GRID='#D8E1E6'
def figure():
    mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':INK,'axes.labelcolor':INK,
        'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
        'axes.edgecolor':'#B9C7D5','xtick.color':FIX,'ytick.color':FIX,'xtick.major.size':0,
        'ytick.major.size':0,'axes.axisbelow':True,'font.size':9,'pdf.fonttype':42,
        'svg.fonttype':'none','svg.hashsalt':'2327-P','legend.frameon':False})
    f=plt.figure(figsize=(12,7.8))
    f.text(.058,.95,'A two-anchor slope helps late pulses across models',fontsize=19,weight='bold')
    f.text(.058,.914,'Kuhn 2327   /   One positive electrode vs lithium   /   Pulses 25–36   /   Retrospective comparison',fontsize=10.5,color=FIX)
    f.add_artist(Line2D([.058,.962],[.892,.892],transform=f.transFigure,lw=.9,color=GRID))
    c={(int(r['pulse']),r['mode']):r for r in rows('case') if r['model']=='coupled'}
    s={(r['model'],r['mode'],r['block']):r for r in rows('summary')}
    g={(r['block'],r['mode']):r for r in rows('sensitivity')
       if r['model']=='coupled' and r['control']=='sphereA' and r['metric']=='Q'}
    def label(x,y,tag,name):
        f.text(x,y,tag,color=SEC,weight='bold',fontsize=12)
        f.text(x+.024,y,name,weight='bold',fontsize=11.75)
    label(.058,.848,'A','Loaded voltage error per pulse')
    label(.572,.848,'B','Coupled gain over the area sphere')
    label(.058,.454,'C','End rise above baseline · measured bars')
    label(.572,.454,'D','Effect of replacing the fixed slope')
    a=f.add_axes([.080,.585,.417,.200])
    a.grid(axis='y',color=GRID,lw=.7)
    a.axvspan(24.5,26.5,color='#F6ECE0',lw=0)
    x=np.arange(25,37)
    y=[c[i,'fixed']['Q']for i in x];v=[c[i,'secant']['Q']for i in x]
    a.vlines(x,np.minimum(y,v),np.maximum(y,v),color='#8DA7B4',lw=1.6)
    a.scatter(x,y,color=FIX,s=32,marker='o',zorder=3,label='Fixed slope')
    a.scatter(x,v,color=SEC,s=44,marker='D',zorder=4,label='Two-anchor slope',edgecolors='white',linewidths=.5)
    a.annotate('Pulse 26 worsens to 12.82 mV',xy=(26,v[1]),xytext=(27.15,12.45),
               arrowprops={'arrowstyle':'-','color':SEC},fontsize=9.2,color=SEC)
    a.set(xticks=x,xlim=(24.5,36.5),ylim=(0,14),yticks=[0,3,6,9,12],ylabel='Charge-weighted MAE (mV)')
    a.tick_params(pad=4)
    a.text(25.5,-.25,'1 mA',ha='center',transform=a.get_xaxis_transform(),color=FIX)
    a.text(31.5,-.25,'0.5 mA',ha='center',transform=a.get_xaxis_transform(),color=FIX)
    a.legend(loc='lower left',bbox_to_anchor=(.28,1.025),ncol=2,fontsize=9,handletextpad=.2,borderaxespad=0)
    f.text(.08,.804,'Coupled 3D',fontsize=9,color=FIX)
    b=f.add_axes([.646,.585,.302,.200])
    b.grid(axis='x',color=GRID,lw=.7)
    b.axvline(0,color=INK,lw=1.2)
    for j,key in enumerate(['evaluation','higher','lower']):
        for mode,col,marker,dy in [('fixed',FIX,'o',.16),('secant',SEC,'D',-.16)]:
            q=g[key,mode]
            b.errorbar(q['gain']*1000,2-j+dy,xerr=q['guard']*1000,fmt=marker,markersize=5,
                       color=col,lw=1.6,capsize=3)
    b.set(yticks=[2,1,0],yticklabels=['25–36','25–26','27–36'],ylim=(-.5,2.5),
          xticks=[-150,-75,0,75,150,225],xlim=(-185,255),xlabel='Sphere MAE minus coupled MAE (µV)')
    b.tick_params(pad=5)
    f.text(.646,.804,'Mean paired gain ± combined sensitivity',fontsize=9,color=FIX)
    a=f.add_axes([.080,.147,.417,.219])
    a.grid(axis='y',color=GRID,lw=.7)
    ev=rows('events')[26:]
    x=np.arange(27,37)
    z=[r['remaining_mV']for r in ev]
    a.bar(x,z,color=REM,width=.63,label='Remaining at +120 s')
    a.bar(x,[r['lost_mV']for r in ev],bottom=z,color=LOST,width=.63,label='Lost by +120 s')
    a.plot(x,[c[i,'fixed']['rise'] for i in x],color=FIX,marker='o',ms=4,lw=1.4,label='3D fixed')
    a.plot(x,[c[i,'secant']['rise'] for i in x],color=SEC,marker='D',ms=4,lw=1.65,label='3D secant')
    a.set(ylabel='Voltage rise (mV)',xlabel='Pulse in the 0.5 mA block',xticks=x,
          xlim=(26.5,36.5),ylim=(0,28),yticks=[0,5,10,15,20,25])
    a.tick_params(pad=4)
    h,l=a.get_legend_handles_labels()
    order=[2,3,0,1]
    a.legend([h[j]for j in order],[l[j]for j in order],loc='lower left',bbox_to_anchor=(-.04,1.01),
             ncol=2,fontsize=8.9,columnspacing=1.6,borderaxespad=0)
    r=f.add_axes([.575,.121,.375,.279]);r.axis('off')
    def put(x,y,v,**kw):r.text(x,y,v,ha='right' if x else 'left',transform=r.transAxes,**kw)
    for i,label in zip([0,.51,.735,.996],['MAE (mV)','Fixed','Secant','Reduction']):
        put(i,.96,label,weight='bold',fontsize=9,color=FIX)
    for j,(m,title)in enumerate([('B','Electrical B'),('sphereA','Area sphere'),('sphereV','Volume sphere'),('coupled','Coupled 3D')]):
        f0=s[m,'fixed','evaluation']['Q'];f1=s[m,'secant','evaluation']['Q']
        y=.80-j*.138
        r.plot([0,1],[y+.105]*2,transform=r.transAxes,color=GRID,lw=.8)
        for i,value in zip([0,.51,.735,.996],[title,f'{f0:.3f}',f'{f1:.3f}',f'{f0-f1:.3f}']):
            put(i,y,value,fontsize=10.2,weight='bold' if m=='coupled' else 'normal')
    put(0,.178,'The 3D gain over the area sphere changes',fontsize=10,color=INK)
    delta=1000*(g['evaluation','secant']['gain']-g['evaluation','fixed']['gain'])
    put(0,.043,f'by only {delta:.2f} µV. Both intervals include zero.',fontsize=10,weight='bold',color=SEC)
    f.add_artist(Line2D([.058,.962],[.070,.070],transform=f.transFigure,lw=.9,color=GRID))
    f.text(.058,.033,'Intervals sum changes under specified perturbations. They carry no probability interpretation.   •   Kuhn et al. 15537295, CC BY 4.0',fontsize=8.7,color=FIX)
    return f

def output():
    import datetime
    f=figure();files={}
    for fmt in ('svg','pdf'):
        buf=io.BytesIO()
        f.savefig(buf,format=fmt,metadata={'Date':None} if fmt=='svg'else {'CreationDate':None})
        files['diagnostic.'+fmt]=buf.getvalue()
    return files

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--render',type=Path)
    p.add_argument('--preview',action='store_true')
    p.add_argument('--save',action='store_true')
    a=p.parse_args()
    b=output()
    print({k:len(v)for k,v in b.items()})
    if a.preview:
        if os.getenv('P24_PDFLIB'):sys.path.append(os.environ['P24_PDFLIB'])
        import pypdfium2 as pdf
        sys.path.insert(0,os.environ['P24_LIVE'])
        import manage
        doc=pdf.PdfDocument(b['diagnostic.pdf']);page=doc[0]
        image=page.render(scale=1.5).to_pil().copy()
        with manage.mutex():
            manage.check(int(os.environ['P24_PENDING']))
            d=manage.S/'kuhn';d.mkdir(exist_ok=True)
            with (d/f'proof_{os.getpid()}.png').open('xb')as f:image.save(f,format='PNG')
    if a.save:
        from common24p import emit
        emit('figure',b,dict(source=['case','summary','events','sensitivity']))
    if a.render:
        a.render.mkdir(exist_ok=False)
        for k,v in b.items():(a.render/k).write_bytes(v)
