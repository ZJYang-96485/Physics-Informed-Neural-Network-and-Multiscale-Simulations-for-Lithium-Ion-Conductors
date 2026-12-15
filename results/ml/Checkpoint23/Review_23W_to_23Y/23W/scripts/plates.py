from setupw import *
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator,MaxNLocator
from matplotlib.colors import Normalize,LinearSegmentedColormap,ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from src.cathode_transport.fields.visual import surface,proj,flux,ink,grey,orange,teal
import string
P=W/'figures'
blue='#285b88';gold='#bd702b';mint='#26897d';rose='#9a3d5b';fog='#dbe4e8'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.5,'text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.linewidth':1.,'xtick.direction':'in','ytick.direction':'in','xtick.top':True,'ytick.right':True,'legend.frameon':False,'legend.fontsize':9,'svg.fonttype':'none','pdf.fonttype':42,'savefig.facecolor':'white','svg.hashsalt':'23w','mathtext.fontset':'dejavusans','axes.labelpad':6})
def save(f,name):
 for ext in ['pdf','svg','png']:f.savefig(P/(name+'.'+ext),dpi=420 if ext=='png' else 300)
 plt.close(f)
def header(f,title,deck):
 h=f.get_figheight()
 f.text(.043,1-.19/h,title,va='top',weight='bold',size=16.3)
 f.text(.043,1-.54/h,deck,va='top',size=10,color=grey)
def panel(ax,i,label):
 ax.text(-.14,1.07,string.ascii_lowercase[i],transform=ax.transAxes,size=14.5,weight='bold',va='bottom')
 ax.text(0,1.08,label,transform=ax.transAxes,size=11.9,weight='bold',va='bottom')
def chart(ax,x,y,minor=True):
 ax.set_xlabel(x);ax.set_ylabel(y)
 ax.tick_params(which='major',length=5,width=1,pad=4,labelsize=9.6)
 if minor:ax.xaxis.set_minor_locator(AutoMinorLocator(2));ax.yaxis.set_minor_locator(AutoMinorLocator(2))
 ax.tick_params(which='minor',length=2.7,width=.85)
def grid(title,deck,h=8.25):
 f=plt.figure(figsize=(11,h));header(f,title,deck)
 a=[f.add_axes([.109+.477*(i%2),.568-.462*(i//2),.358,.258]) for i in range(4)]
 return f,a
def cb(f,y,cmap,lim,title,ticks):
 a=f.add_axes([.078,y,.146,.011]);co=f.colorbar(plt.cm.ScalarMappable(norm=Normalize(*lim),cmap=cmap),cax=a,orientation='horizontal',ticks=ticks)
 co.outline.set_visible(False);co.ax.tick_params(labelsize=8.5,length=3,direction='out',top=False,pad=3)
 f.text(.078,y+.025,title,size=10)
def cut():
 f=plt.figure(figsize=(10.3,10.65));header(f,'Grain orientation, through-flow and filling in three particle designs','Simulated 4 µm envelopes     /     Two-cap drive along x     /     Uniform external bath     /     Fixed nominal inputs')
 series=[];rows=[.723,.507,.291,.075]
 cm=ListedColormap(['#ca783f','#388e8a','#52588c'])
 cmap=LinearSegmentedColormap.from_list('lithium',['#faf3d7','#f0cc83','#7dc1ad','#348e9b','#263e70','#181e48'])
 for j,i in enumerate([9430,9548,12]):
    cap=read(F/f'Nominal/nominal_{i}_cap.npz');b=read(F/f'Nominal/nominal_{i}_bath6.npz')
    assert b['state'].tolist()==['time','fill'] and abs(b['c'][1].mean()-.8)<1.e-9
    u=cap['grain_orientation'][cap['grain_id'],:,2];axis=np.argmax(abs(u),axis=1);assert np.allclose(abs(u).max(1),1.)
    title=('U' if i<60 else 'V')+str(i)
    x=.28+.235*j
    f.text(x+.111,.908,title,ha='center',size=13.7,weight='bold')
    for m,(d,v,scale_c,lim) in enumerate([(cap,axis,cm,(-.5,2.5)),(cap,cap['flux_magnitude'],flux,(0,2.2)),(b,b['c'][0],cmap,(.15,.95)),(b,b['c'][1],cmap,(.15,.95))]):
        ax=f.add_axes([x,rows[m]-.009,.222,.20]);surface(ax,d,v,scale_c,lim,cut=True,shade=m==0)
        lab=[r'$A_x/L^2$ = '+f"{np.count_nonzero(cap['gb']&(cap['normal_axis']==0))/32**2:.3f}",r'$G^*$ = '+f"{float(cap['effective_transport']):.4f}",r'$\langle c^*\rangle$ = '+f"{b['c'][0].mean():.3f}",r'$\sigma_c$ = '+f"{b['c'][1].std():.4f}"][m]
        f.text(x+.111,rows[m]-.015,lab,size=10,ha='center')
        series.append(dict(design=title,row=m,minimum=min(v),maximum=max(v),text=lab))
        if j==0 and m==0:
            a=np.array([-.74,-.54])
            for num,ch in enumerate('xyz'):
                bdir=proj[num]*.153
                ax.annotate('',xy=a+bdir,xytext=a,annotation_clip=False,arrowprops=dict(arrowstyle='-|>',color=ink,lw=.9,shrinkA=0,shrinkB=0,mutation_scale=7))
                ax.text(*(a+1.48*bdir),ch,fontsize=8,ha='center',va='center',style='italic')
            ax.plot([.46,.71],[-.632]*2,color=ink,lw=2.3,solid_capstyle='butt')
            ax.text(.585,-.60,'1 µm',ha='center',fontsize=8.6)
    for k in range(2):assert b['c'][k].min()>=.15 and b['c'][k].max()<=.95
 for m,(title,note) in enumerate([('Crystal orientation','Basal-plane normal'),('Through-flow','Steady cap drive'),('Common time',r'Bath at $t^*=0.10$'),('Common filling',r'Bath at $\langle c^*\rangle=0.80$')]):
    y=rows[m];f.text(.035,y+.135,string.ascii_lowercase[m],weight='bold',size=15);f.text(.078,y+.135,title,weight='bold',size=11.5)
    f.text(.078,y+.104,note,color=grey,size=10.1)
    if not m:
        for l,c in enumerate(cm.colors):
            f.add_artist(Rectangle((.078+.055*l,y+.045),.015,.015,transform=f.transFigure,fc=c,ec='none'));f.text(.098+.055*l,y+.046,'xyz'[l],style='italic',size=10)
    elif m==1:cb(f,y+.024,flux,(0,2.2),r'Flux $|\mathbf{J}^*|$ (1)',[0,1.1,2.2])
    else:cb(f,y+.024,cmap,(.15,.95),r'Filling $c^*$ (1)',[.15,.55,.95])
 f.text(.043,.018,r'Identical cut and view. $A_x$ is the x-normal contact area. $\sigma_c$ is the spatial spread at 80% filling. Peak spread is assessed over the entire pulse.',size=9,color=grey)
 tab('Cutaway_Values',series);save(f,'01_Particle_Cutaways')
if __name__=='__main__':
 t=timer();cut();done('Cutaways',t)
